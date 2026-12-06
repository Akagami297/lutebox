#!/usr/bin/env bash
# Generate narration clips with edge-tts (pip install edge-tts). Run from video/.
set -euo pipefail
VOICE=${VOICE:-en-US-AndrewNeural}
python3 - "$VOICE" <<'PY'
import json, subprocess, sys
for s in json.load(open("scripts/narration.json")):
    subprocess.run(["./venv/bin/edge-tts", "--voice", sys.argv[1], "--rate", "+4%", "--text", s["text"],
                    "--write-media", f"narration/{s['id']}.mp3", "--write-subtitles", f"narration/{s['id']}.srt"], check=True)
    print("tts", s["id"])
PY
