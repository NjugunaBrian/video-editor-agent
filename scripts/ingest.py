#!/usr/bin/env python3
"""Download a social video's audio with yt-dlp and transcribe it locally.

Usage:
  python scripts/ingest.py URL --note "what I want from this" [--cookies chrome] [--model small]
Output: editor-library/transcripts/<id>.txt and <id>.json
"""
import argparse, json, subprocess, sys, tempfile
from datetime import date
from pathlib import Path

def main():
    p = argparse.ArgumentParser()
    p.add_argument("url")
    p.add_argument("--note", default="", help="one-line note on what the user wants")
    p.add_argument("--cookies", default=None, help="browser name for --cookies-from-browser")
    p.add_argument("--model", default="small", help="whisper model: tiny/base/small/medium")
    p.add_argument("--out", default="editor-library/transcripts")
    a = p.parse_args()

    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        cmd = ["yt-dlp", "-x", "--audio-format", "mp3", "--no-playlist",
               "--write-info-json", "-o", f"{tmp}/%(id)s.%(ext)s", a.url]
        if a.cookies:
            cmd[1:1] = ["--cookies-from-browser", a.cookies]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f"yt-dlp failed:\n{r.stderr.strip()}\n"
                     "Fixes: pip install -U yt-dlp; for private posts add --cookies chrome.")

        audio = next(Path(tmp).glob("*.mp3"), None)
        info_file = next(Path(tmp).glob("*.info.json"), None)
        if not audio:
            sys.exit("No audio file produced. Is ffmpeg installed?")
        info = json.loads(info_file.read_text()) if info_file else {}
        vid = info.get("id", audio.stem)

        try:
            from faster_whisper import WhisperModel
        except ImportError:
            sys.exit("Missing dependency: pip install faster-whisper")
        model = WhisperModel(a.model, compute_type="int8")
        segments, meta = model.transcribe(str(audio))
        segs = [{"start": round(s.start, 1), "end": round(s.end, 1), "text": s.text.strip()}
                for s in segments]

    text = "\n".join(f"[{s['start']:>6}s] {s['text']}" for s in segs)
    duration = segs[-1]["end"] if segs else 0
    words = sum(len(s["text"].split()) for s in segs)
    record = {
        "url": a.url, "note": a.note, "date": str(date.today()),
        "title": info.get("title"), "uploader": info.get("uploader"),
        "platform": info.get("extractor_key"), "language": meta.language,
        "duration_s": duration, "words": words,
        "wpm": round(words / (duration / 60)) if duration else None,
        "segments": segs,
    }
    (out / f"{vid}.txt").write_text(text)
    (out / f"{vid}.json").write_text(json.dumps(record, indent=2))
    print(f"Saved {out / (vid + '.txt')}  | {duration}s, {words} words, ~{record['wpm']} wpm")

if __name__ == "__main__":
    main()
