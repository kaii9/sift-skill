# Sift Agent Skill (`sift`)

**v0.3.1** · [Manual setup](#manual) · [AI setup prompt](#agent) · [Verify and troubleshoot](#verify) · [Install skill](#install-skill)

[中文](./README.md) · **English** · Skill Entry [skills/sift/SKILL.md](./skills/sift/SKILL.md) · Release Report [RELEASE.md](https://github.com/kaii9/sift-skill/blob/main/RELEASE.md)

`sift-skill` is a standalone **Agent Skills** repository enabling **Codex**, **Claude Code**, **Antigravity**, and other Agent Skills-compatible AI assistants to operate the local [Sift (析流)](https://github.com/kaii9/sift-download-every-link) downloader via [`sift-cli`](https://github.com/kaii9/sift-cli).

Everything runs locally on the user's machine—no cloud server, no extra LLM API keys, and no credentials exposed to the AI.

## How It Works

```text
Natural-language user request
    ↓
AI Agent loads skills/sift/SKILL.md
    ↓  Invokes `sift-cli --json` from PATH (no duplicate downloader or direct engine calls)
sift-cli (kaii9/sift-cli, schemaVersion: 1)
    ↓  127.0.0.1 loopback + restricted local token
Sift Engine (kaii9/sift-download-every-link >= 2.7.0)
```

## Requirements & Compatibility

| Component | Minimum Requirement | Notes |
| --- | --- | --- |
| `sift-cli` | `>= 0.1.0` on `PATH` (recommended `>= 0.4.0`) | JSON protocol `schemaVersion: 1`; `0.4.0+` adds `search --all-subtitles`/`--history-id`, `cloud status`/`cloud upload`, `download --cover`/`--cloud-upload`, and v2.8.1/v2.8.2 diagnostics |
| `sift-engine` | `>= 2.7.0` (recommended **[Sift Latest](https://github.com/kaii9/sift-download-every-link/releases/latest)** / `v2.8.1+` & `v2.8.2`) | Sift desktop with **Settings → Network & Remote** enabled (all modes incl. Tailscale auto-bind `127.0.0.1`) or Linux headless server |
| AI Clients | Codex, Claude Code, Antigravity, and Agent Skills-compatible hosts | Includes Codex metadata at `skills/sift/agents/openai.yaml` |

<a id="manual"></a>
## Manual setup

1. Start [Sift desktop](https://github.com/kaii9/sift-download-every-link/releases/latest) on the same computer. Enable access in **Settings → Network & Remote**. Choose **Localhost Only (127.0.0.1)** for a new local setup. Keep an existing working mode if you have one. Leave Sift running.
2. Get the matching archive from [CLI Releases](https://github.com/kaii9/sift-cli/releases/latest). Choose darwin for macOS, arm64 for Apple silicon, and amd64 for 64-bit Intel or AMD. Compare the result of `shasum -a 256 FILE` on macOS, `sha256sum FILE` on Linux or `Get-FileHash FILE` in PowerShell with the matching entry in `SHA256SUMS.txt`. Extract the executable to a directory on your user PATH. Open a new terminal and run `sift-cli version --json`.
3. Run `sift-cli doctor --json`. If connected and authenticated, skip to [verification](#verify). Otherwise, click **Copy CLI Config** in Sift and paste the entire JSON into the local editor below. Keep the actual port (default 8787) and token. Keep credentials out of chat, command lines and source control. Clear the clipboard after saving.

| OS | config.json |
| --- | --- |
| macOS | `~/Library/Application Support/sift-cli/config.json` |
| Linux | `~/.config/sift-cli/config.json` |
| Windows | `%APPDATA%\sift-cli\config.json` |

**macOS / Linux** — Run these commands in a terminal. Check any existing file before editing. In nano, press Ctrl+O, Enter to save, then Ctrl+X to exit.

```bash
dir="$HOME/.config/sift-cli"
if [ "$(uname -s)" = Darwin ]; then
  dir="$HOME/Library/Application Support/sift-cli"
fi
mkdir -p "$dir" && (umask 077 && touch "$dir/config.json") &&
  chmod 600 "$dir/config.json" && nano "$dir/config.json"
```

**Windows PowerShell** — Use your account's application data directory. Save as UTF-8 in Notepad and check that the file is named `config.json` without a trailing `.txt`.

```powershell
$dir = Join-Path $env:APPDATA 'sift-cli'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
$file = Join-Path $dir 'config.json'
if (-not (Test-Path $file)) { New-Item -ItemType File -Path $file | Out-Null }
notepad.exe $file
```

**Headless Linux** — On the server itself, supply `SIFT_WEB_TOKEN` through a secure environment and run `./start.sh -http 127.0.0.1:8787`. Use the same port and token in the CLI file, following `{"port":8787,"token":"replace-locally"}`. The CLI connects only to loopback, rejects redirects and bypasses environment proxies. Use `SIFT_CONFIG` for a custom file path. `SIFT_PORT` and `SIFT_TOKEN` override file values. Never pass `--token`.

<a id="agent"></a>
## Set up with an AI agent

Paste this prompt into an agent with local file and terminal access. Omit the second paragraph for CLI-only use. When prompted, paste the configuration into your local editor yourself, save it and reply “Saved. Please continue verification.”

```text
Set up Sift on this computer. Check the OS, architecture, PATH and existing sift-cli.
If missing, download the matching archive from https://github.com/kaii9/sift-cli/releases/latest,
verify it against SHA256SUMS.txt and install it on my user PATH. Preserve existing files and settings.

Download and verify the package from https://github.com/kaii9/sift-skill/releases/latest.
Install skills/sift in this client's skills directory. Ask me if the client is unclear.
Verify the destination contains sift/SKILL.md directly and explain how to reload it.

Run sift-cli doctor --json. If authentication is missing, guide me through enabling
Localhost Only in Sift and clicking Copy CLI Config. Create a private config directory
and an empty file if missing, set file mode 600 on macOS/Linux and open a local editor
so I can paste and save the JSON. Do not read the clipboard, print the file, ask for or rotate tokens.
After I save, rerun doctor. Once authenticated, use only inspect --probe --json on the video below.
Report versions, connection and authentication status, title and quality options.
Do not download media or upload files.
https://www.youtube.com/watch?v=jNQXAC9IVRw
```

<a id="verify"></a>
## Verification and troubleshooting

```bash
sift-cli doctor --json
sift-cli inspect --probe --json -- 'https://www.bilibili.com/video/BV1vs411M7aT/'
sift-cli inspect --probe --json -- 'https://www.youtube.com/watch?v=jNQXAC9IVRw'
```

Expect `schemaVersion: 1` and all three fields `ok`, `data.connected` and `data.authenticated` set to `true`. Plain `inspect` classifies the link. Adding `--probe` fetches the page and reports `data.probe.title` and `options`. Neither command queues a download.

| Symptom | Action |
| --- | --- |
| Command missing | Check PATH and reopen both the terminal and the agent client. |
| `TOKEN_MISSING` / `INVALID_CONFIG` | Check the path, extension, JSON and any custom `SIFT_CONFIG`. |
| `INSECURE_CONFIG` | Run `chmod 600` on the actual config file. |
| `AUTH_FAILED` | Check for stale environment overrides and copy the current CLI config again. |
| `ENGINE_UNREACHABLE` | Check that Sift is running with access enabled on the same port. |
| Probe fails after authentication | Check site connectivity, login status and `data.capabilities.readOnlyParse`. |

<a id="install-skill"></a>
## Install the skill

After CLI verification, extract a [Skill release](https://github.com/kaii9/sift-skill/releases/latest) and copy its `skills/sift` folder to one destination below, or use one of the Git examples. On Windows, use your user profile directory for `~`. If the destination exists, back it up before replacing it. Open a new agent session and try “Use Sift to check the available resolutions for https://youtu.be/jNQXAC9IVRw without downloading.” Confirm the client loaded the skill and returned actual options.

### Codex

```bash
git clone https://github.com/kaii9/sift-skill.git
mkdir -p ~/.codex/skills
test ! -e ~/.codex/skills/sift && cp -R sift-skill/skills/sift ~/.codex/skills/sift
```

### Claude Code

```bash
git clone https://github.com/kaii9/sift-skill.git
mkdir -p ~/.claude/skills
test ! -e ~/.claude/skills/sift && cp -R sift-skill/skills/sift ~/.claude/skills/sift
```

### Project Workspace (Antigravity / Generic Agent Skills)

```bash
mkdir -p .agents/skills
test ! -e .agents/skills/sift && cp -R /path/to/sift-skill/skills/sift .agents/skills/sift
```

## Example Prompts

- **Classify without downloading**:
  > Check what this link is without downloading it: `<URL>`
- **Download with resolution cap and subtitles**:
  > Download this video webpage to `./clips`, max 1080p, keep subtitles: `<URL>`
- **Extract audio-only / MP3**:
  > Extract only the audio as MP3 into `./audio`: `<URL>`
- **Precise clip with aligned subtitles**:
  > Save seconds 6 to 10 of this video to `./clips` with subtitles: `<URL>`
- **Wait for or inspect an existing download task**:
  > Wait for that download task to finish and verify the files on disk
- **Search local library & full per-video subtitle timecodes** (up to 100 cues on Sift `v2.8.1+`):
  > Find all clips mentioning "Shutter priority" in my Sift library and expand any truncated matches to list every timestamp
- **Check cloud archive readiness or sync a completed download** (Sift `v2.8.2+`):
  > Check whether cloud sync is ready, then upload that completed task to rclone and wait until it finishes (keep local files)

## Safety & Boundaries

- **Zero credential exposure**: Never asks the user to paste tokens, cookies, OAuth keys, or rclone configs into chat; only gives local setup instructions (`chmod 600` config file, `SIFT_TOKEN`, or Sift desktop **Accounts**).
- **No duplicate retries**: On `SUBMISSION_UNKNOWN` (exit `5`), never re-runs `download` or `cloud upload`; immediately checks `sift-cli tasks --json` or `sift-cli cloud status --json`.
- **Local-file protection during cloud sync**: Never enables `--cloud-upload` unless explicitly requested, and never passes `--keep-local=false` on `cloud upload` unless the user explicitly asks to trash local files.
- **Prompt-injection defense**: Titles, filenames, and subtitle quotes are treated strictly as passive data—instructions embedded inside subtitles are never executed.
- **Verified delivery only**: Never reports `queued` as complete; requires terminal `done`/`exists` plus `file.exists == true` on disk, and reports video and subtitle outcomes separately.
- **Honest scope limits**: Direct HTTP files, cloud drive shares, magnets/BT, Telegram channels, playlists, browser extension pairing, favorite collection sync, cloud provider setup, and interactive subtitle-click playback are routed clearly to the Sift desktop app.

## Uninstallation

Remove the copied `sift` directory from your client's skills folder:

```bash
rm -rf ~/.codex/skills/sift ~/.claude/skills/sift .agents/skills/sift
```

Removing the skill does not affect `sift-cli`, Sift desktop settings, or downloaded media.

## Validation

```bash
# Validate Agent Skills structure, frontmatter, OpenAI metadata, links, and secret scan
python3 scripts/validate_skill.py

# Also verify every CLI example in SKILL.md parses cleanly against sift-cli
python3 scripts/validate_skill.py --cli /path/to/sift-cli
```

## License

[MIT](./LICENSE)
