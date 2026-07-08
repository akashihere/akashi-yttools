# AKASHI STUDIO // YT TOOLS

Best-quality YouTube downloaders. Audio (320kbps MP3) and Video (best MP4).

## Tools

| Script | Output |
|---|---|
| `audio_downloader.py` | Best audio, converted to 320kbps MP3 with metadata + embedded thumbnail |
| `video_downloader.py` | Best video + best audio, merged to MP4 |

## Requirements

- Windows, Python 3.10+ (with the `py` launcher)
- `ffmpeg.exe` and `deno.exe` in the same folder as the scripts
  (auto-downloaded from this repo's Releases on first run, SHA256-verified)

## Usage

Double-click a script (or run `py audio_downloader.py`), paste a YouTube / YT Music link, press Enter.
Files land in `./downloads/`.

> **Important:** for long videos, conversion/merging continues after the
> download bar reaches 100%. Wait until you see `• Completed!` before
> closing the window.

`cookies.txt` (Netscape format) in the same folder is used automatically if present — needed for age-restricted or membership content.

## Notes

- Playlists are intentionally blocked; single links only.
- yt-dlp self-updates on every launch.

---
© Akashi Studio · Instagram: [@akash1here](https://instagram.com/akash1here)
