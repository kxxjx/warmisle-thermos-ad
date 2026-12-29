# -*- coding: utf-8 -*-
"""build_full_mix.py — assemble the 18.0 s WARMISLE audio master + stems on the host (numpy only).

Timeline (48 kHz, 24-bit, stereo):
  0.00– 5.00  S01 hero: original ambient bed, soft fade-in
  5.00–12.00  S02 pour: approved 7.0 s water foley (s02_water_foley_7s_v1.wav, silent 0–1.25 s), bed ducked
 12.00–18.00  S03 lid: cap foley (seat 12.97 s, twist 12.97–16.0 s, click 16.02 s), bed returns + fades out
"""
import os, wave, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
AUD = os.path.join(ROOT, "06_audio")
SR = 48000
DUR = 18.0
N = int(round(SR * DUR))


def read_wav(path):
    with wave.open(path, "rb") as w:
        ch, sw, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    if sw == 2:
        a = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    elif sw == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        v = (b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int8).astype(np.int32) << 16))
        a = v.astype(np.float64) / 8388608.0
    else:
        a = np.frombuffer(raw, dtype="<i4").astype(np.float64) / 2147483648.0
    a = a.reshape(-1, ch)
    if ch == 1:
        a = np.repeat(a, 2, axis=1)
    return a, sr


def resample_linear(x, sr_in, sr_out, n_out=None):
    if n_out is None:
        n_out = int(round(len(x) * sr_out / sr_in))
    t_out = np.linspace(0.0, len(x) - 1.0, n_out)
    idx = np.arange(len(x))
    y = np.empty((n_out, x.shape[1]))
    for c in range(x.shape[1]):
        y[:, c] = np.interp(t_out, idx, x[:, c])
    return y


def db(x):
    return 20.0 * np.log10(max(1e-12, x))


def rms(x):
    return float(np.sqrt((x ** 2).mean()))


def fade(x, a=0.0, b=0.0, sr=SR):
    y = x.copy()
    if a > 0:
        na = int(a * sr)
        y[:na] *= (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, na)))[:, None]
    if b > 0:
        nb = int(b * sr)
        y[-nb:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, nb)))[:, None]
    return y


def envelope(n, points):
    """Piecewise-linear envelope over n samples; points=[(seconds, gain), ...]."""
    t = np.arange(n) / SR
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    return np.interp(t, xs, ys)


def write_wav24(path, x):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    rng = np.random.default_rng(7)
    # TPDF dither at 1 LSB
    d = (rng.random(x.shape) - rng.random(x.shape)) / 8388608.0
    v = np.clip(x + d, -1.0, 1.0 - 1.0 / 8388608.0)
    iv = np.round(v * 8388608.0).astype(np.int32)
    b = np.empty((iv.shape[0], 2, 3), dtype=np.uint8)
    b[:, :, 0] = (iv & 0xFF).astype(np.uint8)
    b[:, :, 1] = ((iv >> 8) & 0xFF).astype(np.uint8)
    b[:, :, 2] = ((iv >> 16) & 0xFF).astype(np.uint8)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(3)
        w.setframerate(SR)
        w.writeframes(b.tobytes())
    print("wrote %s  %.3fs  peak %.2f dBFS  rms %.2f dBFS  bytes %d" % (
        os.path.relpath(path, ROOT), len(x) / SR, db(np.abs(x).max()), db(rms(x)), os.path.getsize(path)))


# ---------------- 1. ambient bed ----------------
mus, sr_m = read_wav(os.path.join(AUD, "source", "music_bed_ai_raw.wav"))
mus = resample_linear(mus, sr_m, SR, N)              # gentle 6.7 % stretch 16.86 -> 18.00 s
mus = fade(mus, 0.6, 1.3)
mus = mus - mus.mean(axis=0, keepdims=True)
mus_peak0 = np.abs(mus).max()
mus = mus * (10 ** (-12.0 / 20.0) / mus_peak0)       # peak -12 dBFS
# bed automation: gentle in S01, duck under the pour, return in S03, fade to silence at 18 s
bed_env = envelope(N, [(0.0, 0.0), (0.5, 0.55), (1.4, 1.0), (4.6, 1.0), (5.0, 0.62), (5.7, 0.56),
                       (11.4, 0.56), (12.0, 0.92), (13.0, 1.0), (16.6, 1.0), (18.0, 0.0)])
mus_bed = mus * bed_env[:, None]

# ---------------- 1b. original soft pad layer (fills the tail of the bed, glues the mix) ----------------
def make_pad():
    t = np.arange(N) / SR
    chords = [
        (0.0, 4.8, [146.83, 185.00, 220.00, 277.18, 329.63]),      # D3 F#3 A3 C#4 E4  (Dmaj9)
        (4.4, 5.0, [123.47, 146.83, 185.00, 220.00, 277.18]),      # B2 D3 F#3 A3 C#4 (Bm9)
        (8.9, 5.0, [98.00, 123.47, 146.83, 185.00, 220.00]),       # G2 B2 D3 F#3 A3  (Gmaj9)
        (13.4, 4.6, [110.00, 138.59, 164.81, 207.65, 246.94]),     # A2 C#3 E3 G#3 B3 (Amaj9)
    ]
    L = np.zeros(N)
    R = np.zeros(N)
    rng2 = np.random.default_rng(39)
    for (st, du, freqs) in chords:
        i0 = int(st * SR); i1 = min(N, int((st + du) * SR))
        tt = np.arange(i1 - i0) / SR
        dur = du
        att = 1.5 if st > 0 else 0.9
        rel = 1.9
        env = np.clip(tt / att, 0, 1) ** 1.5 * np.clip((dur - tt) / rel, 0, 1) ** 1.4
        for k, f in enumerate(freqs):
            w = 1.0 / (1.0 + 0.35 * k)
            lfo = 1.0 + 0.10 * np.sin(2 * np.pi * (0.07 + 0.013 * k) * tt + rng2.random() * 6.28)
            for det, out in ((-0.0009, L), (0.0009, R)):
                ph = rng2.random() * 6.28
                s = (np.sin(2 * np.pi * f * (1 + det) * tt + ph)
                     + 0.26 * np.sin(2 * np.pi * 2 * f * (1 + det) * tt + 1.7 * ph)
                     + 0.09 * np.sin(2 * np.pi * 3 * f * (1 + det) * tt + 2.9 * ph))
                out[i0:i1] += w * env * lfo * s
    pad = np.stack([L, R], axis=1)
    pad = pad - pad.mean(axis=0, keepdims=True)
    pad = fade(pad, 1.0, 2.2)
    pad = pad * (10 ** (-36.0 / 20.0) / rms(pad))         # quiet glue bed, RMS -36 dBFS
    return pad


pad_bed = make_pad()

# ---------------- 2. S02 water foley (already 48 kHz 24-bit, silent lead-in) ----------------
wat, sr_w = read_wav(os.path.join(AUD, "s02_water_foley_7s_v1.wav"))
assert sr_w == SR, sr_w
start = int(round(5.0 * SR))
water_bus = np.zeros((N, 2))
n_ins = min(len(wat), N - start)
water_bus[start:start + n_ins] += wat[:n_ins]

# ---------------- 3. S03 cap foley ----------------
lid, sr_l = read_wav(os.path.join(AUD, "source", "s03_lid_ai_raw.wav"))
lid = resample_linear(lid, sr_l, SR)
lid = fade(lid, 0.03, 0.35)
lid = lid * (10 ** (-2.5 / 20.0) / np.abs(lid).max())     # peak -2.5 dBFS
LID_START = 12.12                                          # seat thunk 12.97 s, click 16.02 s
lid_bus = np.zeros((N, 2))
i0 = int(round(LID_START * SR))
n_l = min(len(lid), N - i0)
lid_bus[i0:i0 + n_l] += lid[:n_l]
lid_bus = fade(lid_bus, 0.0, 0.15)

# ---------------- 4. very low room tone to glue ----------------
rng = np.random.default_rng(4661)
noise = rng.standard_normal((N, 2))
# smooth low-pass (moving average) to avoid hiss
k = 48
ker = np.hanning(k); ker /= ker.sum()
for c in range(2):
    noise[:, c] = np.convolve(noise[:, c], ker, mode="same")
noise = noise * (10 ** (-58.0 / 20.0) / rms(noise))
noise = fade(noise, 0.4, 0.8)

# ---------------- 5. mix + master ----------------
mix = mus_bed + pad_bed + water_bus + lid_bus + noise
peak = np.abs(mix).max()
target = 10 ** (-1.0 / 20.0)
pre_peak_db = db(peak)
if peak > target:
    mix *= target / peak
print("pre-master peak %.2f dBFS -> post %.2f dBFS" % (pre_peak_db, db(np.abs(mix).max())))

write_wav24(os.path.join(AUD, "WARMISLE_18s_mix_v1.wav"), mix)
write_wav24(os.path.join(AUD, "stems", "music_bed_18s.wav"), mus_bed)
write_wav24(os.path.join(AUD, "stems", "ambient_pad_18s.wav"), pad_bed)
water_stem = water_bus.copy(); write_wav24(os.path.join(AUD, "stems", "s02_water_foley_aligned.wav"), water_stem)
lid_stem = lid_bus.copy(); write_wav24(os.path.join(AUD, "stems", "s03_lid_foley_aligned.wav"), lid_stem)

print("\nSEGMENT RMS (mix):")
for a, b in ((0, 5), (5, 6.3), (6.3, 9.5), (9.5, 12), (12, 13), (13, 14), (14, 16.1), (16.1, 18)):
    seg = mix[int(a * SR):int(b * SR)]
    print("  %5.1f-%5.1f s  rms %6.1f dBFS  peak %6.1f dBFS" % (a, b, db(rms(seg)), db(np.abs(seg).max())))
