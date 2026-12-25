# Sift CLI v1 Contract Reference (for `sift` Skill)

Minimum `sift-cli` version: `0.1.0` (recommended `0.4.0+`, `schemaVersion: 1`)
Minimum `sift-engine` version: `2.7.0` (recommended `2.8.2+`: local HTTP RPC/SSE, section subtitle alignment, subtitle cue indexing, parse cache, Tailscale companion loopback, v2.8.1 custom naming & `historySubtitleMatches`, and v2.8.2 unified multi-target cloud sync)

## Commands

| Command | Purpose | Side Effects |
| --- | --- | --- |
| `sift-cli doctor --json` | Verify local `127.0.0.1` connection, auth, versions, `capabilities`, safe `engineSettings` (concurrency, speed limit, v2.8.1 naming), and sanitized v2.8.2 `cloud` readiness | None (read-only) |
| `sift-cli inspect --json [--probe] -- '<URL>'` | Classify URL via `detectLinks`; with `--probe` (requires engine `readOnlyParse`), return read-only title, duration, subtitles, and quality options | None (no history write, no queue write) |
| `sift-cli download --json [flags] -- '<URL>'` | Parse single video webpage via SSE and submit 1 video or audio-only download task | Queues at most 1 media task; disables danmaku and defaults cloud upload to false |
| `sift-cli tasks --json [--wait] ['<TASK_ID>']` | List media queue, inspect one task, or wait (`--wait`) until terminal state with disk existence & attachments verification | None (read-only) |
| `sift-cli search --json [flags] -- '<TEXT>'` | Search local library titles & subtitle cues; `--all-subtitles` / `--history-id <ID>` retrieve up to 100 cues via v2.8.1 `historySubtitleMatches` | None (read-only) |
| `sift-cli cloud status --json [--job-id <ID>] [--wait]` | Inspect sanitized v2.8.2 multi-target cloud readiness (`gdrive`, `quark`, `rclone`) and jobs, or wait on a single job | None (read-only) |
| `sift-cli cloud upload --json (--task <ID> \| --path <P>) [flags]` | Submit a completed local Sift artifact to ready cloud target(s) (`keepLocal: true` by default) | Submits cloud upload once; never auto-retries on disconnect |

## Global Flags

- `--json`: Output a single structured JSON envelope on stdout (diagnostics go to stderr).
- `--port <int>`: Override local loopback port (default `8787`, env `SIFT_PORT`).
- `--config <path>`: Explicit config JSON file path (env `SIFT_CONFIG`).
- `--timeout <dur>`: Override per-RPC timeout (default `15s`; submission default `30s`).
- `--token`: **Forbidden** (exits `2` `INVALID_ARGUMENT`); configure a `chmod 600` config file or `SIFT_TOKEN`.

## Download Flags

- `--quality <cap>` / `-q <cap>`: Maximum video resolution cap (`1080p`, `720p`, `480p`, `2k`, `4k`, etc.). Selects highest **known** resolution `<= cap`; fails with `QUALITY_UNAVAILABLE` if unsatisfied. Omit to use engine preferred video option. Cannot be combined with `--audio`.
- `--audio` / `--audio-format <best|mp3|aac|opus>`: Download audio-only track (`sift-cli >= 0.3.0`; `--audio-format` implies `--audio`).
- `--subtitle`: Request best-effort subtitle download (automatically trimmed and time-shifted for clips).
- `--cover`: Also save cover thumbnail image (`sift-cli >= 0.4.0`).
- `--cloud-upload`: Opt-in auto-sync after download finishes (`sift-cli >= 0.4.0`; default `false`; preflights `cloudStatus` on v2.8.2+ and fails fast with `CLOUD_NOT_READY` if no target is ready).
- `--output <dir>` / `-o <dir>`: Custom output directory.
- `--start <sec>` and `--end <sec>`: Paired finite numbers (`0 <= start < end`), bounded by known video duration. Precise cutting is enabled by default.
- `--precise=false`: Optional fast keyframe cut when explicitly requested.
- `--overwrite`: Allow overwriting an existing file.
- `--request-id <id>`: Optional idempotency key (1–128 chars) deduplicated by Sift Engine when `capabilities.clientRequestId == true`.
- `--parse-timeout <dur>`: Override SSE parse wait timeout (default `90s`).

## Search Flags (`sift-cli >= 0.4.0` additions)

- `--history-id <id>`: Query up to 100 matching subtitle cues within one specific recording (`historySubtitleMatches`, Sift `v2.8.1+`). Cannot be combined with `--limit`, `--content-type`, `--source`, or `--all-subtitles`. Returns a top-level object (`data.historyId`, `data.count`, `data.truncated`, `data.subtitleMatches`) rather than `data.items[]`.
- `--all-subtitles`: Automatically expand any library item hitting the 5-cue `historyList` cap up to 100 cues via `historySubtitleMatches` (falls back gracefully to 5 cues with warning `SUBTITLE_EXPAND_UNSUPPORTED` on `< 2.8.1`). Note: `items[].subtitleMatchesTruncated` uses `omitempty` and is present only when `true`.

## Tasks & Cloud Wait Flags

- `--wait`: Poll `TASK_ID` (`tasks`) or `--job-id <ID>` (`cloud status`) until terminal (`done`, `exists`, `failed`, `canceled`) or `--wait-timeout` expires.
- `--poll-interval <dur>`: Poll interval (`100ms`–`30s`, default `2s`).
- `--wait-timeout <dur>`: Maximum wait duration (default `10m`); on expiry returns exit `0` (`ok: true`) with live status and warning `WAIT_TIMEOUT`.

## Cloud Upload Flags (`sift-cli >= 0.4.0`, Sift `v2.8.2+`)

- `--task <TASK_ID>` or `--path <MANAGED_PATH>`: Exactly one required. `--task` verifies task is `done`/`exists` with existing local output; `--path` must be inside Sift's download dir or registered in history (enforced server-side).
- `--provider <list>`: Optional comma-separated subset of `gdrive`, `quark`, `rclone`. Omit to use Sift's currently selected & ready targets.
- `--keep-local[=bool]`: Keep local files after upload (default `true`; never set `false` unless the user explicitly requested deleting local files).

## Exit Codes

| Exit | Meaning | Agent Action |
| --- | --- | --- |
| `0` | Command succeeded (`ok: true`) | Check `data.status` for `tasks`/`cloud`, check `warnings` if present |
| `2` | Invalid arguments, flags, range, quality, or config syntax | Fix user-facing parameter error or ask user; never swap inverted ranges |
| `3` | Local engine unreachable, token missing/insecure, redirect blocked, or 401/403 auth failure | Give local setup/remediation steps; never ask user to paste token in chat |
| `4` | Unsupported source/feature, parse error/timeout, quality unavailable, out-of-bounds range, `CLOUD_NOT_READY`, or `DIRECT_FILE_FALLBACK` | Explain limitation or exact reason; point unsupported/desktop-only flows to Sift desktop app |
| `5` | `SUBMISSION_UNKNOWN`, `DOWNLOAD_REJECTED`, `TASK_NOT_FOUND`, `CLOUD_JOB_NOT_FOUND`, or engine error | On `SUBMISSION_UNKNOWN`, NEVER retry mutating command; run `tasks` or `cloud status` first |

## Key Error Codes

- `TOKEN_MISSING` / `INSECURE_CONFIG` / `AUTH_FAILED` / `ENGINE_UNREACHABLE`: Local configuration or engine runtime issue (exit 3).
- `INVALID_RANGE` (exit 2) / `RANGE_OUT_OF_BOUNDS` (exit 4): Invalid or out-of-bounds clip range.
- `QUALITY_UNAVAILABLE` (exit 4): Requested `--quality` cap or `--audio-format` cannot be matched.
- `UNSUPPORTED_SOURCE` (exit 4): Direct file, cloud drive, magnet, Telegram, playlist/collection, gallery, or multiple URLs.
- `PROBE_UNSUPPORTED` (exit 4): `--probe` requested against an engine build lacking `readOnlyParse: true`.
- `SUBTITLE_DETAIL_UNSUPPORTED` (exit 4): `search --history-id` requested against an engine build `< 2.8.1`.
- `CLOUD_UNSUPPORTED` (exit 4): `cloud` command requested against an engine build `< 2.8.2`.
- `CLOUD_NOT_READY` (exit 4): `--cloud-upload` or `cloud upload` requested while no targeted/selected cloud provider is ready.
- `TASK_NOT_COMPLETED` (exit 4): `cloud upload --task` targeted a task not yet `done`/`exists`.
- `DIRECT_FILE_FALLBACK` (exit 4): Engine fell back to direct file during parse; check Sift desktop queue before retrying.
- `PARSE_FAILED` (exit 4): Inspect `error.details.needsLogin` to advise logging in via Sift desktop **Accounts** (or `cookies.txt` fallback on headless servers).
- `SUBMISSION_UNKNOWN` (exit 5, `retryable: false`): Transport/decode failure after sending `download` or `cloudUpload`; check `sift-cli tasks --json` or `sift-cli cloud status --json` before any further action.
- `TASK_NOT_FOUND` / `CLOUD_JOB_NOT_FOUND` (exit 5): Specified ID is not present in Sift.

## Key Warning Codes

- `NO_SUBTITLES_DETECTED` (`download`): Parse metadata reported no subtitles; engine still attempts best-effort fetch.
- `CLOUD_DELETE_LOCAL_ENABLED` (`download`, `cloud upload`): Sift will move local files to Trash after all targeted cloud uploads succeed (`keepLocal=false`).
- `CLOUD_STATUS_UNVERIFIED` (`download`): `--cloud-upload` was sent against an engine `< 2.8.2` without `cloudStatus` preflight.
- `SUBTITLE_MISSING` (`tasks`): Completed task requested subtitles, but no subtitle file was delivered; primary video is preserved.
- `PRIMARY_FILE_MISSING` (`tasks`): Task status is complete, but primary file is absent on disk.
- `WAIT_TIMEOUT` (`tasks`, `cloud status`): `--wait` expired while the task/job is still active; returns `ok: true` with current live progress.
- `SUBTITLE_SEARCH_UNSUPPORTED` (`search`): Connected engine build lacks subtitle cue indexing.
- `SUBTITLE_EXPAND_UNSUPPORTED` (`search`): `--all-subtitles` used on engine `< 2.8.1`; kept initial 5 cues per item.
