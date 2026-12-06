# Demo video script (about 2 minutes)

Recording tips: 1080p screen capture, browser at 110% zoom, wallet = Adena on Onyx. Put music in the background only
where noted; the point is that the music comes from the chain. Keep each shot short.

| # | Time | Screen | Voice-over / caption |
| --- | --- | --- | --- |
| 1 | 0:00-0:08 | Web player, "Mead Hall Jig" playing, playhead moving | "This tune isn't stored on a server. Every note lives in a Gno.land realm." |
| 2 | 0:08-0:20 | gnoweb home of the realm: stats, Tavern favourite piano roll, Fresh tunes table | "This is Lutebox, an on-chain chiptune studio. gnoweb is the whole interface: the piano roll is an SVG the realm renders itself." |
| 3 | 0:20-0:35 | Click **Compose a new song**, the pre-filled `$help` form, sign with Adena | "Compose a song: a title, a key, a scale, a tempo. One transaction." |
| 4 | 0:35-0:55 | Song page, **Write** form: paste `0-2-4-..7-6-4-2-0-......4-2-0...` into track 0, then drums. Refresh: the roll fills in | "Each track is 32 steps. Notes are scale degrees, so you can't hit a wrong note. Paste a track, or edit one step at a time." |
| 5 | 0:55-1:05 | Player, load the new song id, press Play | "And there it is, read straight from the chain over RPC and played with WebAudio." |
| 6 | 1:05-1:25 | Another song: **Remix** button, sign, then the new song's Family tree section and `:song/N/tree` | "Anyone can remix any song. The remix remembers its parent, so every song has an on-chain family tree." |
| 7 | 1:25-1:45 | Royalties section showing the 0.75 / 0.1875 / 0.0625 split, press **Tip 1 GNOT**, sign, then the composer table "Earned" updates | "Tips flow up the tree. The remixer keeps 75%, and 25% flows to the original, every generation. Original artists get paid for every remix." |
| 8 | 1:45-1:55 | `:song/1/abc` page, then a glimpse of `chiptune` package source on gnoweb | "Every song exports as ABC sheet music, and the music engine is a reusable Gno package any realm can import." |
| 9 | 1:55-2:00 | Logo/title card: "Lutebox · onyx.testnets.gno.land/r/g1jkf2y…/lutebox" | "Lutebox. Compose, remix, and get paid on Gno.land." |

Shot checklist before recording:
- Seed data exists (`scripts/seed.sh`), including a 3-level remix chain and one tip.
- The player is hosted (GitHub Pages) and `SetPlayerURL` is set, so the **▶ Play** button appears on song pages.
- The Adena wallet is funded from the Onyx faucet.
