# -*- coding: utf-8 -*-
"""inspect_wav.py — print format, peaks and 50 ms RMS envelope of a WAV file (host, stdlib+numpy)."""
import sys, wave, numpy as np

path = sys.argv[1]
win = float(sys.argv[2]) if len(sys.argv) > 2 else 0.05
with wave.open(path, "rb") as w:
    ch, sw, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
    raw = w.readframes(n)
print("ch=%d sampwidth=%d sr=%d frames=%d dur=%.3fs" % (ch, sw, sr, n, n / sr))
if sw == 2:
    a = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
elif sw == 3:
    b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
    v = (b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int8).astype(np.int32) << 16))
    a = v.astype(np.float64) / 8388608.0
else:
    a = np.frombuffer(raw, dtype="<i4").astype(np.float64) / 2147483648.0
a = a.reshape(-1, ch)
print("peak dBFS: %.2f  rms dBFS: %.2f" % (20 * np.log10(max(1e-12, np.abs(a).max())), 20 * np.log10(max(1e-12, np.sqrt((a ** 2).mean())))))
nw = int(sr * win)
for i in range(0, len(a), nw):
    seg = a[i:i + nw]
    rms = np.sqrt((seg ** 2).mean())
    db = 20 * np.log10(max(1e-9, rms))
    bar = "#" * int(max(0, min(60, (db + 60) * 1.0)))
    print("%6.2fs %6.1f dB %s" % (i / sr, db, bar))