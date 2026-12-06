#!/usr/bin/env bash
# Seeds the tavern with a few demo songs, a remix chain, applause and a tip.
# Usage: seed.sh <composer-key> <second-key> <third-key>
# Run it on a freshly deployed realm: it assumes the new songs get IDs 1-5.
set -euo pipefail
cd "$(dirname "$0")"
A=${1:-deployer}; B=${2:-$A}; C=${3:-$A}
c() { ./call.sh "$@" | grep -E "OK!|ERROR|GAS USED|^\(" || true; }

# 1. Mead Hall Jig: D dorian, a lively jig
c "$A" Compose "Mead Hall Jig" D dorian 132
c "$A" Write 1 0 "4-5-7-..9-7-5-4-2-4-5-4-2-0----."
c "$A" Write 1 1 "2...2...4...4...0...0...2...4..."
c "$A" Write 1 2 "0---....4---....3---....4---..0-"
c "$A" Write 1 3 "k.h.s.h.k.h.s.h.k.h.s.h.k.hks.ho"
c "$A" Press 1

# 2. The Dragon's Tab: A harmonic minor, slow and ominous
c "$A" Compose "The Dragon's Tab" A harmonic 104
c "$A" Write 2 0 "7---6-5-4---3-2-1-0-----....6-7-"
c "$A" Write 2 1 "........4---....5---....6---...."
c "$A" Write 2 2 "0-------0-------5-------4---6---"
c "$A" Write 2 3 "k...s...k.k.s...k...s...k.k.s.so"

# 3. Goblin Party: C pentatonic, an open jam anyone can join
c "$A" Compose "Goblin Party" C pentatonic 150
c "$A" Write 3 0 "0.2.4.5.4.2.0...7.5.4.2.4......."
c "$A" Write 3 2 "0...0...3...3...4...4...3...3..."
c "$A" Write 3 3 "k.hhk.hhk.hhk.hhk.hhk.hhk.hhkkso"
c "$A" SetJam 3 true

# 4. A remix chain: B remixes the jig, C remixes the remix
c "$B" Remix 1 "Mead Hall Jig - Night Shift"
c "$B" Write 4 3 "k...s..hk...s..hk...s..hk.k.s.so"
c "$B" Retune 4 E minor 120
c "$C" Remix 4 "Night Shift Dub"
c "$C" Write 5 1 "................................"
c "$C" Write 5 2 "0-------......0-4-------......4-"

# 5. Some love: applause, a jam edit, and a tip that cascades up the tree
c "$B" Applaud 1
c "$C" Applaud 1
c "$C" Applaud 4
c "$B" Edit 3 1 0 4
SEND=1000000ugnot c "$C" Tip 4
