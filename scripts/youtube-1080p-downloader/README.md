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
./download-1080p.sh [options] <youtube-url> [output-directory]
```

- `<youtube-url>` — required. A `youtube.com` or `youtu.be` link.
- `[output-directory]` — optional. Defaults to the current directory.

Options:

- `-c, --cookies FILE` — use a `cookies.txt` file for authentication.
- `-b, --cookies-from-browser SPEC` — read cookies from an installed
  browser (e.g. `chrome`, `firefox:profile-name`).
- `-h, --help` — show usage.

### Examples

```bash
# Download to the current directory
./download-1080p.sh "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# Download to a specific folder
./download-1080p.sh "https://youtu.be/dQw4w9WgXcQ" ~/Downloads/videos
```

The video is saved as an `.mp4` named after the video title.

## Cookies (fallback for blocked downloads)

YouTube occasionally rate-limits or blocks downloads from a given IP with
an `HTTP 403` error or a bot-check page — this is common on cloud/CI
machines and can also happen on regular connections. If that happens,
retry with cookies from a logged-in browser session:

```bash
# Read cookies directly from an installed, logged-in browser
./download-1080p.sh --cookies-from-browser chrome "https://youtu.be/dQw4w9WgXcQ"

# Or use an exported cookies.txt file (Netscape format), e.g. via the
# "Get cookies.txt LOCALLY" browser extension
./download-1080p.sh --cookies ~/cookies.txt "https://youtu.be/dQw4w9WgXcQ"
```

`--cookies` and `--cookies-from-browser` are mutually exclusive.

## Local app (paste a link, click Download)

`web_app.py` runs a small local web server and opens it in your default
browser — paste a link, optionally pick a browser to read cookies from,
choose a save folder, and click Download. It uses only the Python
standard library (no Tk/Tkinter), so it avoids the GUI-toolkit
compatibility issues some systems (notably certain macOS + Homebrew
`tcl-tk` combinations) run into.

### Run it

```bash
python3 web_app.py
```

This opens `http://127.0.0.1:<port>/` in your browser. Leave the
terminal window open while it's running; press Ctrl+C to stop it.

### Turn it into a double-clickable macOS app

1. Open **Automator** → **New Document** → **Application**.
2. Add a **Run Shell Script** action, set "Pass input" to **as arguments**,
   and enter (adjust the path if you saved the script elsewhere):
   ```bash
   /usr/bin/python3 "$HOME/yt-downloader/web_app.py"
   ```
3. Save it (e.g. as "YouTube Downloader") to Applications. Double-click it
   like any other app from then on — it'll open the downloader in your
   browser.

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
