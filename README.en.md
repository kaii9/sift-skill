# Sift Agent Skill (`sift`)

[中文](./README.md) · **English** · Skill Entry [skills/sift/SKILL.md](./skills/sift/SKILL.md) · Release Report [RELEASE.md](./RELEASE.md)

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

## Installation

First install and configure [`kaii9/sift-cli`](https://github.com/kaii9/sift-cli) and verify `sift-cli doctor --json` returns `"ok": true`.

You can download and extract an archive from [GitHub Releases](https://github.com/kaii9/sift-skill/releases/latest), or clone the repository and copy `skills/sift` into your client's skills directory:

### Codex

```bash
git clone https://github.com/kaii9/sift-skill.git
mkdir -p ~/.codex/skills
cp -R sift-skill/skills/sift ~/.codex/skills/sift
```

### Claude Code

```bash
git clone https://github.com/kaii9/sift-skill.git
mkdir -p ~/.claude/skills
cp -R sift-skill/skills/sift ~/.claude/skills/sift
```

### Project Workspace (Antigravity / Generic Agent Skills)

```bash
mkdir -p .agents/skills
cp -R /path/to/sift-skill/skills/sift .agents/skills/sift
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
