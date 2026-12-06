"""Assemble the Lutebox demo video (1920x1080, 30 fps) from live captures.

Inputs (made by capture.js / tts.sh / the on-chain run): shots/*.png, player/*.png,
songs/*.json, narration/*.mp3, tx/*.txt, hashes.txt.  Output: lutebox-demo.mp4
Run from video/:  ./venv/bin/python scripts/build.py [--preview SECONDS] [--only SECTION]
"""
import json, math, os, re, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
import synth

W, H, FPS, SR = 1920, 1080, 30, synth.SR
BG, PANEL, AMBER, CREAM, TEXT, MUTED = "#140e0b", "#1f1712", "#f5a524", "#fde68a", "#f3e9dc", "#8b7a66"
GREEN = "#34d399"
TRACK_COLORS = ["#f5a524", "#a78bfa", "#34d399", "#f87171"]
FD = "/usr/share/fonts/truetype/sand-box/google/"
_fc = {}
def font(kind, size, weight="Regular"):
    k = (kind, size, weight)
    if k not in _fc:
        path = {"sans": FD + "Inter/Inter-VariableFont_opsz,wght.ttf",
                "mono": FD + "JetBrains Mono/JetBrainsMono-VariableFont_wght.ttf",
                "pixel": FD + "Press Start 2P/PressStart2P-Regular.ttf"}[kind]
        f = ImageFont.truetype(path, size)
        if kind != "pixel":
            try: f.set_variation_by_name(weight)
            except Exception: pass
        _fc[k] = f
    return _fc[k]

def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def keyed(keys, t):
    """keys: [(t, (v1, v2, ...)), ...] -> eased interpolation"""
    if t <= keys[0][0]: return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            u = ease((t - t0) / (t1 - t0))
            return tuple(x + (y - x) * u for x, y in zip(a, b))
    return keys[-1][1]

_img = {}
def img(path):
    if path not in _img: _img[path] = Image.open(path).convert("RGB")
    return _img[path]

def cam(im, y, zoom, cx):
    """crop a 16:9 window (top y, zoom, center x) from a tall screenshot -> 1920x1080"""
    cw, ch = W / zoom, H / zoom
    x0 = min(max(cx - cw / 2, 0), im.width - cw)
    y0 = min(max(y, 0), max(im.height - ch, 0))
    if im.height < ch:  # short page: pad
        canvas = Image.new("RGB", (im.width, int(ch) + 1), "white"); canvas.paste(im, (0, 0)); im = canvas
    return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))

def rrect(d, box, r, fill, outline=None, width=1):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)

def chip(frame, text, pos="tr", live=True, alpha=1.0):
    if alpha <= 0: return
    ov = Image.new("RGBA", frame.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    f = font("sans", 26, "SemiBold"); tw = d.textlength(text, font=f)
    w, h = tw + (70 if live else 40), 52
    x = W - w - 40 if pos == "tr" else 40; y = 34
    a = int(235 * alpha)
    rrect(d, (x, y, x + w, y + h), 26, (20, 14, 11, a))
    if live: d.ellipse((x + 22, y + 19, x + 36, y + 33), fill=(248, 113, 113, a))
    d.text((x + (50 if live else 20), y + 12), text, font=f, fill=(253, 230, 138, int(255 * alpha)))
    frame.alpha_composite(ov)

# ---------------------------------------------------------------- data
songs = {i: json.load(open(f"songs/song{i}.json")) for i in range(1, 8)}
hashes = dict(reversed(l.split()) for l in open("hashes.txt").read().split("\n") if l.strip())
def b64(h):
    import base64; return base64.b64encode(bytes.fromhex(h)).decode()
narr = json.load(open("scripts/narration.json"))
def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))
ndur = {s["id"]: dur(f"narration/{s['id']}.mp3") for s in narr}

# ---------------------------------------------------------------- timeline
# (id, duration, narration offset)
SECTIONS = [("s1_hook", 10.5, 1.0), ("s2_idea", 12.3, 0.6), ("s3_compose", 11.0, 0.4), ("s3b_page", 10.6, 0.4),
            ("s4_player", 14.0, 0.5), ("s5_remix", 9.8, 0.4), ("s5b_tip", 13.2, 0.4), ("s5c_scan", 6.0, 0.3),
            ("s6_tech", 15.6, 0.5), ("s7_close", 9.5, 0.8)]
START = {}; t = 0.0
for sid, d, _ in SECTIONS: START[sid] = t; t += d
TOTAL = t
XF = 0.35  # visual crossfade

# when each Write lands in the compose terminal (section-relative)
WRITE_T = [4.6, 5.9, 7.2, 8.5]
SONG6_ORIGIN = START["s3_compose"] + WRITE_T[0]

# ---------------------------------------------------------------- terminal
TERM_TITLE = "gnokey  —  onyx-1 testnet"
def short(a): return a[:9] + "…" + a[-4:]
PKG = "gno.land/r/g1jkf2y770ekgzpy6g54n6er33u2j4d7q5xa8wa8/lutebox"
COMMON = ["  -gas-fee 50000ugnot -gas-wanted 40000000 -broadcast \\", "  -chainid onyx-1 -remote https://rpc.onyx.testnets.gno.land:443 \\"]

def call_lines(fn, args, key, send=None, full=True):
    a = " ".join("-args " + (f"\"{x}\"" if (" " in x or "-" in x or "." in x) else x) for x in args)
    if full:
        return ["gnokey maketx call -pkgpath " + PKG + " \\", f"  -func {fn} {a}" + (f" -send {send}" if send else "") + " \\"] + COMMON + [f"  {key}"]
    return [f"gnokey maketx call … -func {fn} {a} {key}"]

def tx_out(name, fn, ret=None, extra=()):
    h = hashes[name]; raw = open(f"tx/{name_to_file[name]}").read()
    height = re.search(r"HEIGHT:\s+(\d+)", raw).group(1); gas = re.search(r"GAS USED:\s+(\d+)", raw).group(1)
    out = ([(ret, CREAM)] if ret else []) + [("OK!", GREEN), (f"GAS USED:   {gas}", MUTED), (f"HEIGHT:     {height}", MUTED)]
    out += list(extra)
    out += [(f"TX HASH:    {b64(h)}", TEXT)]
    return out
name_to_file = {"compose6": "01-Compose.txt", "write-lead": "02-Write.txt", "write-harm": "03-Write.txt", "write-bass": "04-Write.txt",
                "write-drums": "05-Write.txt", "remix5to7": "06-Remix.txt", "edit7": "07-Edit.txt", "tip7": "08-Tip.txt"}

class Term:
    """A scripted terminal: commands are typed, output lines pop in."""
    def __init__(self, box, size=24, title=TERM_TITLE):
        self.box, self.size, self.title, self.items = box, size, title, []
    def cmd(self, t, lines, cps=140):
        self.items.append(("cmd", t, lines, cps)); return t + sum(len(l) for l in lines) / cps
    def out(self, t, lines, gap=0.07):
        self.items.append(("out", t, lines, gap)); return t + gap * len(lines)
    def render(self, frame, t):
        x0, y0, x1, y1 = self.box
        ov = Image.new("RGBA", frame.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        rrect(d, (x0 + 8, y0 + 14, x1 + 8, y1 + 14), 18, (0, 0, 0, 90))
        rrect(d, (x0, y0, x1, y1), 18, (17, 12, 10, 250), outline=(70, 52, 40, 255), width=2)
        d.rectangle((x0 + 2, y0 + 46, x1 - 2, y0 + 47), fill=(70, 52, 40, 255))
        for i, c in enumerate(["#f87171", "#fbbf24", "#34d399"]): d.ellipse((x0 + 22 + i * 28, y0 + 16, x0 + 38 + i * 28, y0 + 32), fill=c)
        f = font("mono", self.size); fb = font("mono", self.size, "Bold"); lh = int(self.size * 1.45)
        tf = font("sans", 20, "Medium"); d.text(((x0 + x1) / 2 - d.textlength(self.title, font=tf) / 2, y0 + 13), self.title, font=tf, fill=MUTED)
        rows = []  # (text, color, is_prompt)
        cursor = None
        for kind, t0, lines, p in self.items:
            if t < t0: break
            if kind == "cmd":
                n = int((t - t0) * p)
                for i, l in enumerate(lines):
                    shown = l[:max(n, 0)]; n -= len(l)
                    if i > 0 and not shown and n < 0: break
                    rows.append((shown, TEXT, i == 0)); cursor = len(rows) - 1
                    if n < 0: break
            else:
                k = int((t - t0) / p) + 1
                for l, c in lines[:k]: rows.append((l, c, False))
                cursor = None
        maxrows = int((y1 - y0 - 80) / lh)
        if cursor is None and (not self.items or t >= self.items[-1][1]): rows.append(("", TEXT, True)); cursor = len(rows) - 1
        off = max(0, len(rows) - maxrows); y = y0 + 66
        for i, (txt, col, prompt) in enumerate(rows[off:]):
            x = x0 + 28
            if prompt:
                d.text((x, y), "$", font=fb, fill=AMBER); x += d.textlength("$ ", font=fb)
            d.text((x, y), txt, font=f, fill=col)
            if i + off == cursor and int(t * 2.2) % 2 == 0:
                cx = x + d.textlength(txt, font=f); d.rectangle((cx + 2, y + 3, cx + self.size * 0.6, y + self.size + 4), fill=AMBER)
            y += lh
        frame.alpha_composite(ov)

# ---------------------------------------------------------------- mini piano roll (for the compose scene + close)
def roll(d, song, box, tracks=(0, 1, 2, 3), step=-1, alpha=255, grid=True):
    x0, y0, x1, y1 = box; n = song["steps"]
    notes = [m for tr in song["tracks"][:3] for m in tr["midi"] if m >= 0]
    lo, hi = (min(notes) - 2, max(notes) + 2) if notes else (58, 74)
    dh = (y1 - y0) * 0.16; cw = (x1 - x0) / n; rh = (y1 - y0 - dh - 10) / (hi - lo + 1)
    if grid:
        for i in range(0, n + 1, 4):
            d.rectangle((x0 + i * cw, y0, x0 + i * cw + 1, y1), fill=(107, 84, 66, alpha) if i % 16 == 0 else (58, 44, 35, alpha))
    if step >= 0: d.rectangle((x0 + step * cw, y0, x0 + (step + 1) * cw, y1), fill=(253, 230, 138, int(alpha * 0.18)))
    for ti in (2, 1, 0):
        if ti not in tracks: continue
        m = song["tracks"][ti]["midi"]; c = Image.new("RGB", (1, 1), TRACK_COLORS[ti]).getpixel((0, 0))
        for i, v in enumerate(m):
            if v < 0: continue
            ln = 1
            while i + ln < n and m[i + ln] == -2: ln += 1
            yy = y0 + (hi - v) * rh
            d.rectangle((x0 + i * cw + 2, yy + 1, x0 + (i + ln) * cw - 2, yy + max(rh - 2, 3)), fill=c + (alpha,))
    if 3 in tracks:
        c = Image.new("RGB", (1, 1), TRACK_COLORS[3]).getpixel((0, 0)); lanes = {36: 0, 38: 1, 42: 2, 46: 3}
        for i, v in enumerate(song["tracks"][3]["midi"]):
            if v in lanes:
                yy = y1 - dh + lanes[v] * dh / 4
                d.rectangle((x0 + i * cw + 4, yy, x0 + (i + 1) * cw - 4, yy + dh / 4 - 3), fill=c + (alpha,))

def step_at(song, origin, tg):
    sd = 60 / song["tempo"] / 4
    return int(math.floor((tg - origin) / sd)) % song["steps"] if tg >= origin else -1

# ---------------------------------------------------------------- scenes (t = section-relative, tg = global)
def base(color=BG): return Image.new("RGBA", (W, H), color)

def player_frame(sid, song_id, origin, tg, zoom_keys):
    s = step_at(songs[song_id], origin, tg)
    im = img(f"player/p{song_id}-{s:02d}.png") if s >= 0 else img(f"player/p{song_id}-idle.png")
    z, cx, cy = keyed(zoom_keys, tg - START[sid])
    return cam(im, cy - H / z / 2, z, cx).convert("RGBA")

def s1(t, tg):
    fr = player_frame("s1_hook", 7, START["s1_hook"], tg, [(0, (1.0, 960, 540)), (10.5, (1.28, 960, 560))])
    if t < 4.2:
        a = 1 - ease((t - 3.4) / 0.8) if t > 3.4 else ease(t / 0.6)
        ov = Image.new("RGBA", fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.rectangle((0, 0, W, H), fill=(20, 14, 11, int(150 * a)))
        f = font("pixel", 120); tx = "LUTEBOX"; tw = d.textlength(tx, font=f)
        d.text((W / 2 - tw / 2 + 8, 400 + 8), tx, font=f, fill=(0, 0, 0, int(200 * a)))
        d.text((W / 2 - tw / 2, 400), tx, font=f, fill=(245, 165, 36, int(255 * a)))
        f2 = font("sans", 40, "Medium"); s2t = "an on-chain chiptune studio on Gno.land"
        d.text((W / 2 - d.textlength(s2t, font=f2) / 2, 570), s2t, font=f2, fill=(253, 230, 138, int(255 * a)))
        fr.alpha_composite(ov)
    chip(fr, "LIVE  ·  song #7 played from the Onyx testnet", alpha=ease((t - 4.0) / 0.5))
    return fr

def s2(t, tg):
    y, z, cx = keyed([(0, (0, 1.0, 960)), (3.2, (0, 1.0, 960)), (7.5, (1000, 1.12, 760)), (12.3, (1060, 1.12, 760))], t)
    fr = cam(img("shots/home.png"), y, z, cx).convert("RGBA")
    chip(fr, "gnoweb  ·  realm home page, rendered on-chain", alpha=ease((t - 0.3) / 0.5))
    return fr

S3_TERM = Term((50, 120, 1190, 1000), size=21)
def build_s3():
    T = S3_TERM; t = 0.4
    t = T.cmd(t, call_lines("Compose", ["Last Call", "G", "major", "112"], "deployer"), cps=170) + 0.35
    T.out(t, tx_out("compose6", "Compose", "(6 uint64)", [("STORAGE FEE: 627900ugnot", MUTED)]), gap=0.06)
    pats = [tr["pattern"] for tr in songs[6]["tracks"]]
    for i, nm in enumerate(["write-lead", "write-harm", "write-bass", "write-drums"]):
        tw = WRITE_T[i] - 0.75
        T.cmd(tw, call_lines("Write", ["6", str(i), pats[i]], "deployer", full=False), cps=110)
        raw = open(f"tx/{name_to_file[nm]}").read(); height = re.search(r"HEIGHT:\s+(\d+)", raw).group(1)
        T.out(WRITE_T[i], [(f"OK!  height {height}  tx {b64(hashes[nm])[:22]}…", GREEN)])
build_s3()
def s3(t, tg):
    fr = base(); S3_TERM.render(fr, t)
    ov = Image.new("RGBA", fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    x0, y0, x1, y1 = 1230, 260, 1870, 860
    rrect(d, (x0, y0, x1, y1), 18, (31, 23, 18, 255), outline=(70, 52, 40, 255), width=2)
    d.text((x0 + 28, y0 + 22), "song #6 · Last Call", font=font("sans", 30, "SemiBold"), fill=CREAM)
    d.text((x0 + 28, y0 + 64), "G major · 112 bpm", font=font("sans", 22), fill=MUTED)
    written = tuple(i for i, wt in enumerate(WRITE_T) if t >= wt)
    st = step_at(songs[6], SONG6_ORIGIN, tg) if written else -1
    d.rectangle((x0 + 24, y0 + 110, x1 - 24, y1 - 90), fill=(20, 14, 11, 255))
    roll(d, songs[6], (x0 + 30, y0 + 116, x1 - 30, y1 - 96), tracks=written, step=st)
    for i, n in enumerate(["Lead", "Harmony", "Bass", "Drums"]):
        on = i in written; xx = x0 + 30 + i * 150
        d.ellipse((xx, y1 - 60, xx + 18, y1 - 42), fill=TRACK_COLORS[i] if on else "#4a3a2f")
        d.text((xx + 26, y1 - 65), n, font=font("sans", 22, "Medium"), fill=TEXT if on else MUTED)
    fr.alpha_composite(ov)
    chip(fr, "real transactions on Onyx (chain onyx-1)")
    return fr

def s3b(t, tg):
    y, z, cx = keyed([(0, (120, 1.18, 760)), (3.0, (120, 1.18, 760)), (5.2, (820, 1.18, 760)), (7.4, (1330, 1.12, 780)), (10.6, (1420, 1.12, 780))], t)
    fr = cam(img("shots/song6.png"), y, z, cx).convert("RGBA")
    chip(fr, "song page  ·  SVG piano roll + gnoweb forms")
    return fr

def s4(t, tg):
    fr = player_frame("s4_player", 6, SONG6_ORIGIN, tg, [(0, (1.0, 960, 540)), (5, (1.3, 960, 560)), (14, (1.3, 960, 560))])
    chip(fr, "akagami297.github.io/lutebox  ·  reads the chain over JSON-RPC", alpha=1 - ease((t - 4.5) / 0.5))
    labels = [("square", "lead"), ("sawtooth", "harmony"), ("triangle", "bass"), ("noise", "drums")]
    ov = Image.new("RGBA", fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for i, (a, b) in enumerate(labels):
        al = ease((t - (7.2 + i * 0.9)) / 0.35)
        if al <= 0: continue
        x = 330 + i * 330; y = 840 - 18 * (1 - al)
        rrect(d, (x, y, x + 300, y + 66), 33, (20, 14, 11, int(235 * al)), outline=TRACK_COLORS[i], width=3)
        d.text((x + 28, y + 16), a, font=font("mono", 28, "Bold"), fill=TRACK_COLORS[i])
        d.text((x + 34 + d.textlength(a, font=font("mono", 28, "Bold")), y + 18), b, font=font("sans", 26), fill=TEXT)
    fr.alpha_composite(ov)
    return fr

S5_TERM = Term((70, 130, 1850, 600), size=24)
S5_TERM.out(S5_TERM.cmd(0.3, call_lines("Remix", ["5", "Night Shift Dub - Last Round"], "remixer"), cps=190) + 0.3,
            tx_out("remix5to7", "Remix", "(7 uint64)"), gap=0.08)
def s5(t, tg):
    if t < 5.0:
        fr = base(); S5_TERM.render(fr, t)
        ov = Image.new("RGBA", fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        al = ease((t - 2.2) / 0.4)
        if al > 0:
            chain = [("#1 Mead Hall Jig", "deployer"), ("#4 Night Shift", "remixer"), ("#5 Night Shift Dub", "listener"), ("#7 Last Round", "remixer")]
            x = 110
            for i, (a, b) in enumerate(chain):
                bw = 380; y = 700
                hl = i == 3
                rrect(d, (x, y, x + bw, y + 120), 20, (31, 23, 18, int(255 * al)), outline=AMBER if hl else (70, 52, 40, 255), width=3)
                d.text((x + 24, y + 22), a, font=font("sans", 30, "SemiBold"), fill=CREAM if hl else TEXT)
                d.text((x + 24, y + 68), f"by {b}", font=font("sans", 24), fill=MUTED)
                if i < 3: d.text((x + bw + 14, y + 36), "→", font=font("sans", 44, "Bold"), fill=AMBER)
                x += bw + 70
            d.text((110, 860), "generation 4 of one family tree — the realm stores each song's parent", font=font("sans", 28), fill=(139, 122, 102, int(255 * al)))
        fr.alpha_composite(ov)
        chip(fr, "remixer key  ·  Remix(5) on Onyx")
        return fr
    z, cx, cy = keyed([(5.0, (1.35, 560, 300)), (9.8, (1.6, 560, 330))], t)
    fr = cam(img("shots/tree7.png"), cy - H / z / 2, z, cx).convert("RGBA")
    chip(fr, "song/7/tree  ·  family tree from on-chain parents")
    return fr

TIP = json.loads(re.search(r"EVENTS:\s+(\[.*\])", open("tx/08-Tip.txt").read()).group(1))
SPLIT = [(e["coins"][0]["amount"], e["to"]) for e in TIP[1:5]]
WHO = {"g1yknazxl8nc4gutyltf943htpesh5d95vq9ceg3": "remixer", "g1h6jyl5j73rpda3gqxezm4mw56rl8fcka6dlf4t": "listener",
       "g1jkf2y770ekgzpy6g54n6er33u2j4d7q5xa8wa8": "deployer"}
FOR = ["#7 Night Shift Dub - Last Round", "#5 Night Shift Dub", "#4 Mead Hall Jig - Night Shift", "#1 Mead Hall Jig"]
S5B_TERM = Term((70, 100, 1850, 470), size=23)
_t = S5B_TERM.cmd(0.3, ["gnokey maketx call -pkgpath " + PKG + " \\", "  -func Tip -args 7 -send 1000000ugnot -broadcast -chainid onyx-1 … \\", "  fan"], cps=200) + 0.3
S5B_TERM.out(_t, [("OK!", GREEN), (f"HEIGHT:     1666246", MUTED), (f"TX HASH:    {b64(hashes['tip7'])}", TEXT),
                  ("EVENTS:     1000000ugnot  fan → realm, then 4 transfers out:", CREAM)], gap=0.1)
SPLIT_T = [2.9, 3.9, 4.6, 5.3]
def s5b(t, tg):
    if t < 7.0:
        fr = base(); S5B_TERM.render(fr, t)
        ov = Image.new("RGBA", fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for i, ((amt, to), st) in enumerate(zip(SPLIT, SPLIT_T)):
            al = ease((t - st) / 0.35)
            if al <= 0: continue
            y = 500 + i * 104; x = 110
            frac = amt / 1_000_000
            rrect(d, (x, y, 1810, y + 96), 16, (31, 23, 18, int(255 * al)))
            d.text((x + 24, y + 14), f"{amt / 1e6:g} GNOT", font=font("mono", 34, "Bold"), fill=CREAM)
            d.text((x + 24, y + 58), f"→ {short(to)}  ({WHO[to]})", font=font("mono", 22), fill=MUTED)
            d.text((x + 430, y + 30), FOR[i], font=font("sans", 30, "Medium"), fill=TEXT)
            bx = 1030; bw = 740 * frac * ease((t - st) / 0.8)
            d.rectangle((bx, y + 36, bx + 740, y + 60), fill=(58, 44, 35, int(255 * al)))
            d.rectangle((bx, y + 36, bx + max(bw, 3), y + 60), fill=AMBER)
            d.text((bx + 750 - 110, y + 64), f"{frac * 100:g}%", font=font("mono", 20), fill=MUTED)
        fr.alpha_composite(ov)
        chip(fr, "fan key tips 1 GNOT  ·  realm pays the whole lineage")
        return fr
    y, z, cx = keyed([(7.0, (2440, 1.25, 700)), (9.0, (2560, 1.45, 640)), (13.2, (2580, 1.5, 640))], t)
    fr = cam(img("shots/song7.png"), y, z, cx).convert("RGBA")
    chip(fr, "song/7  ·  royalties rendered by the realm")
    return fr

def s5c(t, tg):
    y, z, cx = keyed([(0, (0, 1.0, 960)), (1.4, (0, 1.0, 960)), (3.6, (1180, 1.18, 920)), (6.0, (1200, 1.2, 920))], t)
    fr = cam(img("shots/gnoscan-events.png"), y, z, cx).convert("RGBA")
    chip(fr, "gnoscan.io  ·  tip tx EAC1ACBC…6FAB15 on onyx-1")
    return fr

S6_TERM = Term((150, 140, 1770, 960), size=25, title="gno test")
_t = S6_TERM.cmd(0.2, ["gno test -v ./p/chiptune ./r/lutebox"], cps=40) + 0.3
_tests = [l for l in open("tx/tests.txt").read().splitlines()[2:] if l.strip()]
S6_TERM.out(_t, [(l, GREEN if "ok" in l[:3] else TEXT) for l in _tests], gap=0.12)
def s6(t, tg):
    if t < 4.6:
        z, cx, y = keyed([(0, (1.2, 760, 150)), (4.6, (1.45, 640, 300))], t)
        fr = cam(img("shots/abc6.png"), y, z, cx).convert("RGBA")
        chip(fr, "song/6/abc  ·  ABC sheet music export")
        return fr
    if t < 10.2:
        y, z, cx = keyed([(4.6, (120, 1.2, 740)), (10.2, (2300, 1.2, 740))], t)
        fr = cam(img("shots/pkg.png"), y, z, cx).convert("RGBA")
        chip(fr, "p/chiptune  ·  reusable, stateless music package")
        return fr
    fr = base(); S6_TERM.render(fr, t - 10.2)
    ov = Image.new("RGBA", fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    al = ease((t - 13.6) / 0.4)
    if al > 0:
        rrect(d, (1290, 800, 1740, 920), 20, (52, 211, 153, int(235 * al)))
        d.text((1325, 828), "18 tests passing", font=font("sans", 44, "Bold"), fill=(20, 14, 11, int(255 * al)))
    fr.alpha_composite(ov)
    return fr

def s7(t, tg):
    fr = base(); ov = Image.new("RGBA", fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    st = step_at(songs[7], START["s7_close"], tg)
    roll(d, songs[7], (60, 60, W - 60, H - 60), step=st, alpha=34, grid=False)
    fr.alpha_composite(ov); ov = Image.new("RGBA", fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    a = ease(t / 0.8)
    f = font("pixel", 110); tx = "LUTEBOX"; tw = d.textlength(tx, font=f)
    d.text((W / 2 - tw / 2 + 8, 228), tx, font=f, fill=(0, 0, 0, int(220 * a)))
    d.text((W / 2 - tw / 2, 220), tx, font=f, fill=(245, 165, 36, int(255 * a)))
    l1 = "Compose  ·  Remix  ·  Tip"; f1 = font("sans", 48, "SemiBold")
    d.text((W / 2 - d.textlength(l1, font=f1) / 2, 385), l1, font=f1, fill=(253, 230, 138, int(255 * a)))
    links = [("Repo", "github.com/Akagami297/lutebox"), ("Player", "akagami297.github.io/lutebox"),
             ("Realm", "onyx.testnets.gno.land/r/g1jkf2y770ekgzpy6g54n6er33u2j4d7q5xa8wa8/lutebox")]
    for i, (k, v) in enumerate(links):
        al = ease((t - 1.0 - i * 0.35) / 0.5); y = 520 + i * 74
        fk, fv = font("sans", 30, "SemiBold"), font("mono", 30)
        total = d.textlength(k, font=fk) + 24 + d.textlength(v, font=fv); x = W / 2 - total / 2
        d.text((x, y), k, font=fk, fill=(139, 122, 102, int(255 * al)))
        d.text((x + d.textlength(k, font=fk) + 24, y), v, font=fv, fill=(243, 233, 220, int(255 * al)))
    f3 = font("sans", 26); l3 = "Live on the Onyx testnet  ·  built for the Gnome Tavern hackathon"
    al = ease((t - 2.4) / 0.6)
    d.text((W / 2 - d.textlength(l3, font=f3) / 2, 790), l3, font=f3, fill=(139, 122, 102, int(255 * al)))
    fr.alpha_composite(ov)
    if t > TOTAL - START["s7_close"] - 1.0:
        k = ease((t - (TOTAL - START["s7_close"] - 1.0)) / 1.0)
        fr.alpha_composite(Image.new("RGBA", fr.size, (0, 0, 0, int(255 * k))))
    return fr

SCENES = {"s1_hook": s1, "s2_idea": s2, "s3_compose": s3, "s3b_page": s3b, "s4_player": s4, "s5_remix": s5,
          "s5b_tip": s5b, "s5c_scan": s5c, "s6_tech": s6, "s7_close": s7}

# ---------------------------------------------------------------- captions (from edge-tts sentence timings)
def srt_cues(path, offset):
    cues = []
    for blk in open(path).read().strip().split("\n\n"):
        ls = blk.strip().splitlines()
        if len(ls) < 3: continue
        a, b = [sum(float(x) * m for x, m in zip(p.replace(",", ".").split(":"), (3600, 60, 1))) for p in ls[1].split(" --> ")]
        cues.append((a + offset, b + offset, " ".join(ls[2:])))
    return cues
CUES = []
for sid, d, off in SECTIONS:
    for a, b, txt in srt_cues(f"narration/{sid}.srt", START[sid] + off):
        words = txt.split()
        # split long sentences into ~2-line chunks, timed by character share
        chunks, cur = [], []
        for w in words:
            if len(" ".join(cur + [w])) > 62 and cur: chunks.append(" ".join(cur)); cur = []
            cur.append(w)
        if cur: chunks.append(" ".join(cur))
        tot = sum(len(c) for c in chunks); t0 = a
        for c in chunks:
            t1 = t0 + (b - a) * len(c) / tot; CUES.append((t0, t1, c)); t0 = t1
CUES.sort()
def caption(fr, tg):
    cur = [c for c in CUES if c[0] <= tg < c[1] + 0.05]
    if not cur: return
    txt = cur[-1][2]; f = font("sans", 40, "SemiBold")
    ov = Image.new("RGBA", fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    tw = d.textlength(txt, font=f); x = W / 2 - tw / 2; y = H - 128
    rrect(d, (x - 26, y - 14, x + tw + 26, y + 62), 16, (12, 9, 7, 205))
    d.text((x, y), txt, font=f, fill=(255, 250, 240, 255))
    fr.alpha_composite(ov)

def write_srt(path):
    def ts(x): h, r = divmod(x, 3600); m, s = divmod(r, 60); return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", ",")
    with open(path, "w") as f:
        for i, (a, b, c) in enumerate(CUES, 1): f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{c}\n\n")

# ---------------------------------------------------------------- frames
def section_at(tg):
    for sid, d, _ in SECTIONS:
        if tg < START[sid] + d: return sid
    return SECTIONS[-1][0]
def frame_at(tg):
    sid = section_at(tg); t = tg - START[sid]
    fr = SCENES[sid](t, tg)
    idx = [s[0] for s in SECTIONS].index(sid)
    if idx > 0 and t < XF:  # crossfade from the previous scene's last frame
        psid = SECTIONS[idx - 1][0]; pd = SECTIONS[idx - 1][1]
        prev = SCENES[psid](pd - 1 / FPS, START[psid] + pd - 1 / FPS)
        fr = Image.blend(prev, fr, ease(t / XF))
    caption(fr, tg)
    return fr.convert("RGB")

# ---------------------------------------------------------------- audio
def load_mp3(p):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"])
    return np.frombuffer(raw, dtype="<f4").astype(np.float64)
def place(buf, x, t0, g=1.0):
    s = int(t0 * SR); e = min(len(buf), s + len(x)); buf[s:e] += x[: e - s] * g

def build_audio(path):
    n = int((TOTAL + 0.5) * SR); voice = np.zeros(n); music = np.zeros(n)
    for sid, d, off in SECTIONS:
        v = load_mp3(f"narration/{sid}.mp3"); place(voice, v / (np.abs(v).max() + 1e-9) * 0.9, START[sid] + off)
    def loopwav(song, t0, t1, tracks=(0, 1, 2, 3)):
        sd = 60 / songs[song]["tempo"] / 4 * 32; loops = int(math.ceil((t1 - t0) / sd)) + 1
        return synth.render(songs[song], loops, tracks)
    def env(t0, t1, fade=0.35):
        e = np.zeros(n); s, ee = int(t0 * SR), min(int(t1 * SR), n); e[s:ee] = 1
        fl = int(fade * SR)
        if s > 0: e[s:s + fl] *= np.linspace(0, 1, fl)
        e[max(ee - fl, 0):ee] *= np.linspace(1, 0, ee - max(ee - fl, 0))
        return e
    # song7 hook, song1 under the idea, song6 built track by track, song7 under remix/tip, song3 under tech, song7 close
    plan = [(7, 0, START["s2_idea"] + 0.2, 1.0),
            (1, START["s2_idea"], SONG6_ORIGIN + 0.3, 0.55)]
    for song, t0, t1, lvl in plan:
        x = np.zeros(n); place(x, loopwav(song, t0, t1), t0); music += x * env(t0, t1) * lvl
    s6x = np.zeros(n)
    for ti in range(4):
        x = np.zeros(n); place(x, loopwav(6, SONG6_ORIGIN, START["s5_remix"], (ti,)), SONG6_ORIGIN)
        s6x += x * env(START["s3_compose"] + WRITE_T[ti] - 0.05, START["s5_remix"] + 0.2, fade=0.12 if ti else 0.3)
    lvl6 = np.ones(n) * 0.6; lvl6[int(START["s4_player"] * SR):] = 1.0
    music += s6x * lvl6
    for song, t0, t1, lvl in [(7, START["s5_remix"], START["s6_tech"] + 0.2, 0.55), (3, START["s6_tech"], START["s7_close"] + 0.2, 0.5),
                              (7, START["s7_close"], TOTAL, 1.0)]:
        x = np.zeros(n); place(x, loopwav(song, t0, t1), t0); music += x * env(t0, t1, fade=0.35 if song != 7 or t1 < TOTAL else 1.2) * lvl
    # duck music under narration
    act = np.convolve((np.abs(voice) > 0.02).astype(float), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
    act = np.clip(act * 4, 0, 1); act = np.convolve(act, np.ones(int(0.15 * SR)) / int(0.15 * SR), mode="same")
    music *= 1 - 0.62 * act
    mix = voice + np.tanh(music * 0.85) * 0.8
    mix /= max(np.abs(mix).max(), 1e-9) / 0.95
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32000).astype("<i2").tobytes())

if __name__ == "__main__":
    args = sys.argv[1:]
    if "--still" in args:  # render single frames: --still t1 t2 ...
        os.makedirs("frames", exist_ok=True)
        for x in args[args.index("--still") + 1:]:
            frame_at(float(x)).save(f"frames/t{float(x):06.2f}.png"); print("frame", x)
        sys.exit()
    os.makedirs("render", exist_ok=True)
    print(f"total {TOTAL:.2f}s"); write_srt("lutebox-demo.srt"); build_audio("render/mix.wav")
    from concurrent.futures import ProcessPoolExecutor
    nfr = int(round(TOTAL * FPS))
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "render/mix.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                          "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                          "-movflags", "+faststart", "-shortest", "lutebox-demo.mp4"], stdin=subprocess.PIPE)
    def job(i): return frame_at(i / FPS).tobytes()
    with ProcessPoolExecutor(7) as ex:
        for i, b in enumerate(ex.map(job, range(nfr), chunksize=8)):
            p.stdin.write(b)
            if i % 300 == 0: print("frame", i, "/", nfr, flush=True)
    p.stdin.close(); p.wait(); print("done", p.returncode)
