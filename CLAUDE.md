# Everyday Workflows

Public repo of small, readable, shareable terminal scripts (macOS-first, M4 MacBook Pro).

## Scope
Only standalone utility scripts. App projects, ATD business tools, and the YouTube factory live in their own repos.

## Layout
- `scripts/<name>/` — one folder per script: the script + a README (usage, deps, example).
- Root `README.md` table lists every script — update it when adding one.

## Conventions
- Bash (`set -euo pipefail`) or Python via `uv run --script` with inline deps.
- Check for required tools up front (e.g. `command -v yt-dlp ffmpeg`) with a Homebrew install hint.
- Public repo: no secrets, no personal paths, no client data.
- Downloads: only content you have rights to.

## Backlog (from past sessions)
youtube-to-mp3 (yt-dlp), video analyze/encode script, autofill data import, upload-speed check.
