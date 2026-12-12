"""Preview, register and remove local sound commands for one Windows profile."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import tomllib

PACKAGE = Path(__file__).resolve().parents[1]
CLIENTS = {"claude": "claude-code", "codex": "codex"}
AUDIO = re.compile(r"sound|audio|\.wav\b|\.mp3\b|peon|play\.ps1|mediaplayer|beep", re.I)


def arguments(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("client", choices=CLIENTS)
    parser.add_argument("operation", nargs="?", default="preview", choices=(
        "preview", "status", "enable", "refresh", "select", "volume", "mute", "unmute", "remove"))
    parser.add_argument("--reviewed", help="Digest from preview after you review all hook sources.")
    parser.add_argument("--pack", type=Path, help="Absolute path of a private folder.")
    parser.add_argument("--level", type=float)
    parser.add_argument("--start", action="store_true")
    parser.add_argument("--submit", action="store_true")
    parser.add_argument("--migrate", action="store_true", help="Replace the old sound groups shown in preview.")
    parser.add_argument("--defaults", action="store_true", help="Use the new filters during migration.")
    parser.add_argument("--restore", action="store_true", help="Put the previous sound groups back on removal.")
    return parser.parse_args(argv)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate JSON key.")
    return obj


def read(path):
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


def decode(raw):
    if raw is None:
        return {}
    obj = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)
    require(isinstance(obj, dict), "Expected a JSON object.")
    json.dumps(obj, allow_nan=False)
    return obj


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def replace(path, data, expected):
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded = (json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()
    temp = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    name = Path(temp.name)
    try:
        with temp:
            temp.write(encoded)
        require(read(path) == expected, "The file changed. Preview again.")
        os.replace(name, path)
    finally:
        name.unlink(missing_ok=True)


def local_path(path):
    require(path.is_absolute() and ".." not in path.parts, "Use an absolute local path.")
    if os.name == "nt":
        import ctypes
        require(re.fullmatch(r"[a-zA-Z]:", path.drive) and
                ctypes.windll.kernel32.GetDriveTypeW(str(path.anchor)) == 3, "Use a fixed local drive.")
    for part in (*reversed(path.parents), path):
        try:
            info = part.lstat()
        except FileNotFoundError:
            break
        require(not stat.S_ISLNK(info.st_mode) and not getattr(info, "st_file_attributes", 0) & 1024,
                "Use a folder without links or junctions.")


def choose_pack(path, local, client):
    require(path, "Give --pack and the private folder.")
    local_path(path)
    require(path.is_dir() and path.name, "The pack folder is missing.")
    excluded = [PACKAGE, local] + [Path(os.environ[key]) for key in ("OneDrive", "KB_DIR") if os.getenv(key)]
    require(not any(path == root or root in path.parents for root in excluded)
            and not any((p / ".git").exists() for p in (path, *path.parents))
            and "/plugins/cache/" not in path.as_posix().lower() + "/",
            "Keep the pack outside Git, sync and plugin folders.")
    other = "codex" if client == "claude" else "claude"
    peer = decode(read(local / (other + ".json")))
    if peer.get("enabled"):
        other_pack = Path(peer["pack"])
        local_path(other_pack)
        require(other_pack != path and peer["id"].casefold() != path.name.casefold()
                and not (other_pack.exists() and other_pack.samefile(path)),
                "Select a different pack for each client.")
    return {"pack": str(path), "id": path.name}


def command(client, folder, rule):
    script = folder / "scripts" / "play.ps1"
    require(not re.search(r'["%\x00-\x1f$!`]', str(script)), "Use a local path without shell variables.")
    flags = ["-NoProfile", "-NonInteractive", "-STA", "-File", str(script), client]
    shell = os.path.join(os.getenv("SystemRoot", "C:\\Windows"), r"System32\WindowsPowerShell\v1.0\powershell.exe")
    require(not re.search(r'[\s"%&|<>^]', shell), "Use a standard Windows system path.")
    handler = {"type": "command", "async": True}
    if client == "claude":
        handler.update(command=shell, args=flags)
    else:
        handler.update(command="true", commandWindows=f'{shell} -NoProfile -NonInteractive -STA -File "{script}" codex')
    group = {"hooks": [handler]}
    if rule.get("matcher"):
        group["matcher"] = rule["matcher"]
    return group


def detach(hooks, state):
    for event, owned in state.get("owned", {}).items():
        groups = hooks.get(event)
        require(isinstance(groups, list) and groups.count(owned) == 1,
                "A sound hook changed or is missing. Inspect the profile.")
        groups.remove(owned)
        if not groups and event in state["created"]:
            del hooks[event]


def scan(hooks, routes, client):
    previous, counts, conflicts = {}, {}, []
    for event, groups in hooks.items():
        require(isinstance(groups, list), "Expected a list of hook groups.")
        for index, group in enumerate(groups):
            require(isinstance(group, dict) and isinstance(group.get("hooks"), list)
                    and all(isinstance(item, dict) for item in group["hooks"]), "Invalid hook group.")
            handlers = group["hooks"]
            if not AUDIO.search(json.dumps(handlers)):
                counts[event] = counts.get(event, 0) + len(handlers)
                continue
            command_text = handlers[0].get("command", "") if len(handlers) == 1 else ""
            legacy = (client == "claude" and event in routes and len(handlers) == 1
                      and set(group) <= {"hooks", "matcher"}
                      and handlers[0].get("type") == "command" and handlers[0].get("async") is True
                      and re.search(r"(?i)[/\\]sound-packs[/\\]", command_text)
                      and re.search(r"(?i)(?:play\.ps1|\.(?:wav|mp3))\b", command_text))
            if not legacy or event in previous:
                conflicts.append(event)
            else:
                previous[event] = {"index": index, "group": group}
    return previous, counts, conflicts


def layers(client, profile):
    files = []
    if client == "codex":
        files.append(profile.with_name("config.toml"))
        if os.name == "nt" and os.getenv("ProgramData"):
            system = Path(os.environ["ProgramData"]) / "OpenAI" / "Codex"
            files.extend(system / name for name in ("config.toml", "requirements.toml", "hooks.json"))
    for parent in (Path.cwd(), *Path.cwd().parents):
        for name in (("config.toml", "hooks.json") if client == "codex" else ("settings.json", "settings.local.json")):
            path = parent / ("." + client) / name
            if path.parent != profile.parent:
                files.append(path)
    return files


def inspect_layers(files):
    fingerprints, problems = [], []
    for path in files:
        raw = read(path)
        if raw is None:
            continue
        data = tomllib.loads(raw.decode("utf-8-sig")) if path.suffix == ".toml" else decode(raw)
        hooks = data.get("hooks", {})
        if AUDIO.search(json.dumps(hooks, default=str)) or AUDIO.search(str(data.get("notify", ""))):
            problems.append(path.name)
        if path.name == "config.toml" and any(event in hooks for event in ("Stop", "SessionStart",
                                                                            "UserPromptSubmit", "PermissionRequest")):
            problems.append("inline hooks")
        fingerprints.append(hashlib.sha256(raw).hexdigest())
    return fingerprints, problems


def stage(folder):
    folder.parent.mkdir(parents=True, exist_ok=True)
    files = ["scripts/" + name for name in ("setup.py", "setup.ps1", "play.ps1", "desktop.ps1", "player.ps1")]
    files += ["references/" + name + ".json" for name in (*CLIENTS.values(), "pack.example")]
    files.append(".claude-plugin/plugin.json")
    if folder.exists():
        require(all(read(folder / name) == (PACKAGE / name).read_bytes() for name in files),
                "The local scripts differ. Inspect the installed version.")
        return
    temp = Path(tempfile.mkdtemp(dir=folder.parent))
    try:
        for name in files:
            (temp / name).parent.mkdir(exist_ok=True)
            shutil.copyfile(PACKAGE / name, temp / name)
        temp.rename(folder)
    finally:
        if temp.exists():
            shutil.rmtree(temp)


def recover(pending, profile, file, identity, readonly):
    record = decode(read(pending))
    if not record:
        return
    require(record["identity"] == identity and record["profile"] == str(profile),
            "Finish setup on the original desktop.")
    current = digest(decode(read(profile)))
    require(current in (record["before"], record["after"]), "The profile changed during recovery.")
    if readonly:
        return record["state"] if current == record["after"] else None
    if current == record["after"]:
        replace(file, record["state"], read(file))
    pending.unlink()


def configure(args, local, profile, identity):
    client, op = args.client, args.operation
    require(identity, "Use an interactive Windows desktop.")
    local_path(local)
    local_path(profile)
    file = local / (client + ".json")
    pending = local / (client + ".pending")
    recovered = recover(pending, profile, file, identity, op in ("status", "preview"))
    before = read(file)
    state = recovered or decode(before)
    if state:
        require(state["identity"] == identity and state["profile"] == str(profile),
                "Use the original user, PC and profile.")
    version = decode((PACKAGE / ".claude-plugin/plugin.json").read_bytes())["version"]
    require(re.fullmatch(r"\d+\.\d+\.\d+", version), "Invalid package version.")
    folder = local / client / version
    if op == "status":
        return {key: state.get(key) for key in ("enabled", "version", "id", "volume", "muted")}
    if op in ("select", "volume", "mute", "unmute"):
        require(state.get("enabled"), "Enable this client first.")
        if op == "select":
            state.update(choose_pack(args.pack, local, client))
        elif op == "volume":
            require(args.level is not None and 0 <= args.level <= 1, "Use a level from 0 to 1.")
            state["volume"] = args.level
        else:
            state["muted"] = op == "mute"
        replace(file, state, before)
        return {"result": op}

    raw = read(profile)
    data = decode(raw)
    if op == "remove" and state.get("removed") == digest(data):
        file.unlink()
        return {"result": "removed"}
    hooks = data.get("hooks", {})
    require(isinstance(hooks, dict), "Invalid hooks object.")
    detach(hooks, state)
    if op == "remove":
        require(state, "This client has no local setup.")
        if args.restore:
            require(digest(hooks) == state["baseline"], "The hook lists changed. Restore by hand.")
            for event, old in state["previous"].items():
                hooks[event].insert(old["index"], old["group"])
        if not hooks and state["new_hooks"]:
            data.pop("hooks", None)
        replace(file, dict(state, enabled=False, removed=digest(data)), before)
        replace(profile, data, raw)
        file.unlink()
        return {"result": "removed"}

    template = decode((PACKAGE / "references" / (CLIENTS[client] + ".json")).read_bytes())
    previous, counts, conflicts = scan(hooks, template, client)
    files = layers(client, profile)
    sources, problems = inspect_layers(files)
    review = digest([client, str(profile), identity, version, hooks, sources])
    if op == "preview":
        return {"review": review, "installed": state.get("version"), "package": version,
                "other_handlers": counts, "conflicts": conflicts + problems, "defaults": template,
                "legacy": {key: {"index": item["index"], "matcher": item["group"].get("matcher")}
                           for key, item in previous.items()}}
    require(args.reviewed == review and not problems and not conflicts, "Resolve conflicts and preview again.")
    require(not previous or (args.migrate and not state), "Review old sound groups before migration.")
    require(not args.defaults or args.migrate, "Use --defaults only with --migrate.")
    if state:
        require(state["enabled"], "Finish removal first.")
        require(op == "refresh" or state["version"] == version, "Use refresh to change versions.")
        require(not args.pack or str(args.pack) == state["pack"], "Use select to change packs.")
    else:
        require(op == "enable", "Enable this client first.")
        for event, old in previous.items():
            hooks[event].pop(old["index"])
        routes = {}
        for event, rule in template.items():
            action = rule["action"]
            if event in previous and not args.defaults:
                rule["matcher"] = previous[event]["group"].get("matcher")
                require(rule["matcher"] in (None, "", "*", "startup", "permission_prompt"),
                        "Review custom filters. Use --defaults to replace them.")
                if rule["matcher"] == "*":
                    rule["matcher"] = None
            elif action in ("start", "submit") and not getattr(args, action):
                continue
            routes[event] = rule
        state = dict(identity=identity, profile=str(profile), routes=routes, previous=previous,
                     volume=0.5, muted=False, baseline=digest(hooks), new_hooks="hooks" not in data,
                     **choose_pack(args.pack, local, client))
    state.update(version=version, enabled=True, owned={}, created=[])
    for event, rule in state["routes"].items():
        group = command(client, folder, rule)
        state["owned"][event] = group
        if event not in hooks:
            state["created"].append(event)
        hooks.setdefault(event, []).append(group)
    data["hooks"] = hooks
    local_path(folder)
    stage(folder)
    require(inspect_layers(files)[0] == sources, "A hook source changed. Preview again.")
    require(read(file) == before, "The local controls changed. Preview again.")
    # Keep only the new local state and digests, never a copy of the entire profile.
    record = {"identity": identity, "profile": str(profile), "state": state,
              "before": digest(decode(raw)), "after": digest(data)}
    replace(pending, record, None)
    try:
        replace(profile, data, raw)
    except Exception:
        pending.unlink()
        raise
    replace(file, state, before)
    pending.unlink()
    return {"result": op, "version": version}


def main():
    args = arguments()
    require(os.name == "nt" and not os.getenv("WSL_INTEROP") and not os.getenv("WSL_DISTRO_NAME"),
            "Use an interactive Windows desktop.")
    shell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    prefix = [shell, "-NoProfile", "-NonInteractive", "-STA", "-File"]

    def probe(name, *flags):
        result = subprocess.run([*prefix, PACKAGE / "scripts" / name, *flags], capture_output=True,
                                timeout=15, check=True)
        return result.stdout.strip().decode("ascii")

    identity = probe("desktop.ps1")
    require(identity, "Use an interactive Windows desktop.")
    if args.operation in ("enable", "refresh"):
        require(probe("player.ps1", "-Probe") == "ready", "Windows MediaPlayer is unavailable.")
    local = Path(os.environ["LOCALAPPDATA"]) / "desktop-sounds"
    if args.client == "claude":
        profile = Path(os.getenv("CLAUDE_CONFIG_DIR", Path.home() / ".claude")) / "settings.json"
    else:
        profile = Path(os.getenv("CODEX_HOME", Path.home() / ".codex")) / "hooks.json"
    if args.operation in ("preview", "status"):
        result = configure(args, local, profile, identity)
    else:
        import msvcrt
        local_path(local)
        local.mkdir(parents=True, exist_ok=True)
        with (local / "setup.lock").open("a+b") as lock:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            result = configure(args, local, profile, identity)
    print(json.dumps(result))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as error:
        print("Setup stopped:", error, file=sys.stderr)
        sys.exit(1)
