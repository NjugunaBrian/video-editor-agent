# Video Editor Agent (skill)

A professional video editor and scriptwriter agent. It helps you plan and script videos, and it learns your script style from social media videos you send it.

You send a link and one line about what you want from it. The agent downloads the audio with **yt-dlp**, transcribes it with **Whisper**, studies it, and rewrites your personal **style profile**. Every script it writes afterwards uses that profile.

---

## What it does

| Mode | You say | The agent does |
|------|---------|----------------|
| **A. Edit / script** | "Edit this transcript down to 3 minutes" or "Write a 60s Reel script about X" | Plans story, structure, cuts, pacing, audio, captions, and export settings. Outputs a timeline table and the top 3 retention improvements. Scripts follow your style profile. |
| **B. Learn from links** | `<link> \| <what you want from it>` | Downloads, transcribes, analyzes, and updates your style profile. Shows what changed. |

Supported links: anything yt-dlp supports, including TikTok, Instagram, LinkedIn, YouTube, and X.

---

## How learning from links works

```
You: https://www.tiktok.com/@x/video/123 | I want this hook style and fast pacing
        |
        v
1. scripts/ingest.py runs
   - yt-dlp downloads the audio (mp3)
   - faster-whisper transcribes it locally
   - saves editor-library/transcripts/<id>.txt and <id>.json
        |
        v
2. The agent reads the transcript, using your one-line note as the lens
   - hook, structure, pacing, voice, ending (only what you asked about)
        |
        v
3. The agent rewrites editor-library/style-profile.md
   - merges new patterns, replaces outdated rules
   - tags each pattern with its source link and your note
        |
        v
4. You get a summary: added / changed / removed, plus a sample hook
        |
        v
5. Next time you ask for a script, it reads the style profile first
```

---

## Folder structure

```
video-editor-agent/
|-- SKILL.md                         # role, both modes, rules (the agent's instructions)
|-- scripts/
|   `-- ingest.py                    # download + transcribe
`-- references/
    `-- default-script-style.md      # used until you build your own profile
```

Created in your project folder as you use it:

```
editor-library/
|-- style-profile.md                 # your learned style (rewritten as you add links)
`-- transcripts/
    |-- <id>.txt                     # timestamped transcript
    `-- <id>.json                    # metadata: url, note, platform, duration, words per minute
```

---

## Setup (Windows, PowerShell)

**1. Install the tools (once)**

```powershell
winget install Gyan.FFmpeg
pip install -U yt-dlp faster-whisper "av<16"
```

Close and reopen the terminal afterwards. Check:

```powershell
yt-dlp --version
ffmpeg -version
```

**2. Install the skill**

Antigravity reads global skills from `~/.gemini/config/skills/` and workspace skills from `<project>/.agents/skills/`.

```powershell
Copy-Item .\video-editor-agent.skill .\video-editor-agent.zip
Expand-Archive .\video-editor-agent.zip -DestinationPath .\unzipped
New-Item -ItemType Directory -Force "$HOME\.gemini\config\skills"
Move-Item .\unzipped\video-editor-agent "$HOME\.gemini\config\skills\"
```

Restart your agent session, then check the skill appears in the Customizations menu.

**3. Test the download directly**

```powershell
python "$HOME\.gemini\config\skills\video-editor-agent\scripts\ingest.py" "PASTE_LINK_HERE" --note "test"
```

Success looks like: `Saved editor-library\transcripts\<id>.txt | 34.2s, 90 words, ~158 wpm`

The first run downloads the Whisper model, so it pauses for a while.

---

## Usage examples

**Learn from a video**

```
https://www.tiktok.com/@someone/video/123 | I want this hook style
https://www.linkedin.com/posts/... | learn how this person structures a story
```

You can send several lines at once. The agent asks before processing more than 10.

**Write a script**

```
Write a 45-second Reel script about my morning routine, in my style.
```

**Edit a video**

```
Here's my transcript for a 5-minute YouTube video. Cut it to 3 minutes.
```

---

## Script options

```
python ingest.py URL --note "text" [--cookies firefox] [--model small] [--out editor-library/transcripts]
```

| Option | Meaning |
|--------|---------|
| `--note` | Your one-line note about what you want from the video |
| `--cookies` | Use your own logged-in browser session (for private Instagram or LinkedIn posts). Try `firefox` if `chrome` fails. |
| `--model` | Whisper size: `tiny`, `base`, `small` (default), `medium`. Larger is more accurate but slower. |
| `--out` | Where transcripts are saved |

---

## Troubleshooting

| Error | Meaning | Fix |
|-------|---------|-----|
| `open() got an unexpected keyword argument 'metadata_errors'` | `faster-whisper` and `av` versions don't match (a too-new `av`) | `pip install "av<16"` |
| `getaddrinfo failed` / `Failed to resolve` | DNS or network problem, not a script problem | Check the site opens in your browser, `ipconfig /flushdns`, try `1.1.1.1` / `8.8.8.8` DNS, turn VPN off or on |
| `yt-dlp failed` on a public link | Site changed or yt-dlp is outdated | `pip install -U yt-dlp` |
| TikTok impersonation warning plus download errors | TikTok sometimes needs browser impersonation | `pip install -U "yt-dlp[default,curl-cffi]"` |
| Private post won't download | Login required | Add `--cookies firefox` |
| `No audio file produced` | ffmpeg missing | Install ffmpeg and reopen the terminal |
| Agent can't find the script | It ran from the project folder, not the skill folder | Give it the full path to `ingest.py` |

---

## Rules and limits

- **Learns patterns, not words.** The agent studies structure, pacing, and voice. It does not copy another creator's script word for word or republish their video.
- **Your own sessions only.** Cookies are only for your own logged-in browser.
- **Never invents footage or timecodes.** If it can't render something, it gives you exact steps or ffmpeg commands.
- **Keep yt-dlp updated.** Social sites change often.