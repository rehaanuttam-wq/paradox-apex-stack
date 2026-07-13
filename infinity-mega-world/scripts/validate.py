#!/usr/bin/env python3
"""Validate the Infinity Mega World mod + shader pack sources.

Checks (no Minecraft installation required):
  * every .json file parses and fabric.mod.json has the required keys
  * every texture is a real PNG, square, power-of-two, and >= 16px
  * grass_block_top is grayscale (it must be, for biome tinting to work)
  * shader pack has matching .vsh/.fsh pairs, #version headers, and balanced
    braces/parentheses in every GLSL file
  * no vanilla texture override targets an animated vanilla texture that
    would require .mcmeta frame metadata

Exit code 0 = all good, 1 = problems found.
"""

import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESOURCES = ROOT / "src/main/resources"
SHADERS = ROOT / "shaderpack/InfinityMegaWorld-Cinematic/shaders"

# Vanilla textures that are animated and therefore need .mcmeta if replaced.
ANIMATED_VANILLA = {
    "sea_lantern", "magma", "prismarine", "water_still", "water_flow",
    "lava_still", "lava_flow", "fire_0", "fire_1", "soul_fire_0",
    "soul_fire_1", "nether_portal", "stonecutter_saw", "campfire_fire",
    "campfire_log_lit", "soul_campfire_fire", "soul_campfire_log_lit",
    "seagrass", "tall_seagrass_top", "tall_seagrass_bottom", "kelp",
    "kelp_plant", "warped_stem", "crimson_stem", "blast_furnace_front_on",
    "smoker_front_on", "respawn_anchor_top", "command_block_front",
    "chain_command_block_front", "repeating_command_block_front",
}

errors = []
checked = 0


def err(msg):
    errors.append(msg)
    print(f"  ERROR: {msg}")


def ok(msg):
    global checked
    checked += 1
    print(f"  ok: {msg}")


def png_size(path):
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        return None
    w, h = struct.unpack(">II", data[16:24])
    return w, h


def check_json():
    print("\n== JSON files ==")
    for f in sorted(ROOT.rglob("*.json")):
        if ".gradle" in f.parts or "build" in f.parts:
            continue
        try:
            json.loads(f.read_text(encoding="utf-8").replace("${version}", "0.0.0"))
            ok(f.relative_to(ROOT))
        except json.JSONDecodeError as e:
            err(f"{f.relative_to(ROOT)}: {e}")

    fmj = RESOURCES / "fabric.mod.json"
    data = json.loads(fmj.read_text(encoding="utf-8").replace("${version}", "0.0.0"))
    for key in ("schemaVersion", "id", "version", "name", "entrypoints", "depends"):
        if key not in data:
            err(f"fabric.mod.json missing required key: {key}")
    if data.get("schemaVersion") != 1:
        err("fabric.mod.json schemaVersion must be 1")
    icon = data.get("icon")
    if icon and not (RESOURCES / icon).is_file():
        err(f"fabric.mod.json icon not found: {icon}")
    ok("fabric.mod.json structure")


def check_textures():
    print("\n== Textures ==")
    for f in sorted(RESOURCES.rglob("*.png")):
        size = png_size(f)
        rel = f.relative_to(ROOT)
        if size is None:
            err(f"{rel}: not a valid PNG")
            continue
        w, h = size
        if "textures" in f.parts:
            if w != h:
                err(f"{rel}: block texture must be square, got {w}x{h}")
            elif w < 16 or (w & (w - 1)) != 0:
                err(f"{rel}: size must be a power of two >= 16, got {w}")
            elif f.stem in ANIMATED_VANILLA and not f.with_suffix(".png.mcmeta").exists():
                err(f"{rel}: overrides an animated vanilla texture without .mcmeta")
            else:
                ok(f"{rel} ({w}x{h})")
        else:
            ok(f"{rel} ({w}x{h})")

    grass = RESOURCES / "assets/minecraft/textures/block/grass_block_top.png"
    if grass.exists():
        try:
            from PIL import Image
            data = Image.open(grass).convert("RGB").tobytes()
            if all(data[i] == data[i + 1] == data[i + 2] for i in range(0, len(data), 3)):
                ok("grass_block_top.png is grayscale (biome tint compatible)")
            else:
                err("grass_block_top.png must be grayscale for biome tinting")
        except ImportError:
            print("  skip: Pillow not installed, grayscale check skipped")


def check_shaders():
    print("\n== Shader pack ==")
    if not SHADERS.is_dir():
        err("shader pack directory missing")
        return
    if not (SHADERS / "shaders.properties").is_file():
        err("shaders.properties missing")
    else:
        ok("shaders.properties present")

    stems = {f.stem for f in SHADERS.glob("*.fsh")} | {f.stem for f in SHADERS.glob("*.vsh")}
    for stem in sorted(stems):
        for ext in (".vsh", ".fsh"):
            f = SHADERS / f"{stem}{ext}"
            if not f.is_file():
                err(f"{stem}{ext} missing (each program needs both stages)")
                continue
            text = f.read_text(encoding="utf-8")
            if not text.lstrip().startswith("#version"):
                err(f"{f.name}: first directive must be #version")
            elif text.count("{") != text.count("}"):
                err(f"{f.name}: unbalanced braces")
            elif text.count("(") != text.count(")"):
                err(f"{f.name}: unbalanced parentheses")
            elif "void main" not in text:
                err(f"{f.name}: missing main()")
            else:
                ok(f"shaders/{f.name}")


def main():
    print("Infinity Mega World — source validation")
    check_json()
    check_textures()
    check_shaders()
    print(f"\n{checked} checks passed, {len(errors)} error(s).")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
