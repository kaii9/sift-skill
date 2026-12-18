# Sift CLI v1 Contract Reference (for `sift` Skill)

Minimum `sift-cli` version: `0.1.0` (recommended `0.3.0+`, `schemaVersion: 1`)
Minimum `sift-engine` version: `2.7.0` (recommended `2.8.0+`, local HTTP RPC/SSE + section subtitle alignment + subtitle cue indexing + parse cache + Tailscale companion loopback)

## Commands

| Command | Purpose | Side Effects |
| --- | --- | --- |
| `sift-cli doctor --json` | Verify local `127.0.0.1` connection, auth, versions, `capabilities`, and safe `engineSettings` (`maxConcurrent`, `speedLimitKbps`) | None (read-only) |
| `sift-cli inspect --json [--probe] -- '<URL>'` | Classify URL via `detectLinks`; with `--probe` (requires engine `readOnlyParse`), return read-only title, duration, subtitles, and quality options | None (no history write, no queue write) |
| `sift-cli download --json [flags] -- '<URL>'` | Parse single video webpage via SSE and submit 1 video or audio-only download task | Queues at most 1 media task; disables cloud upload and danmaku |
| `sift-cli tasks --json [--wait] ['<TASK_ID>']` | List media queue, inspect one task, or wait (`--wait`) until terminal state with disk existence & attachments verification | None (read-only) |
| `sift-cli search --json [flags] -- '<TEXT>'` | Search local library titles and subtitle cues (`startMs`/`endMs`/`timecode`) | None (read-only) |

## Download Flags

- `--quality <cap>` / `-q <cap>`: Maximum video resolution cap (`1080p`, `720p`, `480p`, `2k`, `4k`, etc.). Selects highest **known** resolution `<= cap`; fails with `QUALITY_UNAVAILABLE` if unsatisfied. Omit to use engine preferred video option. Cannot be combined with `--audio`.
- `--audio` / `--audio-format <best|mp3|aac|opus>`: Download audio-only track (`sift-cli >= 0.3.0`; `--audio-format` implies `--audio`).
- `--subtitle`: Request best-effort subtitle download (automatically trimmed and time-shifted for clips).
- `--output <dir>` / `-o <dir>`: Custom output directory.
- `--start <sec>` and `--end <sec>`: Paired finite numbers (`0 <= start < end`), bounded by known video duration. Precise cutting is enabled by default.
- `--precise=false`: Optional fast keyframe cut when explicitly requested.
- `--overwrite`: Allow overwriting an existing file.
- `--request-id <id>`: Optional idempotency key (1–128 chars) deduplicated by Sift Engine when `capabilities.clientRequestId == true`.
- `--parse-timeout <dur>`: Override SSE parse wait timeout (default `90s`).

## Tasks Wait Flags (`sift-cli >= 0.3.0`)

- `--wait`: Poll `TASK_ID` until terminal (`done`, `exists`, `failed`, `canceled`) or `--wait-timeout` expires (requires `TASK_ID`).
- `--poll-interval <dur>`: Poll interval (`100ms`–`30s`, default `2s`).
- `--wait-timeout <dur>`: Maximum wait duration (default `10m`); on expiry returns exit `0` (`ok: true`) with live `TaskView` and warning `WAIT_TIMEOUT`.

## Exit Codes

| Exit | Meaning | Agent Action |
| --- | --- | --- |
| `0` | Command succeeded (`ok: true`) | Check `data.status` for `tasks`, check `warnings` if present |
| `2` | Invalid arguments, flags, range, quality, or config syntax | Fix user-facing parameter error or ask user; never swap inverted ranges |
| `3` | Local engine unreachable, token missing/insecure, redirect blocked, or 401/403 auth failure | Give local setup/remediation steps; never ask user to paste token in chat |
| `4` | Unsupported source, parse error/timeout, quality cap unavailable, out-of-bounds range, or `DIRECT_FILE_FALLBACK` | Explain limitation or exact reason; point unsupported sources to Sift desktop app |
| `5` | `SUBMISSION_UNKNOWN`, `DOWNLOAD_REJECTED`, `TASK_NOT_FOUND`, or engine error | On `SUBMISSION_UNKNOWN`, NEVER retry `download`; run `sift-cli tasks --json` first |

## Key Error Codes

- `TOKEN_MISSING` / `INSECURE_CONFIG` / `AUTH_FAILED` / `ENGINE_UNREACHABLE`: Local configuration or engine runtime issue (exit 3).
- `INVALID_RANGE` (exit 2) / `RANGE_OUT_OF_BOUNDS` (exit 4): Invalid or out-of-bounds clip range.
- `QUALITY_UNAVAILABLE` (exit 4): Requested `--quality` cap cannot be matched by known video resolutions.
- `UNSUPPORTED_SOURCE` (exit 4): Direct file, cloud drive, magnet, Telegram, playlist/collection, gallery, or multiple URLs.
- `PROBE_UNSUPPORTED` (exit 4): `--probe` requested against an engine build lacking `readOnlyParse: true`.
- `DIRECT_FILE_FALLBACK` (exit 4): Engine fell back to direct file during parse; check Sift desktop queue before retrying.
- `PARSE_FAILED` (exit 4): Inspect `error.details.needsLogin` to advise logging in via Sift desktop app.
- `SUBMISSION_UNKNOWN` (exit 5, `retryable: false`): Transport/decode failure after sending `download`; check `sift-cli tasks --json` before any further action.
- `TASK_NOT_FOUND` (exit 5): Specified `taskId` is not in the media queue.

## Key Warning Codes

- `NO_SUBTITLES_DETECTED` (`download`): Parse metadata reported no subtitles; engine still attempts best-effort fetch.
- `SUBTITLE_MISSING` (`tasks`): Completed task requested subtitles, but no subtitle file was delivered; primary video is preserved.
- `PRIMARY_FILE_MISSING` (`tasks`): Task status is complete, but primary file is absent on disk.
- `WAIT_TIMEOUT` (`tasks`): `--wait` expired while the task is still active (`queued`/`running`/`merging`); returns `ok: true` with current live progress.
- `SUBTITLE_SEARCH_UNSUPPORTED` (`search`): Connected engine build lacks subtitle cue indexing.
