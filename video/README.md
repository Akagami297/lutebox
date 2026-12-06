# Demo video pipeline

The demo video is built from the **live Onyx testnet**. Nothing in it is mocked: the pages are headless screenshots of
gnoweb, gnoscan and the hosted player, the terminal scenes replay real `gnokey` output, and the music is synthesized
from each song's on-chain JSON.

| Step | Script | Output |
| --- | --- | --- |
| 1. On-chain actions | `gnokey maketx call …` (Compose, Write ×4, Remix, Tip). Raw output saved as `tx/NN-Func.txt`, hex hashes in `hashes.txt` | new songs #6, #7 and a 4-level tip |
| 2. Capture | `npm i && node scripts/capture.js` (puppeteer-core + system Chrome, 1440×810 @ 4/3 = 1920 px wide) | `shots/*.png` (full pages + element marks), `player/p<ID>-<step>.png` (one frame per playhead step, drawn by the player's own `draw()`) |
| 3. Songs | JSON-RPC `vm/qrender` `…/lutebox:song/N/json` → `songs/songN.json` | |
| 4. Narration | `scripts/tts.sh` (edge-tts, `en-US-AndrewNeural`) from `scripts/narration.json` | `narration/*.mp3` + sentence timings (`.srt`) |
| 5. Build | `python scripts/build.py` (numpy, scipy, Pillow) | `lutebox-demo.mp4`, `lutebox-demo.srt` |

`scripts/synth.py` re-implements the web player's synth offline: square lead (0.12), sawtooth harmony (0.06),
triangle bass (0.3), a 150→40 Hz kick, a band-passed snare and high-passed hats, so the soundtrack matches what
the ▶ Play button plays. The playhead in the player shots is synced to the same timeline.

`build.py --still 12.5 40` renders single frames for checking a layout. Captions are burned in and also written as
`lutebox-demo.srt`. The audio is loudness-normalized to −16 LUFS.
