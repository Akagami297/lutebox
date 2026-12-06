"""Offline re-implementation of the Lutebox web player's synth (player/index.html).

Renders a song's on-chain JSON (song/N/json) to audio with the same voices:
square lead (0.12), sawtooth harmony (0.06), triangle bass (0.3), and noise drums
(kick 150->40 Hz sine sweep, 1800 Hz band-passed snare, 7 kHz high-passed hats).
Oscillators are band-limited (additive), like WebAudio's periodic waves.
"""
import json, math
import numpy as np
from scipy.signal import lfilter

SR = 48000
VOICES = [("square", 0.12), ("sawtooth", 0.06), ("triangle", 0.3)]
rng = np.random.default_rng(7)
NOISE = rng.uniform(-1, 1, SR).astype(np.float64)

def hz(m): return 440.0 * 2 ** ((m - 69) / 12)

def osc(kind, f, n):
    t = np.arange(n) / SR
    out = np.zeros(n)
    kmax = int((SR / 2) // f)
    for k in range(1, kmax + 1):
        if kind == "square":
            if k % 2 == 0: continue
            a = 4 / (math.pi * k)
        elif kind == "sawtooth":
            a = 2 / (math.pi * k) * (-1) ** (k + 1)
        else:  # triangle
            if k % 2 == 0: continue
            a = 8 / (math.pi ** 2 * k * k) * (-1) ** ((k - 1) // 2)
        out += a * np.sin(2 * math.pi * f * k * t)
    return out

def env_tone(n, dur, gain):
    t = np.arange(n) / SR
    e = np.where(t < 0.005, t / 0.005 * gain, gain)
    rel = dur * 0.85
    e = np.where(t > rel, gain * np.clip((dur - t) / max(dur - rel, 1e-6), 0, 1), e)
    return e

def biquad(kind, f0, q=1.0):  # RBJ cookbook, as WebAudio BiquadFilterNode
    w0 = 2 * math.pi * f0 / SR; al = math.sin(w0) / (2 * q); c = math.cos(w0)
    if kind == "bandpass": b = [al, 0, -al]
    else: b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]
    a = [1 + al, -2 * c, 1 - al]
    return np.array(b) / a[0], np.array(a) / a[0]

def drum(note):
    if note == 36:
        n = int(0.2 * SR); t = np.arange(n) / SR
        f = np.where(t < 0.12, 150 * (40 / 150) ** (t / 0.12), 40)
        ph = 2 * math.pi * np.cumsum(f) / SR
        g = np.where(t < 0.18, 0.9 * (0.001 / 0.9) ** (t / 0.18), 0)
        return np.sin(ph) * g
    ln = 0.14 if note == 38 else 0.3 if note == 46 else 0.04
    n = int((ln + 0.01) * SR); t = np.arange(n) / SR
    b, a = biquad("bandpass" if note == 38 else "highpass", 1800 if note == 38 else 7000)
    x = lfilter(b, a, NOISE[:n])
    g0 = 0.5 if note == 38 else 0.22
    g = np.where(t < ln, g0 * (0.001 / g0) ** (t / ln), 0)
    return x * g

def render(song, loops=1, tracks=(0, 1, 2, 3), tail=0.4):
    step = 60 / song["tempo"] / 4
    total = song["steps"] * step * loops
    out = np.zeros(int((total + tail) * SR) + SR)
    for L in range(loops):
        t0 = L * song["steps"] * step
        for ti, tr in enumerate(song["tracks"]):
            if ti not in tracks: continue
            m = tr["midi"]
            for i, v in enumerate(m):
                if v < 0: continue
                s = int((t0 + i * step) * SR)
                if ti == 3:
                    x = drum(v)
                else:
                    ln = 1
                    while i + ln < len(m) and m[i + ln] == -2: ln += 1
                    dur = ln * step; n = int((dur + 0.02) * SR)
                    x = osc(VOICES[ti][0], hz(v), n) * env_tone(n, dur, VOICES[ti][1])
                out[s:s + len(x)] += x
    return out[: int((total + tail) * SR)]

def load(path): return json.load(open(path))

if __name__ == "__main__":
    import sys, wave
    song = load(sys.argv[1]); loops = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    y = render(song, loops); y = np.tanh(y * 0.9)
    with wave.open(sys.argv[2], "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((y * 32000).astype("<i2").tobytes())
