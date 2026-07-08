# One-time GitHub setup (no git commands needed)

## Step 1 — Create the repository
1. Go to https://github.com and log in (create account if needed)
2. Click the + (top right) -> New repository
3. Repository name: akashi-yttools   (or anything — but then update GITHUB_REPO in both scripts)
4. Public, no template, no README (we have one) -> Create repository

## Step 2 — Upload the code files
1. On the empty repo page click "uploading an existing file"
2. Drag in: audio_downloader.py, video_downloader.py, README.md, .gitignore
   (NOT the .exe files — they go in Releases)
3. Commit changes (green button)

## Step 3 — Create the EXE release
1. In your repo -> Releases (right sidebar) -> "Create a new release"
2. Tag: EXE   (exactly this, capital letters — the scripts look for it)
3. Release title: EXE Tools
4. Drag into the assets box, all four files:
   - ffmpeg.exe          (from D:\yt video downloader)
   - deno.exe            (from D:\yt video downloader)
   - ffmpeg.exe.sha256   (included in this package)
   - deno.exe.sha256     (included in this package)
5. Publish release

## Step 4 — Point the scripts at your repo
Open both .py files, find near the top:

    GITHUB_USER = "akashihere"
    GITHUB_REPO = "akashi-yttools"

Already pre-filled with your username (akashihere) — nothing to change if your repo is named akashi-yttools.

## Done
Delete ffmpeg.exe from the folder once, run a script — it should print
"Downloading ffmpeg.exe..." then "verified after download". That confirms
your repo is now the source.

## Updating later (GitHub Desktop)
File -> Clone repository -> pick akashi-yttools. Edit files locally,
then in GitHub Desktop: write a summary -> Commit -> Push origin.
