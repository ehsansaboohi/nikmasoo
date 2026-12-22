#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sync_tool.py — NIK MASOO line-sync builder.

Reads THE EIGHT STORIES straight out of nikmasoo.py (no import needed),
asks edge-tts for the EXACT word timings of every segment (same voice,
same rate the machine reads with), maps the timings back onto the lines
the screen shows, normalizes them to the real duration of the published
MP3, and writes sync/sync-NN.json — one file per story.

The website fetches these on play. Result: the highlighted line follows
the voice exactly, instead of a blind proportional guess.

Usage (in the site root, next to nikmasoo.py):
    pip install edge-tts
    python sync_tool.py               # all eight stories
    python sync_tool.py 01 05         # only these
    python sync_tool.py --shift 0.3   # push every line 0.3s later (fine-tune)
    python sync_tool.py --scale 1.02  # stretch every timing 2% (fine-tune)
    python sync_tool.py --joiner space
                                      # how segments were joined when the
                                      # MP3 was made: "n" (newline, default)
                                      # or "space"

Check the result on the site with  ?debug=1  in the URL — the tab title
then shows the current line number and time, so you can hear/see any drift.
"""

import argparse
import ast
import asyncio
import json
import os
import re
import subprocess
import sys

try:
    import edge_tts
except ImportError:
    sys.exit("edge-tts is missing:  pip install edge-tts")

VOICE_NAME = os.environ.get("MACHINE_VOICE", "en-US-ChristopherNeural")
VOICE_RATE = os.environ.get("MACHINE_VOICE_RATE", "-8%")


def norm(w):
    return re.sub(r"[^0-9a-z']+", "", w.lower())


def load_stories(py_path):
    """Pull STORIES out of nikmasoo.py without importing it."""
    src = open(py_path, encoding="utf-8").read()
    key = re.search(r"^STORIES\s*=\s*", src, re.M)
    if not key:
        sys.exit("STORIES not found in " + py_path)
    i = src.index("[", key.end() - 1)
    depth = 0
    j = i
    for j in range(i, len(src)):
        if src[j] == "[":
            depth += 1
        elif src[j] == "]":
            depth -= 1
            if depth == 0:
                break
    stories = ast.literal_eval(src[i:j + 1])
    for st in stories:
        st["segments"] = [s for s in st["segments"] if s.strip()]
    return stories


def mp3_duration(path):
    """Real duration of the published MP3 (ffprobe, then mutagen, else None)."""
    if not os.path.exists(path):
        return None
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", path],
            capture_output=True, text=True, check=True)
        return float(out.stdout.strip())
    except Exception:
        pass
    try:
        from mutagen.mp3 import MP3
        return MP3(path).info.length
    except Exception:
        return None


async def word_times(text):
    """edge-tts word boundaries (start, end, word) in seconds, in order."""
    out = []
    com = edge_tts.Communicate(text, VOICE_NAME, rate=VOICE_RATE)
    async for ch in com.stream():
        if ch.get("Type") == "WordBoundary":
            out.append((ch["Offset"] / 1e7,
                        (ch["Offset"] + ch["Duration"]) / 1e7,
                        norm(ch.get("text") or "")))
    return out


def map_starts(segs, words):
    """Start time of each segment; None never returned — gaps interpolated."""
    starts, wi = [], 0
    for seg in segs:
        toks = [norm(t) for t in seg.split() if norm(t)]
        start = None
        j, limit = wi, min(len(words), wi + 80)
        while j < limit:
            if toks and words[j][2] == toks[0]:
                start = words[j][0]
                m, k = 1, j + 1
                while m < len(toks) and k < len(words):
                    if words[k][2] == toks[m]:
                        m += 1
                    k += 1
                wi = k
                break
            j += 1
        starts.append(start)

    known = [i for i, s in enumerate(starts) if s is not None]
    if not known:
        return None
    first = known[0]
    for i in range(first):
        starts[i] = words[0][0]
    for i in range(first, len(starts)):
        if starts[i] is not None:
            continue
        prev_k = max((k for k in known if k < i), default=first)
        next_k = min((k for k in known if k > i), default=None)
        if next_k is None:
            starts[i] = min(words[-1][1], starts[prev_k] + 0.5)
        else:
            frac = (i - prev_k) / (next_k - prev_k)
            starts[i] = starts[prev_k] + frac * (starts[next_k] - starts[prev_k])
    return starts


def build(st, audio_dir, out_dir, joiner, shift, scale):
    segs = st["segments"]
    text = joiner.join(segs)                      # what the machine reads
    print("story", st["id"], st["name"], "-", len(segs), "lines")
    try:
        words = asyncio.run(word_times(text))
    except Exception as e:
        print("  edge-tts failed:", e, "— skipped")
        return False
    if not words:
        print("  no word boundaries (network?) — skipped")
        return False

    starts = map_starts(segs, words)
    if starts is None:
        print("  alignment failed — skipped")
        return False

    # normalize to the published MP3's real duration
    last_end = words[-1][1]
    mp3 = os.path.join(audio_dir, "story-%s.mp3" % st["id"])
    dur = mp3_duration(mp3)
    if dur and last_end > 0:
        f = (dur - 0.25) / last_end
        if 0.8 < f < 1.25:
            starts = [s * f for s in starts]
            print("  mp3 %.1fs / tts %.1fs -> scale %.3f" % (dur, last_end, f))
        else:
            print("  WARNING: mp3 %.1fs vs tts %.1fs — not scaling, "
                  "check --joiner" % (dur, last_end))

    starts = [max(0.0, s * scale + shift) for s in starts]

    os.makedirs(out_dir, exist_ok=True)
    out = {
        "id": st["id"],
        "name": st["name"],
        "starts": [round(s, 3) for s in starts],
        "duration": round(dur, 3) if dur else round(last_end, 3),
    }
    path = os.path.join(out_dir, "sync-%s.json" % st["id"])
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("  wrote", path)
    return True


def main():
    ap = argparse.ArgumentParser(description="NIK MASOO line-sync builder")
    ap.add_argument("ids", nargs="*", help="story ids to build, e.g. 01 05")
    ap.add_argument("--py", default="nikmasoo.py")
    ap.add_argument("--audio-dir", default="audio")
    ap.add_argument("--out-dir", default="sync")
    ap.add_argument("--joiner", default="n", choices=["n", "space"])
    ap.add_argument("--shift", type=float, default=0.0)
    ap.add_argument("--scale", type=float, default=1.0)
    args = ap.parse_args()

    stories = load_stories(args.py)
    joiner = "\n" if args.joiner == "n" else " "
    done = 0
    for st in stories:
        if args.ids and st["id"] not in args.ids:
            continue
        if build(st, args.audio_dir, args.out_dir, joiner,
                 args.shift, args.scale):
            done += 1
    print("done: %d/%d sync files" % (done, len(stories)))


if __name__ == "__main__":
    main()
