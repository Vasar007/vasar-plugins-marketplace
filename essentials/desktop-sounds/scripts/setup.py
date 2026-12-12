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
CLIP = re.compile(r'[^\\/:*?"<>|\x00-\x1f]+\.(?:wav|mp3)', re.I)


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
            temp.flush()
            os.fsync(temp.fileno())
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
    # Compare resolved paths: a short name or a substituted drive must not pass the exclusions.
    path = path.resolve(strict=True)
    local_path(path)
    excluded = [PACKAGE, local] + [Path(os.environ[key]) for key in ("OneDrive", "KB_DIR") if os.getenv(key)]
    excluded = [root.resolve() for root in excluded]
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


def silent(pack, routes):
    """The selected actions that have no clip in the pack."""
    try:
        raw = read(Path(pack) / "pack.json")
        if raw is None:
            raw = read(PACKAGE / "references" / "pack.example.json")
        names = decode(raw)
    except (ValueError, OSError):
        names = {}
    missing = []
    for rule in routes.values():
        clip = names.get(rule["action"])
        if isinstance(clip, str) and CLIP.fullmatch(clip):
            try:
                if (Path(pack) / clip).is_file():
                    continue
            except OSError:
                pass
        missing.append(rule["action"])
    return sorted(missing)


def report(result, pack, routes):
    missing = silent(pack, routes)
    return dict(result, silent=missing) if missing else result


def carried(old):
    """The filter that migration takes over from an old group."""
    matcher = old["group"].get("matcher")
    return None if matcher == "*" else matcher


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


def copies(hooks, event, group):
    groups = hooks.get(event)
    return groups.count(group) if isinstance(groups, list) else 0


def detach(hooks, state, tolerant=False):
    """Remove the exact owned groups. Return the events with a changed or missing group."""
    left = []
    for event, owned in state.get("owned", {}).items():
        found = copies(hooks, event, owned)
        require(found < 2, f"Remove the duplicate sound groups for {event} before you continue.")
        require(found == 1 or (tolerant and not found),
                "A sound hook changed or is missing. Inspect the profile, or run remove.")
        if not found:
            left.append(event)
            continue
        hooks[event].remove(owned)
        if not hooks[event] and event in state["created"]:
            del hooks[event]
    return left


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
    cwd, home = Path.cwd().resolve(), Path.home().resolve()
    for parent in (cwd, *cwd.parents):
        # The home folder and its parents are not project layers of a folder below it.
        if parent == home and parent != cwd:
            break
        for name in (("config.toml", "hooks.json") if client == "codex" else ("settings.json", "settings.local.json")):
            path = parent / ("." + client) / name
            if path.parent != profile.parent:
                files.append(path)
    return files


def inspect_layers(files, config=None):
    fingerprints, problems = [], []
    for path in files:
        raw = read(path)
        if raw is None:
            continue
        data = tomllib.loads(raw.decode("utf-8-sig")) if path.suffix == ".toml" else decode(raw)
        hooks = data.get("hooks", {})
        # Codex stores trust records under state. Their paths can contain sound-related words.
        if path.suffix == ".toml" and isinstance(hooks, dict):
            hooks.pop("state", None)
        if AUDIO.search(json.dumps(hooks, default=str)) or AUDIO.search(str(data.get("notify", ""))):
            problems.append(str(path))
        # Codex warns if one layer has hooks in both files.
        if path == config and isinstance(hooks, dict) and any(hooks.values()):
            problems.append(f"inline hooks in {path}")
        elif path.name == "config.toml" and any(event in hooks for event in ("Stop", "SessionStart",
                                                                            "UserPromptSubmit", "PermissionRequest")):
            problems.append(f"inline hooks in {path}")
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


def settle(record, old, data):
    """Return True to finish an interrupted update, and False to drop it. Stop if the profile shows a mix."""
    current = digest(data)
    if current in (record["before"], record["after"]):
        return current == record["after"]
    hooks = data.get("hooks", {})
    require(isinstance(hooks, dict), "Invalid hooks object.")
    new = record["state"]["owned"]
    prior = old["owned"] if old else {event: item["group"] for event, item in record["state"]["previous"].items()}
    if (all(copies(hooks, event, group) == 1 for event, group in new.items())
            and not any(copies(hooks, event, group) for event, group in prior.items() if new.get(event) != group)):
        return True
    require(all(copies(hooks, event, group) == 1 for event, group in prior.items())
            and not any(copies(hooks, event, group) for event, group in new.items() if prior.get(event) != group),
            "The sound hooks changed during recovery. See the recovery steps in the Windows guide.")
    return False


def recover(pending, profile, file, identity, readonly):
    record = decode(read(pending))
    if not record:
        return
    require(record["identity"] == identity and record["profile"] == str(profile),
            "Finish setup on the original desktop.")
    finished = settle(record, decode(read(file)), decode(read(profile)))
    if readonly:
        return record["state"] if finished else None
    if finished:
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
            replace(file, state, before)
            return report({"result": op}, state["pack"], state["routes"])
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
    left = detach(hooks, state, op == "preview" or (op == "remove" and not args.restore))
    if op == "remove":
        require(state, "This client has no local setup.")
        if args.restore:
            require(digest(hooks) == state["baseline"], "The hook lists changed. Restore by hand.")
            for event, old in state["previous"].items():
                hooks[event].insert(old["index"], old["group"])
        if not hooks and state["new_hooks"]:
            data.pop("hooks", None)
        replace(file, dict(state, enabled=False, removed=digest(data)), before)
        if digest(data) != digest(decode(raw)):
            replace(profile, data, raw)
        file.unlink()
        return {"result": "removed", "left": left} if left else {"result": "removed"}

    template = decode((PACKAGE / "references" / (CLIENTS[client] + ".json")).read_bytes())
    previous, counts, conflicts = scan(hooks, template, client)
    files = layers(client, profile)
    config = files[0] if client == "codex" else None
    sources, problems = inspect_layers(files, config)
    problems += [f"changed or missing sound hook: {event}" for event in left]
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
        require(not args.pack or str(args.pack.resolve()) == state["pack"], "Use select to change packs.")
        actions = {rule["action"] for rule in state["routes"].values()}
        require(all(action in actions for action in ("start", "submit") if getattr(args, action)),
                "To add an event, run remove, and then enable with --start or --submit.")
        if op == "refresh":
            # Take the event map of this package, but keep the choice of events and each migrated filter.
            for event, rule in list(state["routes"].items()):
                if event not in template:
                    continue
                current = dict(template[event])
                if rule.get("migrated"):
                    current["matcher"] = rule.get("matcher")
                    current["migrated"] = True
                state["routes"][event] = current
    else:
        require(op == "enable", "Enable this client first.")
        for event, old in previous.items():
            hooks[event].pop(old["index"])
        routes = {}
        for event, rule in template.items():
            action = rule["action"]
            if event in previous and not args.defaults:
                rule["matcher"] = carried(previous[event])
                rule["migrated"] = True
                require(rule["matcher"] in (None, "", "startup", "permission_prompt"),
                        "Review custom filters. Use --defaults to replace them.")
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
    require(inspect_layers(files, config)[0] == sources, "A hook source changed. Preview again.")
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
    return report({"result": op, "version": version}, state["pack"], state["routes"])


def probe(name, *flags):
    """Run a package script with no window, under the stored execution policy that the hooks get."""
    shell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    env = {key: value for key, value in os.environ.items() if key.upper() != "PSEXECUTIONPOLICYPREFERENCE"}
    try:
        result = subprocess.run([shell, "-NoProfile", "-NonInteractive", "-STA", "-File", PACKAGE / "scripts" / name,
                                 *flags], capture_output=True, timeout=15, check=True, env=env,
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except subprocess.CalledProcessError:
        raise ValueError("A Windows probe failed. Make sure that the execution policy allows local scripts.")
    return result.stdout.strip().decode("ascii")


def main():
    args = arguments()
    require(os.name == "nt" and not os.getenv("WSL_INTEROP") and not os.getenv("WSL_DISTRO_NAME"),
            "Use an interactive Windows desktop.")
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
