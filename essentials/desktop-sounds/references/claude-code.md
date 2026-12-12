# Claude Code on Windows

Follow [Windows setup](windows.md) first. Use the same PowerShell window and the review value for Claude Code.
Setup edits `settings.json` in `CLAUDE_CONFIG_DIR` or the default `~/.claude` folder.
Each [command hook](https://code.claude.com/docs/en/hooks#configure-an-async-hook) runs in the background.

```powershell
& $setup $python claude enable --pack 'D:\Voices\Bell' --reviewed REVIEW
```

The [event map](claude-code.json) uses `Stop` for finish and `Notification` with `permission_prompt` for attention.
A quick approval can end before [Claude sends a notification](https://code.claude.com/docs/en/hooks#notification).
Add `--start` for startup or `--submit` for prompt submission on the first enable.
Restart the client and inspect `/hooks`. A session can end before a sound finishes.

## Limits of the sounds

- The finish sound plays for each response. Background tasks and subagents can still run at that time.
- If another `Stop` hook or `/goal` continues the turn, the sound plays at the first stop. The later stops are silent.
- An API error or an interrupt plays no sound. Claude Code sends [another event](https://code.claude.com/docs/en/hooks#stopfailure) for them.
- A permission request of a subagent plays the attention sound. Its other events stay silent.

## Migration and removal

If the preview lists legacy groups, compare each index with your user file.
Keep the same pack to retain your voice. Match the old volume with the [local controls](windows.md#controls).
If each listed group only plays the old sound, add `--migrate` to the enable command.
Setup keeps broad startup and notification filters. To accept the new defaults instead, add `--defaults` too.
For a custom or mixed group, separate the old sound by hand before you enable this plugin.
Never use a removal tool that deletes an entire event or pack folder.

For removal after a cache change, use the local version from `status` in this path.
To restore the previous groups at their original positions, add `--restore`. This needs unchanged hook lists.

```powershell
$local = "$env:LOCALAPPDATA\desktop-sounds\claude\0.1.0\scripts\setup.ps1"
& $local $python claude remove
```
