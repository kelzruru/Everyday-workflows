#!/usr/bin/env python3
"""Simple desktop app: paste a YouTube link, download it in 1080p."""

import os
import queue
import shutil
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

YOUTUBE_URL_PREFIXES = ("http://youtube.com/", "http://www.youtube.com/",
                         "https://youtube.com/", "https://www.youtube.com/",
                         "http://youtu.be/", "https://youtu.be/")

COOKIE_BROWSERS = ["None", "Chrome", "Firefox", "Safari", "Brave", "Edge"]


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


class DownloaderApp:
    def __init__(self, root):
        self.root = root
        root.title("YouTube 1080p Downloader")
        root.geometry("560x420")
        root.resizable(False, False)

        pad = {"padx": 10, "pady": 6}

        ttk.Label(root, text="YouTube link").pack(anchor="w", **pad)
        self.url_entry = ttk.Entry(root)
        self.url_entry.pack(fill="x", padx=10)

        ttk.Label(root, text="Save to").pack(anchor="w", **pad)
        dir_row = ttk.Frame(root)
        dir_row.pack(fill="x", padx=10)
        self.dir_var = tk.StringVar(value=os.path.expanduser("~/Downloads"))
        ttk.Entry(dir_row, textvariable=self.dir_var).pack(side="left", fill="x", expand=True)
        ttk.Button(dir_row, text="Browse…", command=self.browse_dir).pack(side="left", padx=(6, 0))

        ttk.Label(root, text="Cookies from browser (use if YouTube blocks the download)").pack(anchor="w", **pad)
        self.cookie_var = tk.StringVar(value="None")
        ttk.Combobox(root, textvariable=self.cookie_var, values=COOKIE_BROWSERS,
                     state="readonly").pack(fill="x", padx=10)

        self.download_btn = ttk.Button(root, text="Download", command=self.start_download)
        self.download_btn.pack(pady=12)

        self.progress = ttk.Progressbar(root, mode="indeterminate")
        self.progress.pack(fill="x", padx=10)

        self.log = tk.Text(root, height=10, state="disabled")
        self.log.pack(fill="both", expand=True, padx=10, pady=10)

        self.queue = queue.Queue()
        self.root.after(100, self.poll_queue)

    def browse_dir(self):
        chosen = filedialog.askdirectory(initialdir=self.dir_var.get())
        if chosen:
            self.dir_var.set(chosen)

    def append_log(self, text):
        self.log.configure(state="normal")
        self.log.insert("end", text)
        self.log.see("end")
        self.log.configure(state="disabled")

    def start_download(self):
        url = self.url_entry.get().strip()
        output_dir = self.dir_var.get().strip()
        cookie_browser = self.cookie_var.get()

        if not is_youtube_url(url):
            messagebox.showerror("Invalid link", "That doesn't look like a youtube.com or youtu.be link.")
            return

        for tool in ("yt-dlp", "ffmpeg"):
            if not shutil.which(tool):
                messagebox.showerror(
                    "Missing dependency",
                    f"'{tool}' was not found. Install it first, e.g.:\n\n"
                    "brew install yt-dlp ffmpeg",
                )
                return

        os.makedirs(output_dir, exist_ok=True)

        self.download_btn.configure(state="disabled")
        self.progress.start(10)
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.configure(state="disabled")

        cmd = build_command(url, output_dir, cookie_browser)
        threading.Thread(target=self.run_download, args=(cmd, output_dir), daemon=True).start()

    def run_download(self, cmd, output_dir):
        try:
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            for line in process.stdout:
                self.queue.put(("log", line))
            process.wait()
            if process.returncode == 0:
                self.queue.put(("done", output_dir))
            else:
                self.queue.put(("error", f"yt-dlp exited with code {process.returncode}."))
        except Exception as exc:
            self.queue.put(("error", str(exc)))

    def poll_queue(self):
        try:
            while True:
                kind, payload = self.queue.get_nowait()
                if kind == "log":
                    self.append_log(payload)
                elif kind == "done":
                    self.progress.stop()
                    self.download_btn.configure(state="normal")
                    messagebox.showinfo("Done", f"Saved to {payload}")
                    subprocess.run(["open", payload])
                elif kind == "error":
                    self.progress.stop()
                    self.download_btn.configure(state="normal")
                    messagebox.showerror("Download failed", payload)
        except queue.Empty:
            pass
        self.root.after(100, self.poll_queue)


def main():
    root = tk.Tk()
    DownloaderApp(root)
    root.mainloop()


if __name__ == "__main__":
    sys.exit(main())
