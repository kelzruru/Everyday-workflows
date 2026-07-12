#!/usr/bin/env bash
#
# download-1080p.sh — Download a YouTube video in 1080p quality.
#
# Usage:
#   ./download-1080p.sh [options] <youtube-url> [output-directory]
#
# Options:
#   -c, --cookies FILE              Use a cookies.txt file for authentication
#                                    (Netscape format, e.g. exported via a
#                                    "Get cookies.txt" browser extension).
#   -b, --cookies-from-browser SPEC Read cookies directly from an installed
#                                    browser, e.g. "chrome" or "firefox:profile".
#   -h, --help                      Show this help message.
#
# Requirements:
#   - yt-dlp (https://github.com/yt-dlp/yt-dlp)
#   - ffmpeg (used by yt-dlp to merge separate video/audio streams)
#
# Examples:
#   ./download-1080p.sh "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
#   ./download-1080p.sh "https://youtu.be/dQw4w9WgXcQ" ~/Downloads/videos
#
#   # If YouTube blocks the download with a 403 or a bot-check page, retry
#   # with cookies from a logged-in session:
#   ./download-1080p.sh --cookies-from-browser chrome "https://youtu.be/dQw4w9WgXcQ"
#   ./download-1080p.sh --cookies ~/cookies.txt "https://youtu.be/dQw4w9WgXcQ"

set -euo pipefail

usage() {
  cat <<EOF >&2
Usage: $0 [options] <youtube-url> [output-directory]

Options:
  -c, --cookies FILE              Use a cookies.txt file for authentication
  -b, --cookies-from-browser SPEC Read cookies from an installed browser
                                   (e.g. "chrome", "firefox:profile")
  -h, --help                      Show this help message
EOF
  exit 1
}

COOKIES_FILE=""
COOKIES_FROM_BROWSER=""
POSITIONAL=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    -c|--cookies)
      [[ $# -ge 2 ]] || usage
      COOKIES_FILE="$2"
      shift 2
      ;;
    -b|--cookies-from-browser)
      [[ $# -ge 2 ]] || usage
      COOKIES_FROM_BROWSER="$2"
      shift 2
      ;;
    -h|--help)
      usage
      ;;
    --)
      shift
      POSITIONAL+=("$@")
      break
      ;;
    -*)
      echo "Error: unknown option '$1'" >&2
      usage
      ;;
    *)
      POSITIONAL+=("$1")
      shift
      ;;
  esac
done

if [[ ${#POSITIONAL[@]} -lt 1 || ${#POSITIONAL[@]} -gt 2 ]]; then
  usage
fi

if [[ -n "$COOKIES_FILE" && -n "$COOKIES_FROM_BROWSER" ]]; then
  echo "Error: use either --cookies or --cookies-from-browser, not both." >&2
  exit 1
fi

URL="${POSITIONAL[0]}"
OUTPUT_DIR="${POSITIONAL[1]:-.}"

if [[ ! "$URL" =~ ^https?://(www\.)?(youtube\.com|youtu\.be)/ ]]; then
  echo "Error: '$URL' does not look like a YouTube URL." >&2
  exit 1
fi

if [[ -n "$COOKIES_FILE" && ! -f "$COOKIES_FILE" ]]; then
  echo "Error: cookies file '$COOKIES_FILE' not found." >&2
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

COOKIE_ARGS=()
if [[ -n "$COOKIES_FILE" ]]; then
  COOKIE_ARGS=(--cookies "$COOKIES_FILE")
elif [[ -n "$COOKIES_FROM_BROWSER" ]]; then
  COOKIE_ARGS=(--cookies-from-browser "$COOKIES_FROM_BROWSER")
fi

echo "Downloading (1080p, falling back to the next best quality if unavailable):"
echo "  $URL"
echo "Output directory: $OUTPUT_DIR"
if [[ ${#COOKIE_ARGS[@]} -gt 0 ]]; then
  echo "Using cookies: ${COOKIE_ARGS[*]}"
fi

yt-dlp \
  "${COOKIE_ARGS[@]+"${COOKIE_ARGS[@]}"}" \
  --format "bestvideo[height<=1080]+bestaudio/best[height<=1080]" \
  --merge-output-format mp4 \
  --output "${OUTPUT_DIR}/%(title)s.%(ext)s" \
  --no-playlist \
  "$URL"

echo "Done."
