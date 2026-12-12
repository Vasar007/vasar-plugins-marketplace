# Windows setup

Use an interactive Windows workstation with Explorer, Windows PowerShell 5.1, WPF and Python 3.11 or later.
WPF is the Windows library that plays the clip. Local policy must allow the scripts.
Do not enable sounds on a server, in WSL, in a remote session or in a shared profile.

## Prepare a pack

A pack is a private folder on a fixed local drive. Use a different folder name and voice for each client.
Keep packs outside Git, cloud folders and plugin caches. Use no links or junctions.
Exclude the client hook files and `%LOCALAPPDATA%\desktop-sounds` from sync. A copy of the hook file can register a command on another host.

Use short WAV or MP3 clips. The player closes after five seconds and cuts off longer clips.
Use the names in [the example](pack.example.json) or copy it to `pack.json` in your pack.
Each value must name a file directly inside the folder. Omit an action to leave it silent.
If a clip fails or the player stops, the hook returns `{}`. Keep Windows PowerShell available while hooks are active.

## Preview

Find the installed plugin folder in the client cache or use a reviewed copy of the package.
Open PowerShell in your project. Set these paths to the actual setup script and Python interpreter on this PC.
Use `python.exe` of an installed Python runtime. A store alias or a launcher can install software.
Setup also refuses the `python.exe` of a virtual environment, because that file is a launcher.
The scripts must pass the stored execution policy. Setup ignores a policy that holds for one window only.

```powershell
$setup = 'C:\Tools\desktop-sounds\scripts\setup.ps1'
$python = 'C:\Tools\Python313\python.exe'
& $setup $python claude
& $setup $python codex
```

Read `other_handlers`, `legacy` and `conflicts`. The preview shows positions from zero and leaves out command text.
A conflict in another file shows its full path. The result of `enable`, `refresh` or `select` can list `silent` actions.
A silent action has no clip in your pack.
Inspect the actual commands and filters in the client. Include plugin, project and managed sources.
Setup scans the user file, local project ancestors and common Codex configuration files. It cannot identify every custom player or policy.
If you find another route for an alert, resolve it before setup.
Close the client before a change. Setup replaces the JSON file and can change its formatting.

Use the `review` value from the preview of that client in place of `REVIEW`.
Follow the [Claude Code](claude-code.md) or [Codex](codex.md) guide to enable it.
A new preview has no side effects. Changes to the hook list can invalidate a previous review.

## Controls

Use `codex` in place of `claude` for the other client. Volume ranges from 0 to 1 and starts at 0.5.
Zero and mute leave every hook in place. Status reads the local choice without a write.

```powershell
& $setup $python claude status
& $setup $python claude select --pack 'D:\Voices\Chime'
& $setup $python claude volume --level 0.3
& $setup $python claude mute
& $setup $python claude unmute
```

## Updates and removal

Setup keeps a local copy for each client and version. Removing the catalog package leaves this copy and its hooks in place.
After an update, set `$setup` to the new script. Preview again and compare `installed` with `package`.
Review the new scripts before you refresh. Review changed commands in the client again.

```powershell
& $setup $python claude
& $setup $python claude refresh --reviewed REVIEW
```

To add `--start` or `--submit` later, remove the client, and then enable it with the flag.

If a refresh stops, close the client and repeat the preview and refresh.
If the owned sound groups show what happened, setup finishes or drops an interrupted update.
Each client guide gives the removal command for the local copy. Removal disables playback before it removes the exact commands.
If you changed or deleted a sound group, removal leaves your version and names the event in `left`.
It leaves private clips and version folders in place. After removal, you can discard the unused version folders.

## Recovery by hand

If setup reports that the sound hooks changed during recovery, it keeps its files and changes nothing.

1. Close the client.
2. In `%LOCALAPPDATA%\desktop-sounds`, back up the client files that exist. For Claude Code, use `claude.json` and `claude.pending`. For Codex, use `codex.json` and `codex.pending`.
3. In the JSON file, find `owned` and `previous`. In the pending record, use `state.owned` and `state.previous`. An interrupted first setup can leave only the pending record.
4. In the client hook file, remove only groups that exactly match a saved `owned` entry. Keep unrelated handlers.
5. To restore old Claude Code sounds, find each event in `previous`. If its group is missing, insert only the `group` value at the saved `index` under that event. If the lists conflict, stop and compare the backups. Do not duplicate a group.
6. Delete only the local client files from step 2. Keep the backup and private audio.
7. Preview again. If you restored old groups, follow the [migration steps](claude-code.md#migration-and-removal) and enable with `--migrate`. Otherwise, enable as usual.
