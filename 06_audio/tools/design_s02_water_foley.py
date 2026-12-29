# -*- coding: utf-8 -*-
"""design_s02_water_foley.py — build the S02 pour foley (5.0–12.0 s = 7.0 s, 168 f @24fps).

Base: AI-generated pour-foley draft `sfx_ai_v1.wav` (44.1 kHz stereo, 7.0 s) made for this shot with
Doubao text_to_audio_plus; no third-party recordings.
Polish (all deterministic, numpy only):
  1) 44.1 -> 48 kHz FFT resample (length/pitch unchanged, exactly 7.000 s)
  2) DC removal + 55 Hz zero-phase high-pass (rumble only)
  3) level automation: +11 dB overall, -6 dB opening steam hiss (0–0.95 s), -12.5 dB first-impact
     duck (1.145–1.40 s), -6 dB final drops (4.55–6.30 s)
  4) rising-brightness STFT EQ across the pour (1.15 → 4.15 s, 0→1 smoothstep, relaxed after lift):
     low shelf (<~400 Hz) 0 → -14 dB, high shelf (>~2 kHz) 0 → +16 dB — low thump softens while
     sparkle/brightness rises as the cup fills
  5) added detail layers synced to the fill:
       • 742 tiny bubble pops (freq 2.1–7.6 kHz, decay 4–13 ms, rate 45 → 355 /s, random stereo pan),
         scaled to main pour RMS -3 dB around 3.7–4.3 s
       • broad air-column/cavity resonance sweep 480 → 1250 Hz (noise band, Q=2, grows with fill,
         fades 4.55–4.85 s), -8 dB relative to main pour tail
  6) 2 ms look-ahead / 70 ms release linked-stereo peak limiter (ceiling -3.3 dBFS), 8 ms fade-in,
     40 ms fade-out; 24-bit / 48 kHz stereo WAV
Exports (package layout):
  06_audio/s02_water_foley_7s_v1.wav  (full S02, 7.000 s)
  06_audio/reference/lookdev_audio_3s_v05.wav   (0–3 s historical look-dev cut)
"""
import os
import wave
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AUD = os.path.join(ROOT, "06_audio")
SRC = os.path.join(AUD, "source", "sfx_ai_v1.wav")
OUT_7S = os.path.join(AUD, "s02_water_foley_7s_v1.wav")
OUT_3S = os.path.join(AUD, "reference", "lookdev_audio_3s_v05.wav")
SR_OUT = 48000
DUR = 7.0


def read_wav(path):
    w = wave.open(path, "rb")
    sr, ch, n, sw = w.getframerate(), w.getnchannels(), w.getnframes(), w.getsampwidth()
    raw = w.readframes(n)
    w.close()
    assert sw == 2, "expect 16-bit source"
    x = np.frombuffer(raw, dtype="<i2").astype(np.float64).reshape(-1, ch) / 32768.0
    return sr, x


def fft_resample(x, sr_in, sr_out):
    n_in, ch = x.shape
    n_out = int(round(n_in * sr_out / sr_in))
    X = np.fft.rfft(x, axis=0)
    Y = np.zeros((n_out // 2 + 1, ch), dtype=np.complex128)
    m = min(len(Y), len(X))
    Y[:m] = X[:m]
    return np.fft.irfft(Y, n=n_out, axis=0) * (n_out / n_in)


def highpass_fft(x, sr, fc=55.0, width=0.25):
    n = len(x)
    X = np.fft.rfft(x, axis=0)
    f = np.fft.rfftfreq(n, 1.0 / sr)
    lo, hi = fc * (1.0 - width), fc * (1.0 + width)
    mask = np.ones_like(f)
    mask[f <= lo] = 0.0
    mid = (f > lo) & (f < hi)
    mask[mid] = 0.5 - 0.5 * np.cos(np.pi * (f[mid] - lo) / (hi - lo))
    X *= mask[:, None]
    return np.fft.irfft(X, n=n, axis=0)


def smooth_window(t, t0, t1, edge=0.015):
    """Tukey-style 0..1 window on [t0,t1] with cosine edges of `edge` seconds."""
    w = np.zeros_like(t)
    w[(t >= t0) & (t <= t1)] = 1.0
    a = (t > t0) & (t < t0 + edge)
    w[a] = 0.5 - 0.5 * np.cos(np.pi * (t[a] - t0) / edge)
    b = (t > t1 - edge) & (t < t1)
    w[b] = 0.5 + 0.5 * np.cos(np.pi * (t[b] - (t1 - edge)) / edge)
    return w


def stft(x, n_fft=2048, hop=512):
    win = np.hanning(n_fft + 1)[:-1]
    pad = n_fft // 2
    xp = np.vstack([np.zeros((pad, x.shape[1])), x, np.zeros((pad, x.shape[1]))])
    nfr = 1 + (len(xp) - n_fft) // hop
    idx = np.arange(n_fft)[None, :] + hop * np.arange(nfr)[:, None]
    frames = xp[idx]
    S = np.fft.rfft(frames * win[None, :, None], axis=1)
    return S, win, nfr


def istft(S, win, n_fft, hop, length):
    nfr, _, ch = S.shape
    frames = np.fft.irfft(S, n=n_fft, axis=1) * win[None, :, None]
    total = (nfr - 1) * hop + n_fft
    out = np.zeros((total, ch))
    norm = np.zeros(total)
    w2 = win ** 2
    for i in range(nfr):
        s = i * hop
        out[s:s + n_fft] += frames[i]
        norm[s:s + n_fft] += w2
    norm[norm < 1e-6] = 1.0
    out /= norm[:, None]
    pad = n_fft // 2
    return out[pad:pad + length]


def rising_eq(x, sr=SR_OUT, low_db=-14.0, high_db=+16.0):
    """STFT shelf automation: low shelf fades down, high shelf comes up as the cup fills."""
    n_fft, hop = 2048, 512
    S, win, nfr = stft(x, n_fft, hop)
    f = np.fft.rfftfreq(n_fft, 1.0 / sr)
    t = (np.arange(nfr) * hop) / sr
    p = np.clip((t - 1.15) / (4.15 - 1.15), 0.0, 1.0)
    p = p * p * (3 - 2 * p)
    # after the kettle starts lifting (4.55 s), relax the extreme tilt toward 30 % so drops/tail stay natural
    relax = np.clip((t - 4.55) / 0.90, 0.0, 1.0)
    relax = relax * relax * (3 - 2 * relax)
    p = p * (1.0 - relax) + 0.30 * relax
    low_w = np.clip((np.log2(520.0) - np.log2(np.maximum(f, 40.0))) / 1.0, 0.0, 1.0)
    high_w = np.clip((np.log2(np.maximum(f, 20.0)) - np.log2(1700.0)) / np.log2(4200.0 / 1700.0), 0.0, 1.0)
    gdb = (low_db * p[:, None]) * low_w[None, :] + (high_db * p[:, None]) * high_w[None, :]
    S *= (10.0 ** (gdb[:, :, None] / 20.0))
    return istft(S, win, n_fft, hop, len(x))


def bubble_layer(n, sr=SR_OUT, seed=4661):
    """Dense fine-bubble fizz: decaying sine blips whose rate rises with the water level."""
    rng = np.random.default_rng(seed)
    out = np.zeros((n, 2))
    t = 0.95
    cnt = 0
    while t < 4.85:
        p = np.clip((t - 1.25) / (4.40 - 1.25), 0.0, 1.0)
        rate = 45.0 + 310.0 * (p ** 1.2)
        t += rng.exponential(1.0 / rate)
        if t >= 4.85:
            break
        liftfade = 1.0 if t < 4.45 else max(0.0, 1.0 - (t - 4.45) / 0.40)
        if liftfade <= 0:
            continue
        f = np.exp(rng.uniform(np.log(2100.0), np.log(7600.0)))
        tau = rng.uniform(0.004, 0.013)
        ln = int(min(0.10, 6.5 * tau) * sr)
        i0 = int(t * sr)
        if i0 + ln >= n:
            break
        tt = np.arange(ln) / sr
        env = np.exp(-tt / tau) * (1.0 - np.exp(-tt / 0.00025))
        amp = (rng.uniform(0.08, 1.0) ** 2.2) * (0.35 + 0.65 * p) * liftfade
        sig = amp * env * np.sin(2 * np.pi * f * tt + rng.uniform(0, 2 * np.pi))
        pan = rng.uniform(-0.55, 0.55)
        out[i0:i0 + ln, 0] += sig * np.cos((pan + 1) * np.pi / 4.0)
        out[i0:i0 + ln, 1] += sig * np.sin((pan + 1) * np.pi / 4.0)
        cnt += 1
    return out, cnt


def resonance_layer(n, sr=SR_OUT, seed=4662):
    """Broad air-column resonance sweeping 480 -> 1250 Hz as the water level rises."""
    rng = np.random.default_rng(seed)
    noise = rng.normal(0.0, 1.0, (n, 2))
    n_fft, hop = 2048, 512
    S, win, nfr = stft(noise, n_fft, hop)
    f = np.fft.rfftfreq(n_fft, 1.0 / sr)
    t = (np.arange(nfr) * hop) / sr
    p = np.clip((t - 1.25) / (4.45 - 1.25), 0.0, 1.0)
    p = p * p * (3 - 2 * p)
    fc = 480.0 * (1250.0 / 480.0) ** p
    bw = fc / 2.0
    G = np.exp(-0.5 * ((f[None, :] - fc[:, None]) / bw[:, None]) ** 2)
    env = np.zeros_like(t)
    for i, tt in enumerate(t):
        if 1.15 <= tt < 4.55:
            env[i] = 0.15 + 0.85 * np.clip((tt - 1.25) / (4.35 - 1.25), 0, 1) ** 1.3
        elif 4.55 <= tt <= 4.85:
            env[i] = max(0.0, 1.0 - (tt - 4.55) / 0.30)
    S *= (G * env[:, None])[:, :, None]
    return istft(S, win, n_fft, hop, n)


def limiter(x, sr, ceiling=0.68, look_ms=2.0, release_ms=70.0, block_ms=0.5):
    """Linked-stereo look-ahead peak limiter; leaves body untouched except short peaks."""
    block = max(1, int(round(block_ms * 1e-3 * sr)))
    nb = int(np.ceil(len(x) / block))
    pad = np.zeros((nb * block, x.shape[1]))
    pad[:len(x)] = x
    peaks = np.abs(pad.reshape(nb, block, x.shape[1])).max(axis=(1, 2))
    g_req = np.minimum(1.0, ceiling / np.maximum(peaks, 1e-9))
    la = max(1, int(np.ceil(look_ms / block_ms)))
    g_la = g_req.copy()
    for k in range(1, la):
        g_la[:-k] = np.minimum(g_la[:-k], g_req[k:])
    coef = np.exp(-block_ms * 1e-3 / (release_ms * 1e-3))
    g = np.ones(nb)
    prev = 1.0
    for i in range(nb):
        target = g_la[i]
        prev = target if target < prev else target + (prev - target) * coef
        g[i] = prev
    centers = (np.arange(nb) + 0.5) * block
    gs = np.interp(np.arange(len(x)), centers, g, left=g[0], right=g[-1])
    return pad[:len(x)] * gs[:, None]


def write_wav24(path, x, sr):
    y = np.clip(x, -1.0, 1.0)
    y = np.round(y * 8388607.0).astype("<i4")
    raw = y.view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    w = wave.open(path, "wb")
    w.setnchannels(x.shape[1])
    w.setsampwidth(3)
    w.setframerate(sr)
    w.writeframes(raw)
    w.close()


def main():
    sr, x = read_wav(SRC)
    print("source", sr, x.shape, "dur", len(x) / sr, "peak", np.abs(x).max())
    x = fft_resample(x, sr, SR_OUT)
    n = int(round(DUR * SR_OUT))
    if len(x) < n:
        x = np.vstack([x, np.zeros((n - len(x), x.shape[1]))])
    x = x[:n]
    x -= x.mean(axis=0, keepdims=True)
    x = highpass_fft(x, SR_OUT, fc=55.0)
    t = np.arange(n) / SR_OUT

    # --- regional gain automation (no sound before the pour starts: 0–0.98 s will be gated silent) ---
    gain_db = np.full(n, 11.0)
    gain_db -= 12.5 * smooth_window(t, 1.145, 1.40, edge=0.025)       # tame first impact
    gain_db -= 6.0 * smooth_window(t, 4.55, 6.30, edge=0.10)          # gentle final drops
    x *= (10.0 ** (gain_db / 20.0))[:, None]

    # --- rising brightness + bubbles + air-column resonance ---
    y = rising_eq(x, SR_OUT, low_db=-14.0, high_db=+16.0)
    i0, i1 = int(3.7 * SR_OUT), int(4.3 * SR_OUT)
    main_rms = np.sqrt((y[i0:i1] ** 2).mean())
    bub, cnt = bubble_layer(n, SR_OUT)
    bub_rms = np.sqrt((bub[i0:i1] ** 2).mean())
    bub *= (main_rms * (10 ** (-3.0 / 20.0))) / max(bub_rms, 1e-9)
    y += bub
    res = resonance_layer(n, SR_OUT)
    res_rms = np.sqrt((res[i0:i1] ** 2).mean())
    res *= (main_rms * (10 ** (-8.0 / 20.0))) / max(res_rms, 1e-9)
    y += res
    print("bubble pops:", cnt)

    # --- pre-roll gate: silence before the stream starts (removes kettle-handling clink / hiss) ---
    sil_end = int(1.25 * SR_OUT)        # 1.25 s: stream about to hit the cup bottom (impact at ~1.30 s)
    gate_fade = int(0.06 * SR_OUT)
    y[:sil_end] = 0.0
    ramp = 0.5 - 0.5 * np.cos(np.pi * np.arange(gate_fade) / gate_fade)
    y[sil_end:sil_end + gate_fade] *= ramp[:, None]

    # --- limiter + final trim + fades ---
    y = limiter(y, SR_OUT, ceiling=0.68, look_ms=2.0, release_ms=70.0)
    peak = np.abs(y).max()
    if peak > 0.708:
        y *= 0.708 / peak
    fi, fo = int(0.008 * SR_OUT), int(0.040 * SR_OUT)
    y[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    y[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]

    # --- diagnostics ---
    print("processed peak dBFS", round(float(20 * np.log10(np.abs(y).max())), 2))
    m = y.mean(axis=1)
    for tt in np.arange(0.0, 7.0, 0.5):
        seg = y[int(tt * SR_OUT):int(min(tt + 0.5, 7.0) * SR_OUT)]
        print("  %.1f-%.1f s stereoRMS %6.1f dB peak %6.1f dB" % (
            tt, tt + 0.5, 20 * np.log10(np.sqrt((seg ** 2).mean())), 20 * np.log10(np.abs(seg).max())))
    print("brightness trend (stereo RMS bands 80-400 / 400-2000 / 2000-8000 Hz, centroid):")
    for tt in np.arange(1.5, 4.6, 0.5):
        seg = m[int(tt * SR_OUT):int((tt + 0.5) * SR_OUT)]
        win = np.hanning(len(seg)); sp = np.abs(np.fft.rfft(seg * win)); S = sp ** 2
        f = np.fft.rfftfreq(len(seg), 1.0 / SR_OUT)
        def band(lo, hi):
            return 10 * np.log10(max(S[(f >= lo) & (f < hi)].sum(), 1e-12))
        cen = float((sp * f).sum() / max(sp.sum(), 1e-9))
        print("  %.1f-%.1f s low %5.1f mid %5.1f high %5.1f | high-low %5.1f cen %5.0f Hz" % (
            tt, tt + 0.5, band(80, 400), band(400, 2000), band(2000, 8000),
            band(2000, 8000) - band(80, 400), cen))

    write_wav24(OUT_7S, y, SR_OUT)
    print("wrote", OUT_7S, os.path.getsize(OUT_7S))
    n3 = int(3.0 * SR_OUT)
    y3 = y[:n3].copy()
    f3 = int(0.020 * SR_OUT)
    y3[-f3:] *= np.linspace(1.0, 0.0, f3)[:, None]
    write_wav24(OUT_3S, y3, SR_OUT)
    print("wrote", OUT_3S, os.path.getsize(OUT_3S))


if __name__ == "__main__":
    main()