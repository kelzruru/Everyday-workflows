#!/usr/bin/env python3
"""Local web app: paste a YouTube link, download it in 1080p.

Runs a small local HTTP server and opens it in your default browser.
Uses only the Python standard library, so it avoids Tk/Tkinter
compatibility issues some systems hit with GUI toolkits.
"""

import json
import os
import shutil
import subprocess
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = "127.0.0.1"

YOUTUBE_URL_PREFIXES = ("http://youtube.com/", "http://www.youtube.com/",
                         "https://youtube.com/", "https://www.youtube.com/",
                         "http://youtu.be/", "https://youtu.be/")

state_lock = threading.Lock()
state = {"status": "idle", "lines": [], "output_dir": None}

PAGE = """<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>YouTube 1080p Downloader</title>
<style>
  body { font-family: -apple-system, sans-serif; max-width: 640px; margin: 40px auto; padding: 0 16px; }
  input, select, button { font-size: 14px; padding: 8px; }
  input[type=text] { width: 100%; box-sizing: border-box; }
  label { display: block; margin-top: 16px; font-weight: 600; }
  button { margin-top: 16px; cursor: pointer; }
  pre { background: #111; color: #0f0; padding: 12px; height: 220px; overflow-y: auto; margin-top: 16px; white-space: pre-wrap; }
</style>
</head>
<body>
  <h2>YouTube 1080p Downloader</h2>
  <label>YouTube link</label>
  <input type="text" id="url" placeholder="https://www.youtube.com/watch?v=...">
  <label>Save to</label>
  <input type="text" id="outdir" value="__DEFAULT_DIR__">
  <label>Cookies from browser (use if YouTube blocks the download)</label>
  <select id="cookies">
    <option>None</option>
    <option>Chrome</option>
    <option>Firefox</option>
    <option>Safari</option>
    <option>Brave</option>
    <option>Edge</option>
  </select>
  <button id="go" onclick="startDownload()">Download</button>
  <pre id="log"></pre>
<script>
async function startDownload() {
  const btn = document.getElementById('go');
  const log = document.getElementById('log');
  log.textContent = '';
  btn.disabled = true;
  btn.textContent = 'Downloading...';
  const body = {
    url: document.getElementById('url').value,
    output_dir: document.getElementById('outdir').value,
    cookie_browser: document.getElementById('cookies').value
  };
  const res = await fetch('/download', {method: 'POST', body: JSON.stringify(body)});
  if (!res.ok) {
    log.textContent = await res.text();
    btn.disabled = false;
    btn.textContent = 'Download';
    return;
  }
  poll();
}
async function poll() {
  const res = await fetch('/status');
  const data = await res.json();
  const log = document.getElementById('log');
  log.textContent = data.lines.join('');
  log.scrollTop = log.scrollHeight;
  const btn = document.getElementById('go');
  if (data.status === 'running') {
    setTimeout(poll, 1000);
  } else {
    btn.disabled = false;
    btn.textContent = 'Download';
    if (data.status === 'done') alert('Saved to ' + data.output_dir);
    if (data.status === 'error') alert('Download failed — see log');
  }
}
</script>
</body>
</html>
"""


def is_youtube_url(url):
    return url.startswith(YOUTUBE_URL_PREFIXES)


def build_command(url, output_dir, cookie_browser):
    cmd = ["yt-dlp"]
    if cookie_browser != "None":
        cmd += ["--cookies-from-browser", cookie_browser.lower()]
    cmd += [
        "--format", "bestvideo[height<=1080]+bestaudio/best[height<=1080]",
        "--merge-output-format", "mp4",
        "--output", os.path.join(output_dir, "%(title)s.%(ext)s"),
        "--no-playlist",
        url,
    ]
    return cmd


def run_download(cmd, output_dir):
    with state_lock:
        state["status"] = "running"
        state["lines"] = []
        state["output_dir"] = output_dir
    try:
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in process.stdout:
            with state_lock:
                state["lines"].append(line)
        process.wait()
        with state_lock:
            state["status"] = "done" if process.returncode == 0 else "error"
    except Exception as exc:
        with state_lock:
            state["lines"].append(str(exc))
            state["status"] = "error"


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send(self, code, payload, content_type):
        self.send_response(code)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path == "/":
            html = PAGE.replace("__DEFAULT_DIR__", os.path.expanduser("~/Downloads"))
            self._send(200, html.encode(), "text/html")
        elif self.path == "/status":
            with state_lock:
                payload = json.dumps(state).encode()
            self._send(200, payload, "application/json")
        else:
            self._send(404, b"not found", "text/plain")

    def do_POST(self):
        if self.path != "/download":
            self._send(404, b"not found", "text/plain")
            return

        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length) or b"{}")
        url = (body.get("url") or "").strip()
        output_dir = (body.get("output_dir") or os.path.expanduser("~/Downloads")).strip()
        cookie_browser = body.get("cookie_browser") or "None"

        if not is_youtube_url(url):
            self._send(400, b"That doesn't look like a youtube.com or youtu.be link.", "text/plain")
            return

        for tool in ("yt-dlp", "ffmpeg"):
            if not shutil.which(tool):
                msg = f"'{tool}' was not found. Install it first, e.g. brew install yt-dlp ffmpeg"
                self._send(400, msg.encode(), "text/plain")
                return

        with state_lock:
            if state["status"] == "running":
                self._send(409, b"A download is already running.", "text/plain")
                return

        os.makedirs(output_dir, exist_ok=True)
        cmd = build_command(url, output_dir, cookie_browser)
        threading.Thread(target=run_download, args=(cmd, output_dir), daemon=True).start()
        self._send(200, b"started", "text/plain")


def main():
    server = ThreadingHTTPServer((HOST, 0), Handler)
    port = server.server_address[1]
    url = f"http://{HOST}:{port}/"
    threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    print(f"YouTube downloader running at {url} (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
