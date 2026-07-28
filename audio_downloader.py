#!/usr/bin/env python3
# © Akashi Studio | Instagram: @akash1here | https://instagram.com/akash1here
# Python YouTube Audio Downloader (yt-dlp + ffmpeg + deno)
#
# Requirements (handled automatically where possible):
#   - yt-dlp[default]  (auto-updated via pip each run)
#   - ffmpeg.exe       (auto-downloaded to cwd if missing)
#   - deno.exe         (auto-downloaded to cwd if missing)
#
# NOTE:
#   - Files are saved in ./downloads/
#   - cookies.txt (if present in cwd) will be used for YouTube

import os
import re
import sys
import subprocess
from pathlib import Path
from urllib.request import urlretrieve, urlopen
import hashlib
import ssl
import certifi

ssl_context = ssl.create_default_context(cafile=certifi.where())

print("• Checking & Updating Modules\n<PLEASE WAIT>")
try:
    subprocess.run(
        ["py","-m","pip", "install", "-U", "yt-dlp[default]"],
        stdout=subprocess.PIPE
    )
except Exception as exc:
    print("• Error: yt-dlp is not installed or failed to update.")
    print("• Tip: Install with: python -m pip install -U yt-dlp[default]")
    print(f"• Error Details: {exc}")
    sys.exit(1)

import yt_dlp
print("• Imports Updated")

BASE_DIR = Path(__file__).resolve().parent
# Make bundled tools (deno.exe, ffmpeg.exe) discoverable by yt-dlp
os.environ["PATH"] = str(BASE_DIR) + os.pathsep + os.environ.get("PATH", "")
DOWNLOADS_DIR = BASE_DIR / "downloads"
DOWNLOADS_DIR.mkdir(exist_ok=True)

FFMPEG_EXE = BASE_DIR / "ffmpeg.exe"
DENO_EXE = BASE_DIR / "deno.exe"

def sha256_of_file(path, chunk_size=1024 * 1024):
    """Return SHA256 hex digest of a file."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(chunk_size), b""):
            h.update(chunk)
    return h.hexdigest()

def fetch_remote_sha256(sha_url):
    """Fetch expected SHA256 from a .sha256 file on GitHub."""
    with urlopen(sha_url, context=ssl_context) as resp:
        return resp.read().decode("utf-8").strip().split()[0]

def ensure_tool_with_sha(exe_path: Path, exe_url: str, sha_url: str, name: str):
    """Ensure EXE exists and matches GitHub SHA256; re-download if needed."""
    try:
        expected_sha = fetch_remote_sha256(sha_url)
    except Exception as e:
        print(f"• WARNING: Could not fetch SHA256 for {name}: {e}")
        expected_sha = None

    if exe_path.exists() and expected_sha:
        try:
            local_sha = sha256_of_file(exe_path)
            if local_sha.lower() == expected_sha.lower():
                print(f"• {name} verified (SHA256 OK)")
                return
            else:
                print(f"• {name} SHA mismatch, re-downloading...")
        except Exception as e:
            print(f"• WARNING: Could not hash {name}: {e}")

    print(f"• Downloading {name}...")
    try:
        urlretrieve(exe_url, exe_path)
        print(f"• {name} downloaded")

        if expected_sha:
            new_sha = sha256_of_file(exe_path)
            if new_sha.lower() != expected_sha.lower():
                print(f"• ERROR: {name} failed SHA256 verification!")
            else:
                print(f"• {name} verified after download")
    except Exception as e:
        print(f"• ERROR: Failed to download {name}: {e}")

# ============================================================
#  AKASHI STUDIO — GITHUB RELEASE CONFIG
#  After creating your repo + release (see SETUP_GITHUB.md),
#  change these two lines only:
# ============================================================
GITHUB_USER = "akashihere"
GITHUB_REPO = "akashi-yttools"
RELEASE_TAG = "EXE"

_BASE = f"https://github.com/{GITHUB_USER}/{GITHUB_REPO}/releases/download/{RELEASE_TAG}"
FFMPEG_URL     = f"{_BASE}/ffmpeg.exe"
DENO_URL       = f"{_BASE}/deno.exe"
FFMPEG_SHA_URL = f"{_BASE}/ffmpeg.exe.sha256"
DENO_SHA_URL   = f"{_BASE}/deno.exe.sha256"

# ============================================================
#  COOKIES CONFIG
#  YouTube frequently requires proof you're a logged-in human
#  ("Sign in to confirm you're not a bot"). Set COOKIES_FROM_BROWSER
#  to the browser you're logged into YouTube with, e.g. "chrome",
#  "firefox", "edge", "brave", "opera", "vivaldi". Set to None to
#  disable and rely on cookies.txt (if present) instead.
#  NOTE: close that browser fully before running this script, or
#  it may fail to read the cookie database while it's open.
# ============================================================
COOKIES_FROM_BROWSER = "chrome"


def sanitize_filename(name: str, max_length: int = 200) -> str:
    """Remove illegal filename chars and trim length."""
    name = re.sub(r'[\x00-\x1f]', '', name)      # control chars
    name = re.sub(r'[\/:*?"<>|]', '', name)      # illegal chars
    name = name.strip()
    if len(name) > max_length:
        half = max_length // 2 - 3
        name = name[:half] + "..." + name[-half:]
    return name


def _progress_hook(d):
    if d.get("status") == "finished":
        print("\n• Download complete. Converting to MP3 — this can take several")
        print("  minutes for long videos. DO NOT close this window or press Ctrl+C")
        print("  until you see '• Completed!'\n")


def _pp_hook(d):
    if d.get("status") == "started" and d.get("postprocessor") == "ExtractAudio":
        print("• [ffmpeg] Converting audio to 320kbps MP3, please wait...")
    elif d.get("status") == "finished" and d.get("postprocessor") == "EmbedThumbnail":
        print("• [ffmpeg] Conversion & tagging finished.")


def build_common_opts(outtmpl: str) -> dict:
    """Build yt-dlp options used for both info and download."""
    opts = {
        "progress_hooks": [_progress_hook],
        "postprocessor_hooks": [_pp_hook],
        "format": "bestaudio/best",
        "outtmpl": outtmpl,
        "writethumbnail": True,
        "postprocessors": [
            {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "320"},
            {"key": "FFmpegMetadata"},
            {"key": "EmbedThumbnail"},
        ],
        "keepvideo": False,
        "quiet": False,
        "no_warnings": True,
    }

    # ffmpeg from cwd
    if FFMPEG_EXE.exists():
        opts["ffmpeg_location"] = str(FFMPEG_EXE)


    # Prefer live browser cookies (auto-refreshes, no manual export needed)
    if COOKIES_FROM_BROWSER:
        opts["cookiesfrombrowser"] = (COOKIES_FROM_BROWSER,)
    else:
        # Fallback: cookies.txt from cwd (if present)
        cookie_path = BASE_DIR / "cookies.txt"
        if cookie_path.exists():
            opts["cookiefile"] = str(cookie_path)

    return opts


def download_audio_from_url(url: str) -> None:
    if "list=" in url:
        url = url.split("?list=")[0]
    """Extract info, compute filename, then download as 320kbps MP3."""
    # First: get metadata without downloading
    info_opts = build_common_opts(outtmpl=str(DOWNLOADS_DIR / "%(title)s.%(ext)s"))
    with yt_dlp.YoutubeDL(info_opts) as ydl:
        try:
            info_dict = ydl.extract_info(url, download=False)
        except Exception as e:
            print(f"\n• Error fetching details: {e}\n")
            return

    if not info_dict:
        print("• No information could be retrieved for this URL.")
        return

    title = info_dict.get("title", "unknown title")
    uploader = info_dict.get("uploader", "") or info_dict.get("channel", "")

    # Clean up title and author
    title = sanitize_filename(title)
    author = sanitize_filename(uploader)

    # Handle YouTube Music / Topic channels logic
    if "Various Artists - Topic" in author or "Release - Topic" in author:
        author = ""
    elif " - Topic" in author:
        author = author.replace(" - Topic", "")

    # Filename logic (close to your original)
    if author in title:
        final_name = title
    else:
        final_name = f"{title} - {author}" if author else title
    final_name = final_name.strip(" -")
    outtmpl = str(DOWNLOADS_DIR / final_name) + ".%(ext)s"

    print(
        f"\n• Downloading:\n"
        f"  Title   : {title}\n"
        f"  Uploader: {uploader}\n"
        f"  File    : {DOWNLOADS_DIR / (final_name + '.mp3')}\n"
    )

    download_opts = build_common_opts(outtmpl=outtmpl)
    with yt_dlp.YoutubeDL(download_opts) as ydl:
        try:
            ydl.download([url])
            print("• Completed!\n")
        except Exception as e:
            print(f"\n• Error during download: {e}\n")

def validate_url(url: str):
    # Must be YouTube link
    if not ("youtube.com" in url or "youtu.be" in url):
        print("• Error: Enter a valid YouTube URL (must contain 'youtube.com' or 'youtu.be').")
        return None

    # Block playlists
    if "playlist" in url or "list=" in url:
        print("• Error: Playlist links are not supported.")
        return None

    # Remove playlist parameter safely
    if "?list=" in url:
        url = url.split("?list=")[0]

    return url

def main() -> None:
    # Ensure tools in cwd
    ensure_tool_with_sha(
        FFMPEG_EXE,
        FFMPEG_URL,
        FFMPEG_SHA_URL,
        "ffmpeg.exe"
    )
    ensure_tool_with_sha(
        DENO_EXE,
        DENO_URL,
        DENO_SHA_URL,
        "deno.exe"
    )

    print(
        "•-•-• YouTube Audio Downloader @ Best Quality | © Akashi Studio | IG @akash1here •-•-•\n"
        "• Enter a YouTube link to download best quality (320kbps) AUDIO as MP3.\n"
        "• Type 'q' or 'quit' to exit.\n"
    )

    while True:
        try:
            yt_link = input("••• YouTube/YTMusic link > ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n• Exiting.")
            break

        if not yt_link:
            continue

        if yt_link.lower() in {"q", "quit", "exit"}:
            print("• Goodbye.")
            break

        if not (yt_link.startswith("http://") or yt_link.startswith("https://")):
            print("• Please enter a valid URL (starting with http:// or https://).")
            continue
        
        clean_url = validate_url(yt_link)
        if clean_url:
            download_audio_from_url(clean_url)


if __name__ == "__main__":
    main()
