# YouTube 1080p Downloader

A small terminal script that downloads a YouTube video in 1080p quality
(falling back to the next best available quality if 1080p isn't offered
for that video).

## Prerequisites

- [`yt-dlp`](https://github.com/yt-dlp/yt-dlp) — does the actual downloading.
  ```bash
  pip install -U yt-dlp
  # or: brew install yt-dlp
  ```
- [`ffmpeg`](https://ffmpeg.org/) — used by yt-dlp to merge the separate
  video and audio streams YouTube serves at higher resolutions.
  ```bash
  brew install ffmpeg      # macOS
  sudo apt install ffmpeg  # Debian/Ubuntu
  ```

## Usage

```bash
./download-1080p.sh <youtube-url> [output-directory]
```

- `<youtube-url>` — required. A `youtube.com` or `youtu.be` link.
- `[output-directory]` — optional. Defaults to the current directory.

### Examples

```bash
# Download to the current directory
./download-1080p.sh "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# Download to a specific folder
./download-1080p.sh "https://youtu.be/dQw4w9WgXcQ" ~/Downloads/videos
```

The video is saved as an `.mp4` named after the video title.

## How it works

The script calls `yt-dlp` with a format selector that picks the best
video stream at or below 1080p and pairs it with the best audio stream,
then muxes them into a single MP4 with `ffmpeg`. Playlists are ignored
(`--no-playlist`) so pasting a video URL that's part of a playlist only
downloads that one video.

## Notes

- Only download content you have the right to download (e.g. your own
  videos, or content whose license/terms permit it).
- If a video genuinely tops out below 1080p, yt-dlp will grab the
  highest resolution actually available.
