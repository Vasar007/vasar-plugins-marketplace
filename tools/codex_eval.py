#!/usr/bin/env python3
"""Run a subset of the eval cases of a plugin with `codex exec`.

Two case formats work:

- A JSON file with a prompt and regex patterns for the final answer.
- A trigger case of `claude plugin eval` (prompt.md and graders/*.md) whose graders are all `tool_used` of `Skill`.

The runner infers a skill read from distinct body lines in the output of commands that read SKILL.md.
This is a proxy. A skill name in the answer does not count.

A "not started" grader also fails if the run shows a possible partial or blocked read of that skill.

Each other format stops the run before the first model call. The exit code is 0 if all runs pass, 1 if a run fails,
and 2 for a usage error or an unsupported case.
"""
import argparse
import collections
import contextlib
import json
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path, PurePosixPath

PROXY = "codex-skill-read proxy: a command output held body lines of SKILL.md"
NAME = re.compile(r"[a-z0-9][a-z0-9-]*\Z")
MODEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]*\Z")
# The only input_match form that the runner understands. The group is the skill name.
SKILL_MATCH_HEAD = r'"skill"\s*:\s*"(?:[\w-]+:)?'
SKILL_MATCH = re.compile(re.escape(SKILL_MATCH_HEAD) + r'([a-z0-9][a-z0-9-]*)"\Z')
# Item types that are safe to see in a run. Any other type can hide a skill read or can be an outside effect.
ALLOWED_ITEMS = {"agent_message", "reasoning", "command_execution", "todo_list", "error"}
# Codex 0.180.0 reports each tool without an item of its own as a tool_call. These tools cannot hide a skill read: exec
# runs a script, and its shell commands come as command_execution items. The other ones wait or ask the user.
ALLOWED_TOOLS = {"exec", "wait", "sleep", "request_user_input_async"}
DISABLED_FEATURES = ("plugins", "apps", "hooks", "multi_agent", "memories", "image_generation", "browser_use",
                     "computer_use")
# The only variables that codex gets, so no secret of a service or API key reaches it. It uses the login of its home.
KEPT_ENV = frozenset("""
    PATH PATHEXT HOME USERPROFILE HOMEDRIVE HOMEPATH SYSTEMROOT WINDIR SYSTEMDRIVE COMSPEC TEMP TMP TMPDIR APPDATA
    LOCALAPPDATA PROGRAMDATA PROGRAMFILES PROGRAMFILES(X86) PROGRAMW6432 COMMONPROGRAMFILES COMMONPROGRAMFILES(X86)
    COMMONPROGRAMW6432 ALLUSERSPROFILE PUBLIC USERNAME USERDOMAIN COMPUTERNAME NUMBER_OF_PROCESSORS
    PROCESSOR_ARCHITECTURE OS PSMODULEPATH DRIVERDATA USER LOGNAME SHELL LANG LANGUAGE TERM TZ XDG_CONFIG_HOME
    XDG_DATA_HOME XDG_CACHE_HOME XDG_STATE_HOME XDG_RUNTIME_DIR DBUS_SESSION_BUS_ADDRESS CODEX_HOME
    CODEX_CA_CERTIFICATE SSL_CERT_FILE SSL_CERT_DIR NODE_EXTRA_CA_CERTS REQUESTS_CA_BUNDLE CURL_CA_BUNDLE HTTP_PROXY
    HTTPS_PROXY ALL_PROXY NO_PROXY
""".split())
# The prefix that nl, cat -n, grep -n, rg -n, or a PowerShell format puts before a line.
LINE_PREFIX = re.compile(r"(?:>\s*)?(?:(?:[A-Za-z]:)?[^:|\t]*?SKILL\.md[:-])?(?:L?\d+(?:\s*[:|\u2192-]|\s)\s*)?", re.I)
# A failed command with one of these words can be a blocked read.
READ_ATTEMPT = re.compile(r"skill|\.agents|\*|-recurse|"
                          r"\b(?:rg|grep|find|fd|ls|dir|gci|get-childitem|select-string|sls|tree)\b", re.I)
# These reads name skill files but do not give a plain path for each output line.
SINGLE_READ = re.compile(
    r"""(?:\$\w+\s*=\s*0;\s*)?(?:Get-Content(?: -Raw)?(?: -LiteralPath)?|cat(?: -n)?|(?:rg|grep)(?: -n)? [\w.]+)"""
    r"""(?:\s+['"]?(?:[\w./\\:*?-]+[/\\])?SKILL\.md['"]?)+"""
    r"""(?:\s*\|\s*ForEach-Object\s*\{\s*\$\w+\s*(?:\+\+|\+=\s*1);\s*"""
    r"""['"][^'"]+['"]\s+-f\s+\$\w+,\s*\$_\s*\})?""", re.I)
MARKER_LENGTH = 25
MARKERS_NEEDED = 3


class Unsupported(Exception):
    """The input is wrong or the runner cannot grade it. No model call happens."""


def read_text(path):
    try:
        return path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as error:
        raise Unsupported(f"{path}: cannot read the file as UTF-8: {error}") from error


def is_link(path):
    """True for a symlink, and for a junction or another reparse point of Windows."""
    info = os.lstat(path)
    reparse = getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    return stat.S_ISLNK(info.st_mode) or bool(reparse)


def front_matter(path):
    """Return (mapping of the flat front matter, body). A value stays a raw string."""
    lines = read_text(path).split("\n")
    if not lines or lines[0].rstrip() != "---":
        raise Unsupported(f"{path}: no front matter")
    values = {}
    for number, line in enumerate(lines[1:], 1):
        line = line.rstrip()
        if line == "---":
            return values, "\n".join(lines[number + 1:]).strip()
        key, colon, value = line.partition(":")
        if not colon or not re.match(r"[\w-]+\Z", key) or key in values:
            raise Unsupported(f"{path}: unsupported front matter line: {line!r}")
        values[key] = value.strip()
    raise Unsupported(f"{path}: the front matter does not end")


def scalar(value):
    if len(value) >= 2 and value[0] == value[-1] == "'":
        return value[1:-1].replace("''", "'")
    if len(value) >= 2 and value[0] == value[-1] == '"':
        return value[1:-1]
    return value


def flat_list(value, where):
    if not (value.startswith("[") and value.endswith("]")):
        raise Unsupported(f"{where}: expected a list in the form [a, b]")
    return [scalar(part.strip()) for part in value[1:-1].split(",") if part.strip()]


# Plugin and skills

def plugin_skills(plugin):
    """Return {skill name: folder} for the skills that Codex gets from this plugin."""
    relative = "skills"
    manifest = plugin / ".codex-plugin" / "plugin.json"
    if manifest.is_file():
        try:
            relative = json.loads(read_text(manifest)).get("skills", relative)
        except (ValueError, AttributeError) as error:
            raise Unsupported(f"{manifest}: bad JSON: {error}") from error
    root = plugin / str(relative)
    if not root.resolve().is_relative_to(plugin.resolve()):
        raise Unsupported(f"{manifest}: the skills folder is outside the plugin")
    if not root.is_dir():
        return {}
    if is_link(root):
        raise Unsupported(f"{root}: links are not allowed")
    for folder, folders, files in os.walk(root):
        for entry in folders + files:
            if is_link(os.path.join(folder, entry)):
                raise Unsupported(f"{os.path.join(folder, entry)}: links are not allowed")
    skills = {}
    for folder in sorted(root.iterdir()):
        skill_file = folder / "SKILL.md"
        if not skill_file.is_file():
            continue
        lines = read_text(skill_file).split("\n")
        head = lines[1:lines.index("---", 1)] if lines[0] == "---" and "---" in lines[1:] else []
        keys = {line.split(":", 1)[0]: line.split(":", 1)[1].strip() for line in head if ":" in line}
        name = scalar(keys.get("name", ""))
        # Codex skips a skill with a bad header. A "not started" grader then passes for the wrong reason.
        if not NAME.match(name) or not keys.get("description") or name in skills:
            raise Unsupported(f"{skill_file}: needs a unique name and a description in the front matter")
        skills[name] = folder
    return skills


def skill_markers(skills):
    """
    Return {skill name: set of long body lines that no file of another skill has}.
    """
    bodies, counts = {}, collections.Counter()
    for name, folder in skills.items():
        parts = read_text(folder / "SKILL.md").split("\n---", 1)
        body = parts[1] if len(parts) == 2 else parts[0]
        bodies[name] = {line.strip() for line in body.split("\n") if len(line.strip()) >= MARKER_LENGTH}
        every = set(bodies[name])
        for file in folder.rglob("*.md"):
            if file != folder / "SKILL.md":
                every.update(line.strip() for line in file.read_text(encoding="utf-8", errors="replace").split("\n"))
        counts.update(every)
    return {name: {line for line in lines if counts[line] == 1} for name, lines in bodies.items()}


# Cases

def find_cases(plugin):
    """Return {case name: path of its .json file or of its case folder}."""
    cases, evals = {}, plugin / "evals"
    found = sorted(evals.glob("codex/*.json"))
    for pattern in ("**/prompt.md", "**/case.yaml"):
        found += sorted(path.parent for path in evals.glob(pattern)
                        if not any(part.startswith(".") or part in ("results", "codex")
                                   for part in path.relative_to(evals).parts))
    names = [path.stem if path.suffix == ".json" else path.name for path in found]
    counts = collections.Counter(names)
    for name, path in zip(names, found):
        # Cases with the same name get their path below evals/ as the name.
        cases[name if counts[name] == 1 else path.relative_to(evals).as_posix()] = path
    return cases


def case_tags(path):
    """The tags of a case, read without a full parse, so that --tag also finds an unsupported case."""
    if path.suffix == ".json":
        try:
            tags = json.loads(read_text(path)).get("tags", [])
        except (ValueError, AttributeError) as error:
            raise Unsupported(f"{path}: bad JSON: {error}") from error
        return tags if isinstance(tags, list) else []
    tags = []
    for file in (path / "prompt.md", path / "case.yaml"):
        if file.is_file():
            for value in re.findall(r"(?m)^\s*tags:\s*(\[.*\])\s*$", read_text(file)):
                tags += flat_list(value, file)
    return tags


def load_json_case(path):
    try:
        data = json.loads(read_text(path))
    except ValueError as error:
        raise Unsupported(f"{path}: bad JSON: {error}") from error
    if not isinstance(data, dict):
        raise Unsupported(f"{path}: the case must be a JSON object")
    unknown = sorted(set(data) - {"prompt", "description", "tags", "required", "forbidden"})
    if unknown:
        raise Unsupported(f"{path}: unknown keys: {', '.join(unknown)}")
    patterns = {}
    for key in ("required", "forbidden"):
        values = data.get(key, [])
        if not isinstance(values, list) or not all(isinstance(value, str) and value for value in values):
            raise Unsupported(f"{path}: {key} must be a list of non-empty strings")
        try:
            patterns[key] = [re.compile(value) for value in values]
        except re.error as error:
            raise Unsupported(f"{path}: bad pattern in {key}: {error}") from error
    if not patterns["required"] and not patterns["forbidden"]:
        raise Unsupported(f"{path}: needs a required or a forbidden pattern")
    if not isinstance(data.get("prompt"), str) or not data["prompt"].strip():
        raise Unsupported(f"{path}: needs a prompt")
    return {"name": path.stem, "kind": "json", "prompt": data["prompt"], **patterns, "skills": []}


def load_trigger_case(path, plugin, skills, markers):
    prompt_file = path / "prompt.md"
    extra = sorted(entry.name for entry in path.iterdir() if entry.name not in ("prompt.md", "graders"))
    if extra or not prompt_file.is_file():
        raise Unsupported(f"{path}: only prompt.md and graders/ are supported (found: {', '.join(extra) or 'none'})")
    keys, prompt = front_matter(prompt_file)
    unknown = sorted(set(keys) - {"description", "tags", "allowed_tools", "plugins"})
    if unknown:
        raise Unsupported(f"{prompt_file}: unsupported keys: {', '.join(unknown)}")
    if "plugins" in keys:
        for entry in flat_list(keys["plugins"], prompt_file):
            if (path / entry).resolve() != plugin.resolve():
                raise Unsupported(f"{prompt_file}: the case loads another plugin: {entry}")
    if not prompt or prompt.startswith("/"):
        raise Unsupported(f"{prompt_file}: the prompt is empty or is a slash command")
    graders = sorted((path / "graders").glob("*")) if (path / "graders").is_dir() else []
    if not graders:
        raise Unsupported(f"{path}: no graders")
    checks = []
    for grader in graders:
        if grader.suffix != ".md" or not grader.is_file():
            raise Unsupported(f"{grader}: only Markdown graders are supported")
        values, body = front_matter(grader)
        unknown = sorted(set(values) - {"type", "tool", "input_match", "min", "max", "arm"})
        if unknown or body or scalar(values.get("type", "")) != "tool_used" or scalar(values.get("tool", "")) != "Skill":
            raise Unsupported(f"{grader}: only a tool_used grader of the Skill tool is supported")
        match = SKILL_MATCH.match(scalar(values.get("input_match", "")))
        if not match:
            raise Unsupported(f"{grader}: unsupported input_match form")
        skill = match.group(1)
        if skill not in skills:
            raise Unsupported(f"{grader}: {skill} is not a skill of this plugin (a command or an agent cannot run)")
        if len(markers[skill]) < 1:
            raise Unsupported(f"{grader}: {skill} has no unique body line, so a read cannot be seen")
        low, high = values.get("min", "1"), values.get("max")
        # A count of reads is not a count of Skill calls, so only "started" and "not started" work.
        if (low, high) not in (("1", None), ("0", "0")):
            raise Unsupported(f"{grader}: only the default, or min 0 with max 0, is supported")
        if values.get("arm", "both") not in ("both", "with-only"):
            raise Unsupported(f"{grader}: unsupported arm")
        checks.append({"grader": grader.stem, "skill": skill, "expect": low == "1"})
    if re.search(r"\$(%s)\b" % "|".join(map(re.escape, skills)), prompt):
        raise Unsupported(f"{prompt_file}: a $skill mention puts SKILL.md in the context with no visible read")
    return {"name": path.name, "kind": "trigger", "prompt": prompt, "skills": checks}


def load_case(path, plugin, skills, markers):
    if path.suffix == ".json":
        return load_json_case(path)
    return load_trigger_case(path, plugin, skills, markers)


def select_cases(plugin, skills, markers, names, tag):
    cases = find_cases(plugin)
    chosen = []
    for name in names or []:
        if name in cases:
            path = cases[name]
        elif name.endswith(".json"):
            path = Path(name).resolve()
            if not path.is_file():
                raise Unsupported(f"no case file: {name}")
        else:
            raise Unsupported(f"no case with the name {name}")
        chosen.append(path)
    if tag:
        chosen += [path for path in cases.values() if tag in case_tags(path) and path not in chosen]
    if not chosen:
        raise Unsupported("no case matches")
    loaded, problems = [], []
    for path in chosen:
        try:
            loaded.append(load_case(path, plugin, skills, markers))
        except Unsupported as error:
            problems.append(str(error))
    if problems:
        raise Unsupported("unsupported cases, no model call was made:\n" + "\n".join(problems))
    return loaded


# Codex

def codex_home():
    return Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")


def home_skill_files():
    """Each SKILL.md that Codex can load from outside the work folder. Codex follows links here."""
    found, seen = [], set()
    for root in (Path.home() / ".agents" / "skills", codex_home() / "skills", Path("/etc/codex/skills")):
        for folder, folders, files in os.walk(root, followlinks=True):
            real = os.path.realpath(folder)
            if real in seen:
                folders[:] = []
                continue
            seen.add(real)
            if "SKILL.md" in files:
                found += {Path(folder, "SKILL.md").as_posix(), Path(real, "SKILL.md").as_posix()}
    return sorted(set(found))


def build_command(executable, model=None, disabled_skills=()):
    """The full codex command. The prompt goes to stdin."""
    rules = ",".join("{path=%s,enabled=false}" % json.dumps(path, ensure_ascii=False) for path in disabled_skills)
    command = [executable, "exec", "--json", "--ephemeral", "--ignore-user-config", "--ignore-rules",
               "--skip-git-repo-check", "--sandbox", "read-only"]
    for feature in DISABLED_FEATURES:
        command += ["--disable", feature]
    settings = ['approval_policy="never"', "project_doc_max_bytes=0", "skills.bundled.enabled=false",
                f"skills.config=[{rules}]", 'web_search="disabled"']
    if os.name == "nt":
        # Without a Windows sandbox, a read-only run rejects each command, so no skill can be read.
        settings.append('windows.sandbox="unelevated"')
    for setting in settings:
        command += ["-c", setting]
    if model:
        command += ["-m", model]
    return command + ["-"]


def parse_events(output):
    """Return (commands, last agent message, usage, errors) from the JSONL of `codex exec --json`."""
    commands, message, usage, errors, completed = [], "", None, [], 0
    for number, line in enumerate(output.splitlines(), 1):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
            kind = event["type"]
            item = event.get("item") or {}
            item_type = item.get("type") if kind.startswith("item.") else None
        except (ValueError, KeyError, TypeError, AttributeError):
            errors.append(f"bad event on output line {number}: {line[:200]}")
            continue
        if kind == "turn.completed":
            completed += 1
            usage = event.get("usage")
        elif kind == "turn.failed":
            errors.append(f"turn failed: {json.dumps(event.get('error'))[:500]}")
        elif kind == "error" and not str(event.get("message", "")).startswith("Reconnecting"):
            errors.append(f"codex error: {str(event.get('message'))[:500]}")
        elif item_type is not None:
            if item_type == "tool_call" and item.get("tool") in ALLOWED_TOOLS:
                continue
            if item_type not in ALLOWED_ITEMS:
                name = f"{item_type} {item.get('tool')}" if item_type == "tool_call" else item_type
                errors.append(f"the run used {name}, which the runner cannot observe or does not allow")
            elif kind == "item.completed" and item_type == "command_execution":
                commands.append(item)
            elif kind == "item.completed" and item_type == "agent_message":
                message = str(item.get("text", ""))
    if completed != 1:
        errors.append(f"expected one turn.completed event, found {completed}")
    if not message.strip():
        errors.append("no final answer")
    return commands, message, usage, errors


def output_lines(command):
    """
    The lines of a command output, each also without its line number or file name prefix.
    """
    lines = set()
    for line in str(command.get("aggregated_output") or "").split("\n"):
        line = line.strip()
        lines.add(line)
        lines.add(re.sub(r"^\d+\s+", "", line))
        lines.add(line[LINE_PREFIX.match(line).end():].strip())
    return lines


def command_text(command):
    """Unwrap a recorded shell command without running it."""
    text = str(command.get("command", "")).strip()
    shell = re.fullmatch(r"""(?:"?[\w.:/\\ -]+[/\\])?((?:ba|z)?sh|pwsh|powershell)(?:\.exe)?"? """
                         r"""(?:-NoProfile )?(?:-l?c|-Command) (['"])(.*)\2""", text, re.I)
    if shell:
        program, quote, text = shell.groups()
        if program.casefold() in ("bash", "sh", "zsh") and not re.search(r"""['"]""", text):
            text = text.replace(r"\.", ".")
        if quote == '"':
            text = text.replace("\\\\", "\\")
    return text


def read_path(text):
    """Return the literal path of a simple file read, or None for an unclear source."""
    # A range or an index selects lines from the same file.
    text = re.sub(r" \| Select-Object(?: -Skip \d+)? -First \d+$", "", text, flags=re.I)
    limit = r"(?:head|tail)(?: -(?:n *)?\d+)?"
    text = re.sub(r" \| " + limit + "$", "", text)
    if re.match(r"Get-Content ", text, re.I):
        # Strip only whole options outside the quoted path.
        text = re.sub(r"^(Get-Content)(?: (?:-Raw|-TotalCount \d+|-Encoding UTF8))+(?= )",
                      r"\1", text, flags=re.I)
        text = re.sub(r"(?: (?:-Raw|-TotalCount \d+|-Encoding UTF8))+$", "", text, flags=re.I)
    text = re.sub(r" 2>/dev/null$", "", text)
    indexed = re.fullmatch(r"\((Get-Content .+)\)\[\d+\]", text, re.I)
    if indexed:
        text = indexed[1]
    match = re.fullmatch(
        r"(?:cat(?: -n)?(?: --| <)?|nl(?: -ba)?|" + limit + "|"
        r"""sed -n (['"]?)\d+(?:,\d+)?p\1|Get-Content(?: -Raw)?(?: -(?:Literal)?Path)?) """
        r"""([\w./:-]+|'[\w./: -]+'|"[\w./: -]+")""", text.replace("\\", "/"), re.I)
    if match and match[2] != "-":
        return PurePosixPath(match[2].strip("'\""))
    return None


def truncated(command):
    output = str(command.get("aggregated_output") or "")
    return re.search(r"\[truncated\]|\d+ (?:chars|tokens) truncated|\d+ bytes omitted", output, re.I)


def complete_cat_read(text, output, skills):
    """Recognize a full file after directory checks, without running the recorded command."""
    if not skills:
        return set()
    # A quoted glob later in the displayed command can change the closing quote.
    text = re.sub(r"""^(?:/(?:usr/)?bin/)?(?:ba|z)?sh -l?c ['"]""", "", text)
    # Accept only unconditional reads. Earlier file arguments must have failed.
    match = re.match(
        r'(?:cd (?:[\w./~-]+|"\$HOME") && pwd; |cd [\w./~-]+; |pwd; |ls(?: -[al]+)?; )*'
        r"cat ((?:[\w./-]+ )*)([.]agents/skills/[\w-]+/SKILL[.]md)\s*;", text)
    if not match:
        return set()
    others, path = match.groups()
    if f"cat: {path}:" in output or any(p.startswith("-") for p in others.split()):
        return set()
    prefix = "".join(f"cat: {p}: No such file or directory\n" for p in others.split())
    for name in skill_target(PurePosixPath(path), skills) or ():
        source = read_text(skills[name] / "SKILL.md")
        if source.strip() and "\n" + prefix + source.rstrip("\n") + "\n" in "\n" + output + "\n":
            return {name}
    return set()


def skills_read(commands, markers, skills=None):
    """Combine distinct body lines only across direct reads of the same file."""
    read = set()
    parts = collections.defaultdict(set)
    for command in commands:
        if command.get("exit_code") != 0 or truncated(command):
            continue
        text = command_text(command)
        path = read_path(text)
        lines = output_lines(command)
        targets = markers
        if path is not None:
            if path.name.lower() != "skill.md":
                continue
            if len(path.parts) > 1:
                folders = [p.casefold() for p in path.parts]
                if ".agents" in folders and folders[-4:-2] != [".agents", "skills"]:
                    continue
                targets = {k: v for k, v in markers.items()
                           if (skills[k].name if skills else k).casefold() == path.parent.name.casefold()}
            parts[path].update(lines)
            lines = parts[path]
        # A bulk read or a numbered pipeline must supply enough lines in one output.
        elif not SINGLE_READ.fullmatch(text):
            read.update(complete_cat_read(text, command.get("aggregated_output") or "", skills))
            continue
        read.update(name for name, wanted in targets.items()
                    if wanted and len(wanted & lines) >= min(MARKERS_NEEDED, len(wanted)))
    return sorted(read)


def read_scope(command, skills, all_failed):
    """Return possible skill names for a simple command, or None for an unknown scope."""
    text = command_text(command)
    path = read_path(text)
    if path and not all_failed:
        return skill_target(path, skills)
    # A quoted pattern can have parentheses. Reject shell operators and substitutions.
    if re.search(r"""[^\w./\\:*?'"%~=!, -]""", re.sub(r"'[\w.() -]*'", "", text)):
        return None
    # Keep ordinary search misses and Git probes in an empty repository.
    if not re.search(r"skill|\.agents", text, re.I):
        if command.get("exit_code") == 1 and not command.get("aggregated_output") and re.match(r"(?:rg|grep) ", text):
            return set()
        output = str(command.get("aggregated_output") or "")
        if (command.get("exit_code") not in (0, None) and "not a git repository" in output.casefold()
                and re.match(r"git(?:\.exe)? (?:status|diff|log|branch|rev-parse)\b", text, re.I)):
            return set()
    if all_failed:
        return None
    if re.match(r"(?:Get-ChildItem|gci|ls|dir)(?: |$)", text, re.I):
        return set()
    if re.fullmatch(r"find [./\w-]+(?: -(?:name|iname|type|maxdepth|path) [./\w*?'-]+)+", text):
        return set()
    if re.fullmatch(r"rg --files(?: (?:--hidden|--no-ignore|-g|--glob|[^ -][^ ]*))*", text):
        return set()
    if not re.search(r"skill", text, re.I) and re.fullmatch(r"(?:rg|grep)(?: -n)? [\w.]+ [\w-]+\.\w+", text):
        return set()
    search = re.fullmatch(r"""(?:rg|grep)(?: -n)? [\w.]+ (['"]?)([\w./:-]+)\1""", text.replace("\\", "/"), re.I)
    return skill_target(PurePosixPath(search[2]), skills) if search else None


def skill_target(path, skills):
    """Only paths in the eval folder identify the skill of an incomplete read."""
    target = re.fullmatch(r"(?:(?:[A-Za-z]:)?/(?:(?!\.\./)[\w.-]+/)*)?\.agents/skills/([\w-]+)/SKILL\.md",
                          path.as_posix(), re.I)
    if target:
        return {name for name, folder in skills.items() if folder.name.casefold() == target[1].casefold()} or None
    return None


def unknown_reads(commands, skills, markers):
    """
    The skills for which "no read" cannot be trusted: a partial, unattributed, or blocked read is possible.
    """
    unknown = set()
    all_failed = all(command.get("exit_code") != 0 for command in commands)
    for command in commands:
        text = command_text(command)
        # The word after -e is the pattern even if it looks like another option.
        # Mask only that pattern. A following file can have the same name.
        possible = re.sub(r"""^((?:rg|grep)(?:\s+-(?:[inl]+|m\s*\d+))*(?:\s+-e)?\s+)"""
                          r"""(['"]?)skill\\?\.md\2(?=\s)""",
                          r"\1pattern", text, flags=re.I)
        # A Bash escape can look like a Windows separator. Normalize only for possible reads.
        possible = re.sub(r"""(?<![\w.-])skill\\\.md(?=$|[\s'";|&<>])""", "SKILL.md", possible, flags=re.I)
        if possible != text:
            command = dict(command, command=possible)
            text = possible
        path = read_path(text)
        if path and path.name.lower() != "skill.md" and command.get("exit_code") == 0:
            continue
        lines = output_lines(command)
        unknown.update(name for name in skills if markers[name] & lines or f"name: {name}" in lines)
        output = str(command.get("aggregated_output") or "")
        scope = read_scope(command, skills, all_failed)
        if scope is not None:
            unknown.update(scope)
            continue
        if truncated(command) or all_failed or (command.get("exit_code") != 0 and READ_ATTEMPT.search(text)):
            return set(skills)
        shown = [line.strip() for line in output.split("\n") if line.strip()]
        # An output of only SKILL.md paths is a file list, not a read.
        if "skill.md" not in text.lower() or (shown and all(line.lower().endswith("skill.md") for line in shown)):
            continue
        named = {name for name, folder in skills.items()
                 if any(re.search(rf"(?<![\w-]){re.escape(word)}(?![\w-])", text) for word in (name, folder.name))}
        if not named and ("*" in text or not skills_read([command], markers, skills)):
            return set(skills)
        unknown |= named
    return unknown


def grade(case, message, read, unknown=()):
    failures = []
    for check in case["skills"]:
        if (check["skill"] in read) != check["expect"]:
            wanted = "a read" if check["expect"] else "no read"
            failures.append(f"{check['grader']}: expected {wanted} of {check['skill']}/SKILL.md")
        elif not check["expect"] and check["skill"] in unknown:
            failures.append(f"inconclusive: {check['grader']}: a partial or failed command can have read {check['skill']}/SKILL.md, "
                            "so the skill reads are not known")
    failures += [f"required pattern not found: {p.pattern}" for p in case.get("required", ()) if not p.search(message)]
    failures += [f"forbidden pattern found: {p.pattern}" for p in case.get("forbidden", ()) if p.search(message)]
    return failures


def kill_tree(process):
    if os.name == "nt":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(process.pid)], capture_output=True, check=False)
    else:
        with contextlib.suppress(ProcessLookupError):
            os.killpg(process.pid, signal.SIGKILL)
    process.kill()


def child_env():
    return {key: value for key, value in os.environ.items()
            if key.upper() in KEPT_ENV or key.upper().startswith("LC_")}


def run_codex(command, prompt, cwd, timeout):
    """Return (exit code, stdout, stderr). Raise TimeoutError after timeout seconds."""
    process = subprocess.Popen(command, cwd=cwd, env=child_env(), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, start_new_session=os.name != "nt")
    try:
        out, err = process.communicate(prompt.encode("utf-8"), timeout=timeout)
    except subprocess.TimeoutExpired:
        kill_tree(process)
        process.communicate()
        raise TimeoutError(f"codex did not finish in {timeout} seconds") from None
    except BaseException:
        kill_tree(process)
        raise
    return process.returncode, out.decode("utf-8", "replace"), err.decode("utf-8", "replace")


@contextlib.contextmanager
def work_folder():
    """A new empty folder for one run, deleted after it."""
    if os.name == "nt":
        # tempfile gives its folders a private access list on Windows, and then the Codex sandbox cannot read them.
        # A plain mkdir keeps the access list of the temporary folder of the user.
        path = Path(tempfile.gettempdir(), f"codex-eval-{uuid.uuid4().hex}")
        path.mkdir()
    else:
        path = Path(tempfile.mkdtemp(prefix="codex-eval-"))
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)


def run_case(case, skills, markers, command, timeout):
    """One run in a new work folder that holds only the skills of the plugin."""
    started, result = time.monotonic(), {"skills_read": [], "final_message": "", "usage": None}
    with work_folder() as work:
        # An empty .git marks the project root, so that Codex reads no skill of a parent folder.
        Path(work, ".git").mkdir()
        for folder in skills.values():
            shutil.copytree(folder, Path(work, ".agents", "skills", folder.name))
        try:
            code, out, err = run_codex(command, case["prompt"], work, timeout)
        except (OSError, TimeoutError) as error:
            failures = [str(error)]
        else:
            commands, message, usage, failures = parse_events(out)
            if code != 0:
                failures.append(f"codex exit code {code}: {err.strip()[-1000:]}")
            read = skills_read(commands, markers, skills)
            result.update(skills_read=read, final_message=message, usage=usage)
            if not failures:
                failures = grade(case, message, read, unknown_reads(commands, skills, markers))
    verdict = "pass" if not failures else "fail"
    if failures and all(msg.startswith("inconclusive:") for msg in failures):
        verdict = "inconclusive"
    result.update(passed=not failures, verdict=verdict, failures=failures, seconds=round(time.monotonic() - started, 1))
    return result


def check_out(out, plugin):
    """
    Refuse, before a paid call, a report path that cannot be written or that holds another file.
    """
    target = out.resolve()
    if target.is_relative_to(plugin):
        raise Unsupported("--out must be outside the plugin folder")
    if not target.parent.is_dir():
        raise Unsupported(f"--out: no folder {target.parent}")
    if not os.path.lexists(out):
        return
    try:
        old = json.loads(out.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        old = None
    if not isinstance(old, dict) or old.get("grading") != PROXY:
        raise Unsupported(f"--out: {out} exists and is not a report of this runner, so it stays")


def write_report(out, text):
    temporary = out.with_name(f"{out.name}.{uuid.uuid4().hex}.tmp")
    try:
        temporary.write_text(text, encoding="utf-8")
        os.replace(temporary, out)
    finally:
        temporary.unlink(missing_ok=True)


def positive(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return number


def parse_args(argv):
    parser = argparse.ArgumentParser(description="Run eval cases of a plugin with codex exec.")
    parser.add_argument("plugin", type=Path, help="plugin folder")
    parser.add_argument("--case", action="append", help="case name or path of a .json case (repeatable)")
    parser.add_argument("--tag", help="run each case with this tag")
    parser.add_argument("--list", action="store_true", help="list the cases and whether they are supported")
    parser.add_argument("--runs", type=positive, default=1, help="runs of each case, all must pass (default: 1)")
    parser.add_argument("--model", help="model name for codex (default: the Codex default, not your config)")
    parser.add_argument("--out", type=Path, help="write the JSON report to this file")
    parser.add_argument("--timeout", type=positive, default=300, help="seconds for one run (default: 300)")
    parser.add_argument("--strict-isolation", action="store_true",
                        help="stop if the Codex home has global instructions (AGENTS.md)")
    parser.add_argument("--dry-run", action="store_true", help="validate and show the plan, with no codex call")
    args = parser.parse_args(argv)
    if not args.list and not args.case and not args.tag:
        parser.error("give --case, --tag, or --list")
    if args.model and not MODEL.match(args.model):
        parser.error("bad --model value")
    return args


def main(argv=None):
    args = parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        plugin = args.plugin.resolve()
        if not plugin.is_dir():
            raise Unsupported(f"no plugin folder: {args.plugin}")
        if args.out:
            check_out(args.out, plugin)
        skills = plugin_skills(plugin)
        markers = skill_markers(skills)
        if args.list:
            for name, path in sorted(find_cases(plugin).items()):
                try:
                    load_case(path, plugin, skills, markers)
                    status = "supported"
                except Unsupported as error:
                    status = "unsupported: " + str(error).split("\n")[-1]
                print(f"{name}\t{','.join(case_tags(path))}\t{status}")
            return 0
        cases = select_cases(plugin, skills, markers, args.case, args.tag)
        disabled = home_skill_files()
        # On Windows, an npm codex.cmd earlier on PATH must not hide codex.exe.
        executable = (os.name == "nt" and shutil.which("codex.exe")) or shutil.which("codex")
        if not args.dry_run:
            if not executable:
                raise Unsupported("codex is not on PATH")
            if executable.lower().endswith((".cmd", ".bat")):
                raise Unsupported("codex is a batch file, which needs a shell. Put the codex executable on PATH")
        command = build_command(executable or "codex", args.model, disabled)
        instructions = [str(path) for path in (codex_home() / "AGENTS.override.md", codex_home() / "AGENTS.md")
                        if path.is_file()]
        if instructions and args.strict_isolation:
            raise Unsupported(f"--strict-isolation: Codex would load your global instructions: {instructions[0]}")
    except Unsupported as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    if instructions:
        print(f"warning: Codex also loads your global instructions: {instructions[0]}. They can change the result.",
              file=sys.stderr)
    if any(case["kind"] == "trigger" for case in cases):
        print("warning: Codex shows the model only the name of a skill by default. A trigger case cannot test a change of "
              "`description` or `when_to_use`. Run it in Claude Code.", file=sys.stderr)
    report = {"plugin": str(plugin), "model": args.model, "grading": PROXY, "skills": sorted(skills),
              "isolation": {"disabled_home_skills": len(disabled), "global_instructions": instructions[:1]}}
    if args.dry_run:
        report.update(dry_run=True, command=command,
                      cases=[{"name": case["name"], "kind": case["kind"], "prompt": case["prompt"]} for case in cases])
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        report["cases"] = []
        for case in cases:
            runs = [run_case(case, skills, markers, command, args.timeout) for _ in range(args.runs)]
            passed = all(run["passed"] for run in runs)
            verdict = "pass" if passed else "fail" if any(r["verdict"] == "fail" for r in runs) else "inconclusive"
            report["cases"].append({"name": case["name"], "kind": case["kind"], "passed": passed,
                                    "verdict": verdict, "runs": runs})
            print(f"{verdict.upper()} {case['name']} "
                  f"({sum(run['passed'] for run in runs)}/{len(runs)} runs)")
            for failure in sorted({failure for run in runs for failure in run["failures"]}):
                print(f"  {failure}")
        report["passed"] = all(case["passed"] for case in report["cases"])
    if args.out:
        try:
            write_report(args.out, json.dumps(report, indent=2, ensure_ascii=False) + "\n")
        except OSError as error:
            print(f"error: cannot write {args.out}: {error}", file=sys.stderr)
            if not args.dry_run:
                # The runs cost money, so the report must not get lost.
                print(json.dumps(report, indent=2, ensure_ascii=False))
            return 2
    return 0 if report.get("passed", True) else 1


if __name__ == "__main__":
    sys.exit(main())
