#!/usr/bin/env bash
#
# download-1080p.sh — Download a YouTube video in 1080p quality.
#
# Usage:
#   ./download-1080p.sh <youtube-url> [output-directory]
#
# Requirements:
#   - yt-dlp (https://github.com/yt-dlp/yt-dlp)
#   - ffmpeg (used by yt-dlp to merge separate video/audio streams)
#
# Examples:
#   ./download-1080p.sh "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
#   ./download-1080p.sh "https://youtu.be/dQw4w9WgXcQ" ~/Downloads/videos

set -euo pipefail

usage() {
  echo "Usage: $0 <youtube-url> [output-directory]" >&2
  exit 1
}

if [[ $# -lt 1 || $# -gt 2 ]]; then
  usage
fi

URL="$1"
OUTPUT_DIR="${2:-.}"

if [[ ! "$URL" =~ ^https?://(www\.)?(youtube\.com|youtu\.be)/ ]]; then
  echo "Error: '$URL' does not look like a YouTube URL." >&2
  exit 1
fi

for cmd in yt-dlp ffmpeg; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "Error: '$cmd' is required but was not found on PATH." >&2
    echo "Install it and try again (e.g. 'pip install -U yt-dlp' / 'brew install ffmpeg')." >&2
    exit 1
  fi
done

mkdir -p "$OUTPUT_DIR"

echo "Downloading (1080p, falling back to the next best quality if unavailable):"
echo "  $URL"
echo "Output directory: $OUTPUT_DIR"

yt-dlp \
  --format "bestvideo[height<=1080]+bestaudio/best[height<=1080]" \
  --merge-output-format mp4 \
  --output "${OUTPUT_DIR}/%(title)s.%(ext)s" \
  --no-playlist \
  "$URL"

echo "Done."
