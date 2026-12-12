# Codex on Windows

Follow [Windows setup](windows.md) first. Use the same PowerShell window and the review value for Codex.
Setup edits only `hooks.json` in `CODEX_HOME` or the default `~/.codex` folder.
[Codex can run matching hooks from several sources](https://learn.chatgpt.com/docs/hooks).
Inspect `/hooks` and the separate `notify` command before you enable sounds. Leave unrelated handlers in place.

```powershell
& $setup $python codex enable --pack 'D:\Voices\Reed' --reviewed REVIEW
```

The [event map](codex.json) uses `Stop` for finish and `PermissionRequest` for attention.
Attention signals a request before the user decides. Each separate request can play a sound.
Add `--start` for startup or `--submit` for prompt submission on the first enable.

Restart Codex. Review the exact commands in `/hooks` after setup and each refresh.
If you do not recognize a command, leave it untrusted. Setup never changes trust or policy.
When a session ends, the client can cancel a background command.

For removal after a cache change, use the local version from `status` in this path.
Restart Codex and make sure that the other hooks remain.

```powershell
$local = "$env:LOCALAPPDATA\desktop-sounds\codex\0.1.0\scripts\setup.ps1"
& $local $python codex remove
```
