# 🎻 Lutebox

**Compose chiptunes on-chain. Remix anyone. Tips flow back to the original composers.**

Lutebox is a music studio that lives in a Gno.land realm. You write a four-track chiptune (lead, harmony, bass,
drums) note by note from gnoweb. You can open it up as a jam so others can play along, then press it to freeze it
forever. Anyone can remix any song, and the family tree of remixes is kept on-chain. When a listener tips a song,
the money flows up that tree: **the composer keeps 75% and 25% goes to the song it remixed**, generation after
generation. Original composers earn from every remix of their work, with no label and no middleman.

- **Source:** https://github.com/Akagami297/lutebox
- **Live on the Onyx testnet (chain-id `onyx-1`):** https://onyx.testnets.gno.land/r/g1jkf2y770ekgzpy6g54n6er33u2j4d7q5xa8wa8/lutebox
  - Song #4 (tipped remix): https://onyx.testnets.gno.land/r/g1jkf2y770ekgzpy6g54n6er33u2j4d7q5xa8wa8/lutebox:song/4
  - Remix family tree: https://onyx.testnets.gno.land/r/g1jkf2y770ekgzpy6g54n6er33u2j4d7q5xa8wa8/lutebox:song/5/tree
- **Music engine package:** https://onyx.testnets.gno.land/p/g1jkf2y770ekgzpy6g54n6er33u2j4d7q5xa8wa8/chiptune
- **Web player:** https://akagami297.github.io/lutebox/ (source in [`player/index.html`](player/index.html)). Song pages on gnoweb have a **▶ Play** button that opens this player with the song already loaded.
- **Demo video:** [watch on YouTube](https://youtu.be/3phRVaD5MPw) (1080p, ~2 min, recorded from the live testnet; [MP4 download](https://github.com/Akagami297/lutebox/releases/download/demo-v1/lutebox-demo.mp4)). It is rebuilt from scratch by [`video/`](video/), following [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md).
- **DoraHacks BUIDL:** [dorahacks.io/build/53490](https://dorahacks.io/build/53490)

### On-chain demo (seeded 2026-12-06)

Seven songs are already on the realm, including a four-generation remix family and two 1 GNOT tips:

| Song | What |
| --- | --- |
| [#1 Mead Hall Jig](https://onyx.testnets.gno.land/r/g1jkf2y770ekgzpy6g54n6er33u2j4d7q5xa8wa8/lutebox:song/1) | Original, pressed. Received **0.25 GNOT** in royalties. |
| [#2 The Dragon's Tab](https://onyx.testnets.gno.land/r/g1jkf2y770ekgzpy6g54n6er33u2j4d7q5xa8wa8/lutebox:song/2) | Slow harmonic-minor tune. |
| [#3 Goblin Party](https://onyx.testnets.gno.land/r/g1jkf2y770ekgzpy6g54n6er33u2j4d7q5xa8wa8/lutebox:song/3) | Open jam — anyone can add notes. |
| [#4 Mead Hall Jig - Night Shift](https://onyx.testnets.gno.land/r/g1jkf2y770ekgzpy6g54n6er33u2j4d7q5xa8wa8/lutebox:song/4) | Remix of #1, retuned to E minor. Received **0.75 GNOT** of the tip. |
| [#5 Night Shift Dub](https://onyx.testnets.gno.land/r/g1jkf2y770ekgzpy6g54n6er33u2j4d7q5xa8wa8/lutebox:song/5) | Remix of #4. Received **0.1875 GNOT** from the tip on #7. |
| [#6 Last Call](https://onyx.testnets.gno.land/r/g1jkf2y770ekgzpy6g54n6er33u2j4d7q5xa8wa8/lutebox:song/6) | Composed live for the demo video (Compose + 4 × Write). |
| [#7 Night Shift Dub - Last Round](https://onyx.testnets.gno.land/r/g1jkf2y770ekgzpy6g54n6er33u2j4d7q5xa8wa8/lutebox:song/7) | Remix of #5 (generation 4). A fan tipped 1 GNOT: **0.75 / 0.1875 / 0.046875 / 0.015625** to #7 / #5 / #4 / #1. |

**Tip transaction** (listener sent 1 GNOT to song #4; the realm paid 0.75 GNOT to the remixer and 0.25 GNOT to the original composer in the same tx):

- Height `1665984`
- Hash `EB1F44583EFB9111AAEA884B465AB35824EB910336917EE549F5E0D74303ECCB`
- Explorer: https://gnoscan.io/transactions/details?txhash=EB1F44583EFB9111AAEA884B465AB35824EB910336917EE549F5E0D74303ECCB&chainId=onyx-1

Other deployment transactions (Onyx):

| What | Height | Tx hash |
| --- | ---: | --- |
| Deploy `chiptune` package | 1665932 | [`7EED2463…8DDFBC`](https://gnoscan.io/transactions/details?txhash=7EED24637529D65D5BA7EA5B29D39F11F95058511C71F2423C694FB36B8DDFBC&chainId=onyx-1) |
| Deploy `lutebox` realm | 1665933 | [`9CB64794…60EACE`](https://gnoscan.io/transactions/details?txhash=9CB64794E8AB19FAC60E25AE2D3CF9E86F92780437FB334D571D296DB060EACE&chainId=onyx-1) |
| Remix #1 → #4 | 1665974 | [`DA0F741B…800BD7`](https://gnoscan.io/transactions/details?txhash=DA0F741B6AADA43590BB1841BCC04DE2BBFE1C60770578AE434F8007A1800BD7&chainId=onyx-1) |
| Remix #4 → #5 | 1665977 | [`07714549…D471BB`](https://gnoscan.io/transactions/details?txhash=0771454999AFE782CF5A612A5A3C1D9DA2159FBB879D4FC613EC838E21D471BB&chainId=onyx-1) |
| Tip 1 GNOT on #4 | 1665984 | [`EB1F4458…03ECCB`](https://gnoscan.io/transactions/details?txhash=EB1F44583EFB9111AAEA884B465AB35824EB910336917EE549F5E0D74303ECCB&chainId=onyx-1) |
| Set the ▶ Play button (`SetPlayerURL`) | 1666179 | [`85A1648D…8A4E8F`](https://gnoscan.io/transactions/details?txhash=85A1648D693D9E011BF475529EA4B2D0C0493797059DEA91AD0E94687B8A4E8F&chainId=onyx-1) |
| Compose #6 (demo video) | 1666239 | [`316C6574…3FE5C4`](https://gnoscan.io/transactions/details?txhash=316C657471A6CC1488D183CEC515BFA1F65505EAE262DBA9153495166C3FE5C4&chainId=onyx-1) |
| Remix #5 → #7 | 1666244 | [`C3A25246…31F6D0`](https://gnoscan.io/transactions/details?txhash=C3A2524694F23E9176D55FAA067009FC8093691CCEF3B486B835AB1E4B31F6D0&chainId=onyx-1) |
| Tip 1 GNOT on #7 (4-level split) | 1666246 | [`EAC1ACBC…6FAB15`](https://gnoscan.io/transactions/details?txhash=EAC1ACBC136576875DEF3C690019ECACA85EC0CD2331A9D759CBF8153F6FAB15&chainId=onyx-1) |

![piano roll rendered by the realm](docs/piano-roll.png)

## Why it's different

Most Gno.land demos are boards, quests, tokens and vaults. Lutebox is the first music app on the chain, and it uses
Gno's own features to get there:

| Gno feature | How Lutebox uses it |
| --- | --- |
| `Render()` + gnoweb | The whole app UI: an SVG piano roll (data-URI image), charts, family trees, `<gno-form>` editors and `<gno-button>` actions. No backend. |
| `/p/` packages | `chiptune` is a stateless, fully tested music engine (notation, scales, MIDI, ABC sheet music, SVG, JSON) that any realm can import. |
| `cur realm` crossing | Every write checks `cur.IsCurrent()` and reads the caller from `cur.Previous()`. Role checks guard composer-only actions. |
| Native coins + banker | Tips are split along the remix lineage and paid out in the same transaction, with the documented `IsUserCall()` + `OriginSend()` payment guard. |
| Readable on-chain source | Every rule, including the royalty formula, can be read on-chain next to the app. |
| Public RPC | The web player reads songs with a plain `abci_query`, with no indexer and no API server. |

## How to use it

### In gnoweb (no install)

1. Open the realm and press **🎼 Compose a new song**. gnoweb pre-fills `Compose(title, key, scale, tempo)`.
   Sign with Adena or copy the `gnokey` command.
2. On the song page, use the **Edit** form to set one step, or **Write** to paste a whole 32-symbol track.
3. Press **👏 Applaud**, **🔀 Remix** or **💰 Tip 1 GNOT** on any song.
4. Open the **🎼 Sheet music** page to get the song as ABC notation, or open the web player to hear it.

### The notation

Each track has 32 steps (two bars of 16th notes), one symbol per step:

| Symbol | Meaning |
| --- | --- |
| `.` | rest |
| `-` | hold the previous note |
| `0`-`9`, `a`-`e` | scale degree 0-14 (`0` is the root) |
| `k` `s` `h` `o` | drums: kick, snare, closed hat, open hat |

```
Lead     0-2-4-..7-6-4-2-0-......4-2-0...
Bass     0---....4---....5---....4---....
Drums    k.h.s.h.k.h.s.h.k.h.s.h.k.hks.ho
```

Notes are **scale degrees**, so nothing can be out of key, and `Retune` moves the whole song to a new key or mode
(major, minor, dorian, phrygian, harmonic minor, pentatonic, minor pentatonic, blues).

### From the command line

```sh
REALM=gno.land/r/g1jkf2y770ekgzpy6g54n6er33u2j4d7q5xa8wa8/lutebox
RPC="-remote https://rpc.onyx.testnets.gno.land:443 -chainid onyx-1 -gas-fee 50000ugnot -gas-wanted 20000000 -broadcast"

gnokey maketx call -pkgpath $REALM -func Compose -args "Mead Hall Jig" -args D -args dorian -args 132 $RPC mykey
gnokey maketx call -pkgpath $REALM -func Write -args 1 -args 0 -args "0-2-4-..7-6-4-2-0-......4-2-0..." $RPC mykey
gnokey maketx call -pkgpath $REALM -func Remix -args 1 -args "My Version" $RPC mykey
gnokey maketx call -pkgpath $REALM -func Tip -args 1 -send 1000000ugnot $RPC mykey
```

### Realm API

| Function | Who | What |
| --- | --- | --- |
| `Compose(title, key, scale, tempo) uint64` | anyone | new empty song |
| `Write(id, track, pattern)` | composer, or anyone in a jam | replace a track |
| `Edit(id, track, step, note)` | composer, or anyone in a jam | change one step |
| `Retune(id, key, scale, tempo)` / `Rename(id, title)` | composer | |
| `SetJam(id, open)` | composer | open or close collaborative editing |
| `Press(id)` | composer | freeze the song forever |
| `Remix(id, title) uint64` | anyone | fork with lineage |
| `Applaud(id)` | anyone but the composer, once | |
| `Tip(id)` + `-send Nugnot` | wallets (direct call) | pays the lineage, min 1000 ugnot |
| `SongJSON(id)`, `SongABC(id)`, `Lineage(id)`, `Royalties(id, amount)`, `SongCount()` | read | |

Pages: `:` home · `:songs/N` · `:song/ID` · `:song/ID/abc` · `:song/ID/json` · `:song/ID/tree` · `:composer/ADDR` · `:guide`

## Royalty cascade

```
Royalties(id, amount):
  level 0 (the tipped song)  keeps 75%, forwards 25% to its parent
  level 1                    keeps 75% of that, forwards 25%
  ...                        up to 8 generations; the oldest ancestor keeps the rest
```

A 1 GNOT tip on a remix of a remix pays **0.75 / 0.1875 / 0.0625 GNOT** (one level deeper: 0.75 / 0.1875 / 0.046875 / 0.015625, as in the tip on song #7). Integer math always adds up to exactly the
tip, the realm keeps nothing, and every share is visible on the song page before you tip.

## Architecture

```
gno/
├── p/chiptune/          gno.land/p/<ns>/chiptune: stateless music engine
│   ├── chiptune.gno     notation, validation, scales, keys, MIDI, contour
│   ├── abc.gno          ABC sheet-music export (bar lines, ties, accidentals)
│   ├── svg.gno          piano-roll SVG + Markdown data-URI image
│   ├── json.gno         JSON export for players
│   └── chiptune_test.gno
└── r/lutebox/           gno.land/r/<ns>/lutebox: the app
    ├── lutebox.gno      state, permissions, compose/edit/remix/press/applaud/tip
    ├── royalty.gno      lineage royalty split (pure, tested)
    ├── render.gno       every gnoweb page
    └── lutebox_test.gno lifecycle, permissions, royalties, payment guard, rendering
player/index.html        WebAudio player, reads songs over JSON-RPC
scripts/                 deploy.sh, call.sh, seed.sh (local gnodev or Onyx)
```

Security notes:
- Payment entry point `Tip` follows the Gno security guide: `cur.Previous().IsUserCall()` together with
  `unsafe.OriginSend()` (ugnot only, minimum 1000). A test proves an intermediate code realm is rejected.
- Caller identity always comes from `cur.Previous()` read inside the crossing function, after `cur.IsCurrent()`.
- Titles use a strict character set, so no user text can inject Markdown, SVG or JSON. Player URLs must be `https://`
  without quote or bracket characters.
- Pressed songs are immutable. A remix copies the music by value, so editing a remix never touches its parent.

## Development

Requirements: Go 1.25+ and the gno toolchain at the version Onyx runs (`v1.8.1`).

```sh
git clone --branch v1.8.1 https://github.com/gnolang/gno gnosrc
export GNOROOT=$PWD/gnosrc
(cd gnosrc && go install ./gnovm/cmd/gno ./gno.land/cmd/gnokey && cd contribs/gnodev && go install .)

cd gno/p/chiptune && gno test -v .      # 11 tests
cd ../../r/lutebox && gno test -v .     # 7 tests

# local chain + gnoweb on http://127.0.0.1:8888
cd gno && gnodev local -add-account <your-g1-address>=100000000000ugnot \
  -paths gno.land/r/g1jkf2y770ekgzpy6g54n6er33u2j4d7q5xa8wa8/lutebox
NETWORK=local ./scripts/seed.sh mykey
```

Deploy to Onyx (fund the key at https://faucet.gno.land first):

```sh
NS=<your-g1-address> KEY=mykey ./scripts/deploy.sh   # deploy under your own namespace: update the module paths in gnomod.toml + imports
./scripts/seed.sh mykey                              # optional demo content
```

Then host `player/` on GitHub Pages and point the realm at it:
`./scripts/call.sh mykey SetPlayerURL https://<you>.github.io/lutebox/player/`

## License

MIT
