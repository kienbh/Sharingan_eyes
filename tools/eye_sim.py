#!/usr/bin/env python3
"""Preview the eyes on your PC, pixel-for-pixel like the ESP32 firmware.

Reads the same tables the firmware uses (src/eyes/*.h) and runs the same
drawEye() maths, so you can check a new iris before flashing it.

    pip install pillow numpy
    python tools/eye_sim.py --style sasuke --out eyes.png            # one frame, both eyes
    python tools/eye_sim.py --style all --gif demo.gif --seconds 6   # animated GIF
    python tools/eye_sim.py --list

Styles: human, tomoe, kamui, sasuke, rinnegan (or any iris_<name>.h in src/eyes/).
"""
from __future__ import annotations

import argparse
import math
import random
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
EYES = ROOT / "src" / "eyes"
SCREEN = 240
SCLERA = 375
IRIS_W = 150
MAP_W, MAP_H = 256, 64
STYLES = {  # name -> (header, array, scaleMin, scaleMax)  - same table as irisStyles[] in main.cpp
    "human": ("defaultEye.h", "iris", 180, 280),
    "tomoe": ("iris_tomoe.h", "iris_tomoe", 121, 121),
    "kamui": ("iris_kamui.h", "iris_kamui", 121, 121),
    "sasuke": ("iris_sasuke.h", "iris_sasuke", 121, 121),
    "rinnegan": ("iris_rinnegan.h", "iris_rinnegan", 121, 121),
}

_cache: dict[str, str] = {}


def _array(header: str, name: str, nth: int = 0) -> np.ndarray:
    """Return the numbers of the nth C array called `name` in a header."""
    text = _cache.setdefault(header, (EYES / header).read_text())
    hits = list(re.finditer(r"\b" + re.escape(name) + r"\s*\[[^\]]*\]\s*=\s*\{", text))
    body = text[hits[nth].end(): text.index("};", hits[nth].end())]
    return np.array([int(v, 0) for v in re.findall(r"0x[0-9A-Fa-f]+|\d+", body)], dtype=np.uint32)


def rgb565(a: np.ndarray) -> np.ndarray:
    r = ((a >> 11) & 0x1F) * 255 // 31
    g = ((a >> 5) & 0x3F) * 255 // 63
    b = (a & 0x1F) * 255 // 31
    return np.stack([r, g, b], -1).astype(np.uint8)


class Eye:
    def __init__(self):
        self.sclera = _array("defaultEye.h", "sclera").reshape(SCLERA, SCLERA)
        self.polar = _array("defaultEye.h", "polar").reshape(IRIS_W, IRIS_W)
        # the asymmetrical lids are the second upper/lower pair in defaultEye.h
        self.upper = _array("defaultEye.h", "upper", 1).reshape(SCREEN, SCREEN)
        self.lower = _array("defaultEye.h", "lower", 1).reshape(SCREEN, SCREEN)
        self.iris: dict[str, np.ndarray] = {}

    def iris_map(self, style: str) -> np.ndarray:
        if style not in self.iris:
            header, arr, *_ = STYLES[style]
            self.iris[style] = _array(header, arr).reshape(MAP_H, MAP_W)
        return self.iris[style]

    def draw(self, e: int, style: str, iscale: int, sx: int, sy: int, ut: int, lt: int) -> np.ndarray:
        """Vectorised drawEye() from src/main.cpp. Returns a 240x240x3 image."""
        ys, xs = np.mgrid[0:SCREEN, 0:SCREEN]
        lid_x = xs if e else SCREEN - 1 - xs                  # lids are mirrored on eye 0
        lidded = (self.lower[ys, lid_x] <= lt) | (self.upper[ys, lid_x] <= ut)
        scl = self.sclera[sy + ys, sx + xs]
        ix = sx - (SCLERA - IRIS_W) // 2 + xs
        iy = sy - (SCLERA - IRIS_W) // 2 + ys
        inside = (ix >= 0) & (ix < IRIS_W) & (iy >= 0) & (iy < IRIS_W)
        p = np.zeros_like(scl)
        p[inside] = self.polar[iy[inside], ix[inside]]
        d = (iscale * (p & 0x7F)) // 240
        a = (MAP_W * (p >> 7)) // 512
        in_iris = inside & (d < MAP_H)
        out = scl.copy()
        im = self.iris_map(style)
        out[in_iris] = im[d[in_iris], np.clip(a[in_iris], 0, MAP_W - 1)]
        out[lidded] = 0
        return rgb565(out)


class Motion:
    """Saccades, blinks and lid tracking, like frame() in main.cpp (time in seconds)."""

    def __init__(self, seed: int = 1):
        self.rng = random.Random(seed)
        self.old = self.new = (512, 512)
        self.move_start, self.move_dur, self.moving = 0.0, 1.0, False
        self.next_blink, self.blink_start, self.blink_dur = 1.2, -9.0, 0.06
        self.move_dur = 0.6
        self.uth = SCREEN

    def pos(self, t: float):
        dt = t - self.move_start
        if self.moving:
            if dt >= self.move_dur:
                self.moving, self.old = False, self.new
                self.move_start, self.move_dur = t, self.rng.uniform(0.0, 3.0)
                return self.old
            k = dt / self.move_dur
            k = 3 * k * k - 2 * k ** 3                         # ease in/out
            return tuple(int(o + (n - o) * k) for o, n in zip(self.old, self.new))
        if dt > self.move_dur:
            while True:
                nx, ny = self.rng.randrange(1024), self.rng.randrange(1024)
                if (2 * nx - 1023) ** 2 + (2 * ny - 1023) ** 2 <= 1023 ** 2:
                    break
            self.new, self.move_start, self.move_dur, self.moving = (nx, ny), t, self.rng.uniform(0.072, 0.144), True
        return self.old

    def blink(self, t: float) -> float:
        """0 = open, 1 = closed."""
        if t >= self.next_blink:
            self.blink_start, self.blink_dur = t, self.rng.uniform(0.036, 0.072)
            self.next_blink = t + self.blink_dur * 3 + self.rng.uniform(0, 4)
        s = t - self.blink_start
        if s < self.blink_dur:
            return s / self.blink_dur
        if s < 3 * self.blink_dur:
            return 1 - (s - self.blink_dur) / (2 * self.blink_dur)
        return 0.0


def frame(eye: Eye, mot: Motion, t: float, style: str, gap: int = 40) -> Image.Image:
    ex, ey = mot.pos(t)
    ex, ey = ex * (SCLERA - SCREEN) // 1023, ey * (SCLERA - SCREEN) // 1023
    sx, sy = SCLERA // 2 - ex // 2, SCLERA // 2 - (ey + IRIS_W // 4)
    n = 0 if sy < 0 else (int(eye.upper[sy, sx]) + int(eye.upper[sy, SCREEN - 1 - sx])) // 2
    mot.uth = (mot.uth * 3 + n) // 4
    ut, lt = mot.uth, 254 - mot.uth
    b = mot.blink(t)
    s = int(256 - 255 * b)
    ut = (ut * s + 254 * (257 - s)) // 256
    lt = (lt * s + 254 * (257 - s)) // 256
    _, _, smin, smax = STYLES[style]
    iscale = smin if smin == smax else int(smin + (smax - smin) * (0.5 + 0.5 * math.sin(t * 0.7)))
    canvas = Image.new("RGB", (2 * SCREEN + gap + 40, SCREEN + 40), (14, 16, 15))
    mask = Image.new("L", (SCREEN, SCREEN), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, SCREEN - 1, SCREEN - 1], fill=255)   # round GC9A01
    for e in (0, 1):
        x = max(0, min(SCLERA - SCREEN, ex + (4 if e else -4)))
        img = Image.fromarray(eye.draw(e, style, iscale, x, ey, ut, lt))
        canvas.paste(img, (20 + e * (SCREEN + gap), 20), mask)
    return canvas


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--style", default="sasuke", help="human|tomoe|kamui|sasuke|rinnegan|all")
    ap.add_argument("--out", help="save one frame as PNG")
    ap.add_argument("--gif", help="save an animation")
    ap.add_argument("--seconds", type=float, default=5)
    ap.add_argument("--fps", type=int, default=15)
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    for h in sorted(EYES.glob("iris_*.h")):
        n = h.stem[5:]
        STYLES.setdefault(n, (h.name, h.stem, 121, 121))
    if a.list:
        print("\n".join(STYLES))
        return
    eye, mot = Eye(), Motion()
    styles = list(STYLES) if a.style == "all" else [a.style]
    if a.out:
        for i in range(40):                      # let the eyelid filter settle, eyes centred
            frame(eye, mot, i / 100, styles[0])
        frame(eye, mot, 0.4, styles[0]).save(a.out)
    if a.gif:
        n = int(a.seconds * a.fps)
        frames = [frame(eye, mot, i / a.fps, styles[min(len(styles) - 1, i * len(styles) // n)]) for i in range(n)]
        frames[0].save(a.gif, save_all=True, append_images=frames[1:], duration=1000 // a.fps, loop=0, optimize=True)
    if not (a.out or a.gif):
        ap.print_help()


if __name__ == "__main__":
    main()
