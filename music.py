#!/usr/bin/env python3
"""Light background bed for the Saadi ghazal narration.
Slow plucked arpeggios (santur-like) in D Shur flavour + soft pad,
gentle feedback-delay 'reverb'. 150 s, stereo 44.1 kHz WAV, fades in/out.
"""
import numpy as np
import wave, struct

SR = 44100
DUR = 150.0
N = int(SR * DUR)
rng = np.random.default_rng(7)

# D Shur-ish scale (D Eb F G A Bb C)
NOTE = {
    'D3': 146.83, 'F3': 174.61, 'G3': 196.00, 'A3': 220.00,
    'Bb3': 233.08, 'C4': 261.63, 'D4': 293.66, 'Eb4': 311.13,
    'F4': 349.23, 'G4': 392.00, 'A4': 440.00, 'Bb4': 466.16,
    'D5': 587.33, 'C5': 523.25, 'F5': 698.46,
}

out = np.zeros((N, 2), dtype=np.float64)

def pluck(freq, start, dur=2.8, gain=0.16, pan=0.0):
    """Karplus-ish pluck: bright attack, exponential decay, few harmonics."""
    i0 = int(start * SR)
    n = int(dur * SR)
    if i0 >= N:
        return
    n = min(n, N - i0)
    t = np.arange(n) / SR
    env = np.exp(-t * 2.2) * (1 - np.exp(-t * 90))
    sig = (np.sin(2 * np.pi * freq * t)
           + 0.5 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t * 3.5)
           + 0.22 * np.sin(2 * np.pi * freq * 3 * t) * np.exp(-t * 5.0)
           + 0.08 * np.sin(2 * np.pi * freq * 4.01 * t) * np.exp(-t * 7.0))
    sig = sig * env * gain
    l = np.cos((pan + 1) * np.pi / 4)
    r = np.sin((pan + 1) * np.pi / 4)
    out[i0:i0 + n, 0] += sig * l
    out[i0:i0 + n, 1] += sig * r

def pad(freqs, start, dur, gain=0.035):
    i0 = int(start * SR)
    n = int(dur * SR)
    if i0 >= N:
        return
    n = min(n, N - i0)
    t = np.arange(n) / SR
    env = np.minimum(1, np.minimum(t / 3.0, (dur - t) / 3.0))
    env = np.clip(env, 0, 1)
    sig = np.zeros(n)
    for f in freqs:
        sig += np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 0.07 * t + f))
    sig = sig / len(freqs) * env * gain
    out[i0:i0 + n, 0] += sig * 0.9
    out[i0:i0 + n, 1] += sig * 0.9

# Chord journey (each 15 s): Dm - Dm - Bb - F - Gm - Dm - Bb - F - Gm - Dm
chords = [
    (['D3', 'F3', 'A3'], ['D4', 'F4', 'A4', 'D5']),
    (['D3', 'F3', 'A3'], ['F4', 'A4', 'D5', 'C5']),
    (['Bb3', 'D4', 'F4'], ['Bb3', 'D4', 'F4', 'Bb4']),
    (['F3', 'A3', 'C4'], ['F4', 'A4', 'C5', 'F5']),
    (['G3', 'Bb3', 'D4'], ['G4', 'Bb4', 'D5', 'F4']),
    (['D3', 'F3', 'A3'], ['D4', 'F4', 'A4', 'D5']),
    (['Bb3', 'D4', 'F4'], ['F4', 'Bb4', 'D5', 'Bb3']),
    (['F3', 'A3', 'C4'], ['A4', 'C5', 'F5', 'F4']),
    (['G3', 'Bb3', 'D4'], ['Bb4', 'D5', 'G4', 'Eb4']),
    (['D3', 'F3', 'A3'], ['D4', 'F4', 'A4', 'D5']),
]

for ci, (bass, arp) in enumerate(chords):
    t0 = ci * 15.0
    pad([NOTE[b] for b in bass], t0, 15.5)
    pluck(NOTE[bass[0]] / 2 if bass[0] == 'D3' else NOTE[bass[0]], t0, 4.0, 0.10, -0.2)
    # sparse arpeggio: one pluck every ~1.9 s, gentle pattern up/down
    order = [0, 1, 2, 3, 2, 1, 2, 3]
    for k, idx in enumerate(order):
        tt = t0 + 0.6 + k * 1.85
        if tt > DUR - 4:
            break
        pluck(NOTE[arp[idx]], tt, 2.8, 0.13 if k % 2 == 0 else 0.10,
              pan=-0.35 + 0.7 * (idx / 3.0))

# Simple stereo feedback delay as 'reverb' (two taps + feedback)
def add_space(x, delay_s=0.27, fb=0.32, wet=0.30):
    d = int(delay_s * SR)
    y = x.copy()
    buf = np.zeros_like(x)
    buf[d:] = x[:-d]
    for _ in range(3):
        nb = np.zeros_like(x)
        nb[d:] = (buf[:-d] + y[:-d]) * fb * 0.5
        buf = nb
        y = y + buf * wet
    return y

out = add_space(out)

# Global fades: 2.5 s in, last 8 s out
t_all = np.arange(N) / SR
fade = np.minimum(1, t_all / 2.5) * np.minimum(1, np.clip((DUR - t_all) / 8.0, 0, 1))
out *= fade[:, None]

peak = np.max(np.abs(out))
out = out / peak * 0.55

pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
with wave.open('/home/hatch/workspace/poem-saadi/music-bed.wav', 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print('music bed written, peak-normalised, 150 s')
