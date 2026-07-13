#!/usr/bin/env python3
"""Procedurally generate the Infinity Mega World enhanced block textures.

Produces seamless (tileable) 32x32 PNG overrides for a curated set of vanilla
blocks, plus the 128x128 mod icon. Deliberately avoids blocks whose vanilla
textures are animated (sea lantern, magma, prismarine, ...) so no .mcmeta
animation metadata is ever required.

Usage:  python3 scripts/generate_textures.py
Output: src/main/resources/assets/minecraft/textures/block/*.png
        src/main/resources/assets/infinitymegaworld/icon.png

Requires: Pillow  (pip install pillow)
"""

import math
import random
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
BLOCK_DIR = ROOT / "src/main/resources/assets/minecraft/textures/block"
ICON_PATH = ROOT / "src/main/resources/assets/infinitymegaworld/icon.png"

SIZE = 32  # 2x vanilla resolution: crisper without breaking the Minecraft look
SEED = 20260713


def value_noise(size, cell, rng):
    """Tileable value noise in [0, 1] with the given lattice cell size."""
    cells = max(1, size // cell)
    lattice = [[rng.random() for _ in range(cells)] for _ in range(cells)]

    def smooth(t):
        return t * t * (3 - 2 * t)

    grid = [[0.0] * size for _ in range(size)]
    for y in range(size):
        for x in range(size):
            gx, gy = x / cell, y / cell
            x0, y0 = int(gx) % cells, int(gy) % cells
            x1, y1 = (x0 + 1) % cells, (y0 + 1) % cells
            tx, ty = smooth(gx - int(gx)), smooth(gy - int(gy))
            a = lattice[y0][x0] * (1 - tx) + lattice[y0][x1] * tx
            b = lattice[y1][x0] * (1 - tx) + lattice[y1][x1] * tx
            grid[y][x] = a * (1 - ty) + b * ty
    return grid


def fbm(size, rng, octaves=((8, 0.55), (4, 0.30), (2, 0.15))):
    """Fractal noise: weighted sum of value-noise octaves, normalised to [0,1]."""
    layers = [(value_noise(size, cell, rng), w) for cell, w in octaves]
    total_w = sum(w for _, w in octaves)
    return [
        [sum(layer[y][x] * w for layer, w in layers) / total_w for x in range(size)]
        for y in range(size)
    ]


def clamp(v):
    return max(0, min(255, int(round(v))))


def shade(base, factor):
    return tuple(clamp(c * factor) for c in base)


def noisy_fill(name, base, variation=0.30, octaves=None, post=None):
    """Create a texture whose brightness follows fractal noise around `base`."""
    rng = random.Random(f"{SEED}:{name}")
    grid = fbm(SIZE, rng, octaves) if octaves else fbm(SIZE, rng)
    img = Image.new("RGB", (SIZE, SIZE))
    px = img.load()
    for y in range(SIZE):
        for x in range(SIZE):
            f = 1.0 + (grid[y][x] - 0.5) * 2 * variation
            px[x, y] = shade(base, f)
    if post:
        post(px, rng)
    return img


def speckle(px, rng, count, factor_range):
    for _ in range(count):
        x, y = rng.randrange(SIZE), rng.randrange(SIZE)
        lo, hi = factor_range
        f = rng.uniform(lo, hi)
        px[x, y] = shade(px[x, y], f)


def add_cracks(px, rng, cracks, darkness=0.55):
    """Random walk hairline cracks, wrapped so the texture stays tileable."""
    for _ in range(cracks):
        x, y = rng.randrange(SIZE), rng.randrange(SIZE)
        dx = rng.choice((-1, 1))
        for _ in range(rng.randint(6, 14)):
            px[x % SIZE, y % SIZE] = shade(px[x % SIZE, y % SIZE], darkness)
            x += dx if rng.random() < 0.7 else 0
            y += rng.choice((0, 1))


def make_stone():
    def post(px, rng):
        speckle(px, rng, 90, (0.82, 0.92))
        speckle(px, rng, 40, (1.08, 1.18))
        add_cracks(px, rng, 3)
    return noisy_fill("stone", (126, 126, 126), 0.16, post=post)


def make_deepslate():
    def post(px, rng):
        speckle(px, rng, 70, (0.80, 0.90))
        add_cracks(px, rng, 4, 0.6)
    return noisy_fill("deepslate", (80, 80, 84), 0.18, post=post)


def make_cobblestone():
    rng = random.Random(f"{SEED}:cobble")
    img = make_stone().copy()
    px = img.load()
    # Carve mortar lines around irregular "stones" via low-frequency noise edges.
    coarse = value_noise(SIZE, 8, rng)
    for y in range(SIZE):
        for x in range(SIZE):
            here = coarse[y][x]
            right = coarse[y][(x + 1) % SIZE]
            down = coarse[(y + 1) % SIZE][x]
            if abs(here - right) > 0.045 or abs(here - down) > 0.045:
                px[x, y] = shade(px[x, y], 0.62)
    return img


def make_dirt():
    def post(px, rng):
        speckle(px, rng, 110, (0.78, 0.90))   # dark clods
        speckle(px, rng, 45, (1.10, 1.22))    # dry flecks
        for _ in range(10):                    # tiny pebbles
            x, y = rng.randrange(SIZE), rng.randrange(SIZE)
            px[x, y] = (128, 118, 108)
    return noisy_fill("dirt", (134, 96, 67), 0.22, post=post)


def make_grass_top():
    # Vanilla grass_block_top is grayscale; the game multiplies in biome color.
    def post(px, rng):
        speckle(px, rng, 120, (0.85, 0.95))
        speckle(px, rng, 60, (1.05, 1.15))
    img = noisy_fill("grass_top", (168, 168, 168), 0.18, post=post)
    return img.convert("L").convert("RGB")


def make_grass_side():
    img = make_dirt().copy()
    px = img.load()
    rng = random.Random(f"{SEED}:grass_side")
    rim = value_noise(SIZE, 4, rng)
    for x in range(SIZE):
        depth = 4 + int(rim[0][x] * 5)  # ragged grass rim, 4-8 px deep
        for y in range(depth):
            g = 150 + int(rim[y][x] * 40)
            px[x, y] = (clamp(g * 0.55), clamp(g * 0.72), clamp(g * 0.38))
    return img


def make_sand():
    def post(px, rng):
        speckle(px, rng, 80, (0.90, 0.96))
        speckle(px, rng, 80, (1.04, 1.10))
    return noisy_fill("sand", (219, 207, 163), 0.10,
                      octaves=((4, 0.5), (2, 0.5)), post=post)


def make_gravel():
    def post(px, rng):
        for _ in range(70):  # 2px pebbles in mixed grays
            x, y = rng.randrange(SIZE), rng.randrange(SIZE)
            f = rng.uniform(0.7, 1.3)
            for ox, oy in ((0, 0), (1, 0), (0, 1), (1, 1)):
                px[(x + ox) % SIZE, (y + oy) % SIZE] = shade((127, 124, 122), f)
    return noisy_fill("gravel", (127, 124, 122), 0.20, post=post)


def make_planks():
    rng = random.Random(f"{SEED}:planks")
    img = Image.new("RGB", (SIZE, SIZE))
    px = img.load()
    grain = fbm(SIZE, rng, ((8, 0.6), (2, 0.4)))
    plank_h = SIZE // 4
    for y in range(SIZE):
        plank = y // plank_h
        row_seam = y % plank_h == 0
        for x in range(SIZE):
            f = 1.0 + (grain[y][(x + plank * 7) % SIZE] - 0.5) * 0.35
            c = shade((162, 130, 78), f)
            if row_seam:
                c = shade(c, 0.55)
            px[x, y] = c
    for plank in range(4):  # one vertical butt-joint per plank row
        jx = (plank * 9 + 5) % SIZE
        for y in range(plank * plank_h, (plank + 1) * plank_h):
            px[jx, y] = shade(px[jx, y], 0.6)
    return img


def make_log():
    rng = random.Random(f"{SEED}:log")
    img = Image.new("RGB", (SIZE, SIZE))
    px = img.load()
    bark = fbm(SIZE, rng, ((4, 0.5), (2, 0.5)))
    for y in range(SIZE):
        for x in range(SIZE):
            ridge = 0.85 + 0.3 * abs(math.sin(x * math.pi / 4 + bark[y][x] * 2))
            f = ridge * (1.0 + (bark[y][x] - 0.5) * 0.3)
            px[x, y] = shade((109, 85, 50), f)
    return img


def make_log_top():
    rng = random.Random(f"{SEED}:log_top")
    img = Image.new("RGB", (SIZE, SIZE))
    px = img.load()
    wobble = value_noise(SIZE, 8, rng)
    cx = cy = (SIZE - 1) / 2
    for y in range(SIZE):
        for x in range(SIZE):
            r = math.hypot(x - cx, y - cy) + wobble[y][x] * 2.2
            ring = 0.9 + 0.25 * math.sin(r * 1.9)
            base = (109, 85, 50) if max(abs(x - cx), abs(y - cy)) > SIZE * 0.42 \
                else (177, 144, 86)
            px[x, y] = shade(base, ring)
    return img


def make_netherrack():
    def post(px, rng):
        speckle(px, rng, 100, (0.70, 0.85))
        speckle(px, rng, 50, (1.15, 1.35))
    return noisy_fill("netherrack", (100, 40, 40), 0.28, post=post)


def make_end_stone():
    def post(px, rng):
        speckle(px, rng, 60, (0.88, 0.94))
        add_cracks(px, rng, 2, 0.8)
    return noisy_fill("end_stone", (221, 224, 165), 0.10, post=post)


def make_glowstone():
    rng = random.Random(f"{SEED}:glowstone")
    img = Image.new("RGB", (SIZE, SIZE))
    px = img.load()
    glow = fbm(SIZE, rng, ((8, 0.5), (4, 0.5)))
    for y in range(SIZE):
        for x in range(SIZE):
            g = glow[y][x]
            if g > 0.62:
                px[x, y] = (255, 236, clamp(140 + g * 80))   # bright pockets
            elif g > 0.45:
                px[x, y] = (212, 168, 92)
            else:
                px[x, y] = shade((132, 96, 58), 0.8 + g * 0.4)
    return img


TEXTURES = {
    "stone": make_stone,
    "deepslate": make_deepslate,
    "cobblestone": make_cobblestone,
    "dirt": make_dirt,
    "grass_block_top": make_grass_top,
    "grass_block_side": make_grass_side,
    "sand": make_sand,
    "gravel": make_gravel,
    "oak_planks": make_planks,
    "oak_log": make_log,
    "oak_log_top": make_log_top,
    "netherrack": make_netherrack,
    "end_stone": make_end_stone,
    "glowstone": make_glowstone,
}


def make_icon():
    size = 128
    img = Image.new("RGB", (size, size))
    px = img.load()
    for y in range(size):
        for x in range(size):
            # Deep-space gradient with a warm cinematic sun on the horizon line.
            t = y / size
            r = 18 + t * 30
            g = 22 + t * 34
            b = 48 + t * 60
            d = math.hypot(x - size * 0.5, y - size * 0.62)
            if d < 30:
                w = (30 - d) / 30
                r += 220 * w
                g += 170 * w
                b += 90 * w
            px[x, y] = (clamp(r), clamp(g), clamp(b))
    # Letterbox bars: the "cinematic" signature.
    for y in list(range(0, 14)) + list(range(size - 14, size)):
        for x in range(size):
            px[x, y] = (8, 8, 10)
    return img


def main():
    BLOCK_DIR.mkdir(parents=True, exist_ok=True)
    for name, builder in sorted(TEXTURES.items()):
        out = BLOCK_DIR / f"{name}.png"
        builder().save(out, optimize=True)
        print(f"wrote {out.relative_to(ROOT)}")
    ICON_PATH.parent.mkdir(parents=True, exist_ok=True)
    make_icon().save(ICON_PATH, optimize=True)
    print(f"wrote {ICON_PATH.relative_to(ROOT)}")
    print(f"\n{len(TEXTURES)} block textures + icon generated successfully.")


if __name__ == "__main__":
    main()
