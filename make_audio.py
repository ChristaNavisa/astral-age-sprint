#!/usr/bin/env python3
"""Original synth-pad audio for 'Astral Age': four slow chords of detuned
sine voices with a soft shimmer and a breath of filtered noise. Nothing
sampled, nothing borrowed. Writes pad.wav (44.1 kHz, 16-bit mono)."""
import math
import wave

import numpy as np

SR = 44100
DUR = 55.8

# Am9 -> Fmaj7 -> Cmaj7 -> Gadd9, one chord per ~14 s
CHORDS = [
    [110.00, 130.81, 164.81, 196.00, 246.94],
    [87.31, 110.00, 130.81, 164.81, 220.00],
    [130.81, 164.81, 196.00, 246.94, 329.63],
    [98.00, 123.47, 146.83, 196.00, 220.00],
]


def chord_signal(freqs, start, end, total):
    t = np.arange(int(total * SR), dtype=np.float64) / SR
    sig = np.zeros_like(t)
    for f in freqs:
        for det in (-1.002, 1.0, 1.002):
            sig += np.sin(2 * np.pi * f * det * t)
    sig /= (len(freqs) * 3)
    # window: fade in/out 2.5 s around the chord span, overlapping neighbours
    win = np.zeros_like(t)
    a = max(0.0, start - 2.5)
    b = min(total, end + 2.5)
    i0, i1 = int(a * SR), int(b * SR)
    ramp = int(2.5 * SR)
    w = np.ones(i1 - i0)
    w[:ramp] = 0.5 - 0.5 * np.cos(np.pi * np.arange(ramp) / ramp)
    w[-ramp:] = 0.5 + 0.5 * np.cos(np.pi * np.arange(ramp) / ramp)
    win[i0:i1] = w
    return sig * win


def main():
    total = DUR
    t = np.arange(int(total * SR), dtype=np.float64) / SR
    mix = np.zeros_like(t)
    span = total / len(CHORDS)
    for i, freqs in enumerate(CHORDS):
        mix += chord_signal(freqs, i * span, (i + 1) * span, total) * 0.55
    # shimmer an octave up, slow tremolo
    shim = np.zeros_like(t)
    for f in (440.0, 554.37, 659.25):
        shim += np.sin(2 * np.pi * f * t)
    shim /= 3
    trem = 0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t)
    mix += shim * 0.10 * trem
    # breath of filtered noise
    rng = np.random.RandomState(7)
    noise = rng.normal(0, 1, len(t))
    k = np.ones(400) / 400
    noise = np.convolve(noise, k, mode="same")
    mix += noise * 0.05 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.05 * t))
    # gentle master fade in/out
    fade = int(1.5 * SR)
    env = np.ones_like(t)
    env[:fade] = 0.5 - 0.5 * np.cos(np.pi * np.arange(fade) / fade)
    env[-fade:] = 0.5 + 0.5 * np.cos(np.pi * np.arange(fade) / fade)
    mix *= env
    peak = np.max(np.abs(mix))
    mix = (mix / peak * 0.5 * 32767).astype(np.int16)
    with wave.open("pad.wav", "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(mix.tobytes())
    print("wrote pad.wav", len(mix) / SR, "s")


if __name__ == "__main__":
    main()
