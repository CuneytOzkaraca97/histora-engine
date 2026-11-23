"""Music bed + SFX for a Histora short, timed from its plan. Usage: audio.py key"""
import sys, json, numpy as np, wave
k = sys.argv[1]; P = json.load(open(f"web/stories/{k}/cuts.json")); SR = 48000; DUR = P["dur"] + 0.5; n = int(DUR * SR)
R = np.random.default_rng(abs(hash(k)) % 999)
KEYS = {"napoleon": (57, "maj"), "magellan": (50, "min"), "mehmed": (52, "min"), "onoda": (55, "min"), "viking": (53, "maj")}
root, mode = KEYS.get(k, (57, "maj")); bpm = {"napoleon": 112, "magellan": 98, "mehmed": 104, "onoda": 92, "viking": 108}.get(k, 104)
sc = [0, 2, 4, 5, 7, 9, 11] if mode == "maj" else [0, 2, 3, 5, 7, 8, 10]
f = lambda m: 440 * 2 ** ((m - 69) / 12)
def pluck(freq, d=0.5, bright=1.0):
    t = np.arange(int(d * SR)) / SR; e = np.exp(-t * 7)
    return e * (np.sin(2 * np.pi * freq * t) + 0.35 * bright * np.sin(4 * np.pi * freq * t) + 0.12 * np.sin(6 * np.pi * freq * t))
def put(buf, s, at, g=1.0):
    i = int(at * SR)
    if i >= len(buf): return
    j = min(len(buf), i + len(s)); buf[i:j] += g * s[: j - i]
m = np.zeros(n); beat = 60 / bpm
prog = [0, 5, 3, 4] if mode == "maj" else [0, 5, 3, 4]
chords = [[sc[(d) % 7], sc[(d + 2) % 7] + (12 if d + 2 >= 7 else 0), sc[(d + 4) % 7] + (12 if d + 4 >= 7 else 0)] for d in prog]
nb = int(DUR / beat) + 1
for b in range(nb):
    t = b * beat; ch = chords[(b // 8) % 4]
    if b % 2 == 0: put(m, pluck(f(root - 12 + ch[0]), 0.9, 0.3), t, 0.5)
    note = ch[[0, 1, 2, 1][b % 4]] + 12 * (b % 8 >= 4)
    put(m, pluck(f(root + note), 0.45), t, 0.32); put(m, pluck(f(root + ch[2] + 12), 0.3), t + beat / 2, 0.14)
    sh = R.normal(0, 1, int(0.04 * SR)) * np.exp(-np.arange(int(0.04 * SR)) / SR * 90); put(m, sh, t + beat / 2, 0.05)
fade = np.ones(n); L = int(1.2 * SR); fade[-L:] = np.linspace(1, 0, L); fade[: int(.3 * SR)] = np.linspace(0, 1, int(.3 * SR)); m *= fade
s = np.zeros(n)
def whoosh(d=0.35):
    N = int(d * SR); x = R.normal(0, 1, N); X = np.fft.rfft(x); fr = np.fft.rfftfreq(N, 1 / SR); X *= np.exp(-((fr - 1800) / 1500) ** 2); y = np.fft.irfft(X, N)
    return y / np.abs(y).max() * np.sin(np.linspace(0, np.pi, N)) ** 2
def popsfx():
    t = np.arange(int(0.12 * SR)) / SR; fr = 900 * np.exp(-t * 18) + 300; return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 30)
for i, t0 in enumerate(P["cuts"]):
    if i: put(s, whoosh(), t0 - 0.2, 0.8)
for tp in P.get("pops", []): put(s, popsfx(), tp, 0.9)
for name, buf in (("music", m), ("sfx", s)):
    w = wave.open(f"work/{k}.{name}.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(buf / (np.abs(buf).max() + 1e-9) * 0.8, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
print(k, "audio ok")
