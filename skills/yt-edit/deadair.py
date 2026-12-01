#!/usr/bin/env python3
"""deadair.py - an edit decision list from a timestamped transcript.

    python3 deadair.py transcript.srt            # or .vtt, or whisper .json
    python3 deadair.py transcript.srt --floor 0.35 --json

Finds three things and prints the cuts as a list you can act on, newest problem first:
  DEAD    gaps between spoken cues longer than the floor
  FILLER  cues that are only filler ("um", "so yeah", "basically")
  REPEAT  a sentence restarted - the second take of the same opening

WHAT IT DOES NOT DO. It does not cut the file. It prints an EDL, the total it would remove, and the
runtime you would land on, and you apply it in whatever editor you use. Nothing here touches media.
"""
import json, os, re, sys

FILLER_ONLY = re.compile(r"^[\s,.-]*((um+|uh+|er+|ah+|so|okay|ok|right|yeah|like|anyway|basically|"
                         r"actually|you know|i mean|let me see|hold on)[\s,.-]*)+$", re.I)

def parse_ts(s):
    s = s.strip().replace(",", ".")
    p = s.split(":")
    return int(p[0]) * 3600 + int(p[1]) * 60 + float(p[2]) if len(p) == 3 else int(p[0]) * 60 + float(p[1])



def load(path):
    """Load transcript cues from SRT, VTT, or Whisper JSON."""
    with open(path, encoding="utf-8", errors="replace") as file:
        raw = file.read()

    if path.endswith(".json"):
        data = json.loads(raw)
        if isinstance(data, dict):
            segments = data.get("segments", [])
        elif isinstance(data, list):
            segments = data
        else:
            segments = []

        return [
            (
                float(segment["start"]),
                float(segment["end"]),
                (segment.get("text") or "").strip()
            )
            for segment in segments
        ]

    cues = []
    current_start = 0.0
    current_end = 0.0
    current_text = []
    has_current = False

    for line in raw.splitlines():
        match = re.match(
            r"\s*(\d[\d:.,]+)\s*-->\s*(\d[\d:.,]+)",
            line
        )

        if match:
            if has_current and current_text:
                cues.append((
                    current_start,
                    current_end,
                    " ".join(current_text)
                ))

            current_start = parse_ts(match.group(1))
            current_end = parse_ts(match.group(2))
            current_text = []
            has_current = True

        elif has_current and line.strip() and not line.strip().isdigit():
            current_text.append(line.strip())

    if has_current and current_text:
        cues.append((
            current_start,
            current_end,
            " ".join(current_text)
        ))

    return cues

    return cues
