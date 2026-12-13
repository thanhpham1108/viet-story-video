"""Đàn gảy, sáo và âm thanh hiện trường tổng hợp ở 48 kHz."""

from functools import lru_cache

import numpy as np
from scipy import signal as sig

S = 48000
pi = np.pi
tau = 2 * pi


def T(duration):
    return np.arange(round(duration * S), dtype="f") / S


def env(t, rise=0.021, release=0.18):
    return np.minimum(1, t / rise) * np.minimum(1, np.maximum(0, t[-1] - t) / release)


def noise(t, a, b, seed):
    x = sig.sosfilt(
        sig.butter(2, [a, b], fs=S, btype="bandpass", output="sos"),
        np.random.default_rng(seed).normal(size=len(t)),
    ).astype("f")
    return x / (0.00001 + np.std(x))


@lru_cache(118)
def note(kind, m):
    key = round(m * 100)
    f = 440 * 2 ** ((m - 69) / 12)
    if kind == "pluck":
        t = T(3.67)
        ph = tau * f * (t + 0.00008 * (1 - np.exp(-14 * t)) + 0.000049 * np.sin(31 * t))
        w = np.zeros_like(t)
        for j, partial in enumerate(
            [1, 2.002, 3.009, 4.035, 5.2] if m > 50 else [1, 2.001, 3.008, 4.009, 5.031]
        ):
            w += np.sin(ph * partial + 0.72 * j) * np.exp(-t * (1.2 + 0.32 * j)) / (1 + j) ** 1.7
        w += 0.044 * noise(t, 1004, 4146, key + 112) * np.exp(-t * 49)
        w *= env(t, 0.0055, 0.35)
    elif kind == "flute":
        t = T(2.52)
        ph = tau * f * (t + 0.00024 * (np.exp(-17 * t) - 1) + 0.000074 * np.sin(31 * t + 1.8))
        w = (
            (
                np.sin(ph)
                + 0.14 * np.sin(ph * 2.002)
                + 0.053 * np.sin(ph * 3)
                + 0.065 * noise(t, 780, 3500, key)
            )
            * env(t, 0.28, 0.73)
            * (0.82 + 0.074 * np.sin(6 * t))
        )
    elif kind == "bell":
        t = T(1.7)
        w = np.zeros_like(t)
        for j, k in enumerate([1, 2.69, 3.99, 4.9]):
            w += np.sin(tau * f * t * k + 0.5 * j) * np.exp(-t * (2.63 + 2.3 * j)) / (1 + j) ** 1.08
        w *= env(t, 0.003, 0.34)
    elif kind == "tick":
        t = T(0.24)
        w = (
            (
                0.46 * noise(t, 300, 1850, key)
                + 0.75 * np.sin(tau * f * t)
                + 0.27 * np.sin(tau * f * 1.9 * t)
            )
            * np.exp(-t * 33)
            * env(t, 0.002, 0.05)
        )
    elif kind == "pad":
        t = T(7.96)
        w = np.zeros_like(t)
        for j, ratio in enumerate([1, 1.501, 2.004, 3.006]):
            w += np.sin(tau * f * t * ratio + 0.064 * np.sin(t * 4.7) + 0.69 * j) / (j + 1) ** 1.17
        w *= env(t, 0.83, 1.53) * (0.78 + 0.16 * np.sin(t * 1.05))
    return w.astype("f")


@lru_cache(26)
def sfx(kind):
    if kind == "step":
        t = T(0.38)
        return (
            (noise(t, 79, 310, 11) + 0.4 * noise(t, 383, 1120, 113))
            * np.exp(-26 * t)
            * env(t, 0.008, 0.02)
        )
    if kind == "move":
        t = T(0.76)
        return (noise(t, 85, 496, 412) + 0.2 * noise(t, 610, 3000, 12)) * np.sin(pi * t / 0.76) ** 2
    if kind == "paper":
        t = T(0.43)
        return (
            noise(t, 430, 4820, 23112)
            * (0.61 + 0.27 * np.sin(t * 59) + 0.22 * np.sin(t * 141))
            * env(t, 0.051, 0.31)
        )
    if kind == "sonar":
        t = T(0.61)
        return np.sin(tau * (890 - 64 * t) * t) * env(t, 0.021, 0.21) * np.exp(-t * 5.87)
    if kind == "waves":
        t = T(6.67)
        return (
            (noise(t, 75, 382, 321) + 0.32 * noise(t, 410, 1956, 111))
            * (0.68 - 0.39 * np.cos(t * 1.8))
            * env(t, 0.91, 0.94)
        )
    if kind == "breeze":
        t = T(6.34)
        return (noise(t, 156, 661, 165) + 0.29 * noise(t, 701, 2950, 99)) * env(t, 0.77, 1.02)
    if kind == "horn":
        t = T(2.51)
        ph = tau * 132 * (t - 0.00065 * np.sin(2 * t))
        return (
            np.sin(ph) + 0.47 * np.sin(ph * 1.25) + 0.34 * np.sin(ph * 2) + 0.1 * np.sin(ph * 3)
        ) * env(t, 0.25, 0.71)
    if kind == "pencil":
        t = T(0.51)
        return noise(t, 1150, 4206, 3214) * (0.66 + 0.35 * np.sin(t * 33)) * env(t, 0.046, 0.16)
    if kind == "rain":
        t = T(5.34)
        return (noise(t, 420, 2000, 231) + 0.62 * noise(t, 1180, 6800, 771)) * env(t, 0.75, 0.86)
    if kind == "tap":
        t = T(0.28)
        return (
            (noise(t, 250, 1803, 411) + 0.33 * np.sin(tau * 422 * t))
            * env(t, 0.002, 0.02)
            * np.exp(-t * 31)
        )
    if kind == "bird":
        t = T(0.68)
        return (
            sig.chirp(t, 2210, 0.64, 3350, "quadratic")
            * np.maximum(0, np.sin(t * 29.28)) ** 2
            * env(t, 0.01, 0.26)
        )
    if kind == "gear":
        t = T(2.6)
        return (
            (noise(t, 92, 241, 3341) + 0.29 * noise(t, 331, 1225, 234))
            * (0.42 + 0.52 * np.cos(t * 39) ** 2)
            * env(t, 0.46, 0.71)
        )
    if kind == "bell":
        t = T(1.37)
        f = 616
        return (
            (
                np.sin(tau * f * t)
                + 0.37 * np.sin(tau * f * 1.591 * t)
                + 0.12 * np.sin(tau * f * 2.206 * t)
            )
            * np.exp(-3.3 * t)
            * env(t, 0.006, 0.25)
        )
    raise ValueError(kind)


# One tonal centre per chapter, recurring motifs with different registers and cadences.
THEME = [
    (0, [38, 34, 36, 38], [62, 69, 65, 64, 62, 57]),
    (0, [38, 43, 41, 36, 38, 45, 41, 43], [62, 65, 69, 72, 69, 65, 64, 62]),
    (0, [38, 36, 34, 33, 38, 41, 36, 38], [57, 60, 62, 65, 69, 67, 65, 62]),
    (0, [38, 41, 46, 36, 43, 38, 41, 36], [65, 69, 72, 74, 69, 65, 64, 62]),
    (-2, [38, 36, 41, 43, 38, 46, 45, 38], [62, 67, 69, 74, 72, 69, 67, 62]),
    (0, [43, 38, 41, 36, 38, 43, 46, 38], [62, 67, 69, 72, 74, 76, 74, 69]),
    (0, [38, 43, 45, 38, 47, 43, 50, 45], [69, 74, 76, 79, 81, 79, 76, 74]),
    (0, [38, 34, 41, 36, 38, 43, 45, 38], [62, 69, 65, 64, 62, 69, 72, 74]),
]

LEVEL = dict(
    step=0.023,
    pencil=0.011,
    paper=0.009,
    sonar=0.016,
    waves=0.0046,
    move=0.008,
    tap=0.017,
    horn=0.014,
    bird=0.005,
    bell=0.017,
    gear=0.0039,
    rain=0.0034,
    breeze=0.005,
)


def soundtrack(obj, shot, ed, voice, index, chapter):
    """Ducking theo câu nói, vị trí tiếng động tính theo giây trong cảnh."""
    n = len(voice)
    D = ed["seconds"]
    mix = np.zeros((n, 2), "f")
    tune, harmony, melody = THEME[chapter % len(THEME)]
    gen = np.random.default_rng(2266 + index)

    def put(at, x, level, pan=0.0, room=0.36):
        start = max(0, round(at * S))
        length = min(n - start, len(x))
        if length <= 0:
            return
        v = x[:length] * level
        mix[start : start + length, 0] += v * (1 - pan) ** 0.5
        mix[start : start + length, 1] += v * (1 + pan) ** 0.5
        if room:
            for sec, side, q in [
                (0.037, 0, 0.18),
                (0.058, 1, 0.15),
                (0.078, 0, 0.11),
                (0.126, 1, 0.075),
                (0.19, 0, 0.058),
            ]:
                k = start + round(sec * S)
                tail = min(n - k, length)
                if tail > 0:
                    mix[k : k + tail, side] += v[:tail] * (room * q)

    kind = shot["kind"]
    if obj["music"]:
        for i, at in enumerate(np.arange(0.002, D - 0.55, 5.42 + 0.12 * (chapter % 5))):
            root = harmony[(index + i) % len(harmony)] + tune
            put(at, note("pad", root), 0.0086, -0.28)
            put(at + 0.07, note("pluck", root + 12), 0.019, -0.24)
            put(at + 0.74, note("pluck", root + 19), 0.011, 0.31)
            if kind == "question" or (index + i) % 4 == 2:
                continue
            for u in range(int(gen.integers(2, 5))):
                m = melody[(index * 2 + i * 3 + u) % len(melody)] + tune
                flute = u == 1 and (index + i) % 3 == 0
                put(
                    at + 0.27 + u * 0.77,
                    note("flute" if flute else "pluck", m),
                    0.012 if flute else 0.017,
                    float(gen.uniform(-0.34, 0.34)),
                    0.69,
                )
        if kind in ("question", "credits"):
            put(0.12, note("bell", 69 + tune), 0.024, 0.22)
    if obj["effects"]:
        auto = {
            "village": [(0.27, "bird")] + [(0.35 + i * 0.63, "step") for i in range(4)],
            "river": [(0.01 + i * 5.3, "waves") for i in range(1 + int(D / 5.3))],
            "map": [(0.15, "move"), (0.9, "sonar")],
            "globe": [(0.25, "move"), (1.3, "sonar")],
            "book": [(0.35, "paper")],
            "photo": [(0.42, "paper")],
            "night": [(0.08, "breeze")],
            "study": [(0.39, "pencil"), (2.68, "pencil")],
        }
        for at, effect in shot.get("fx", auto.get(kind, [])):
            put(at, sfx(effect), LEVEL[effect], float(gen.uniform(-0.32, 0.32)))
    duck = np.ones((n + 479) // 480, "f") * 1.38
    for c in ed["lines"]:
        duck[max(0, round(c["a"] * 100) - 18) : round(c["b"] * 100) + 12] = 0.71
    duck = np.convolve(np.pad(duck, (27, 27), mode="edge"), np.hanning(55) / 27, mode="valid")
    mix *= np.repeat(duck, 480)[:n, None]
    fadein = min(round(0.38 * S), n // 2)
    fadeout = min(round((1.3 if kind == "credits" else 0.54) * S), n // 2)
    mix[:fadein] *= np.linspace(0, 1, fadein)[:, None]
    mix[-fadeout:] *= np.linspace(1, 0, fadeout)[:, None]
    put(0, voice, 1.0, 0.0, 0.046)
    return np.clip(mix, -0.98, 0.98)
