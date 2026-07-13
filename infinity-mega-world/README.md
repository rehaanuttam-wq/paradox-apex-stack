# Infinity Mega World — Cinematic Edition (Fabric Mod)

A cinematic visual overhaul for **Minecraft Java Edition**, delivered as a
**Fabric mod** instead of a plain resource pack — install the mod and the
enhanced visuals are simply *on*, no resource-pack selection required.
Gameplay is never changed: no new blocks, items, recipes or mechanics.

The project has two parts:

| Part | What it does | How it loads |
|------|--------------|--------------|
| `infinity-mega-world` mod (this folder) | Enhanced 32× block textures, applied automatically while the mod is installed | Fabric Loader |
| `InfinityMegaWorld-Cinematic` shader pack (`shaderpack/`) | Filmic ACES tonemapping, exposure/contrast/saturation grading, warm film tint, soft vignette — all adjustable in-game | Iris or OptiFine |

Shaders in Java Edition are loaded by a shader engine (Iris/OptiFine), not by
mods directly — that's why the cinematic pass ships as a companion shader pack
rather than being baked into the mod jar.

## Requirements

- Minecraft Java Edition **1.21.x** (built against 1.21.1)
- **Java 21**
- [Fabric Loader](https://fabricmc.net/use/) ≥ 0.16.0
- Optional, for the cinematic shaders: [Iris](https://modrinth.com/mod/iris) + [Sodium](https://modrinth.com/mod/sodium) (recommended) or OptiFine
- Fabric API is **not** required.

## Install

1. Install Fabric Loader for 1.21.1 with the official installer.
2. Drop the built `infinity-mega-world-<version>.jar` into `.minecraft/mods/`.
3. (Optional) Copy `dist/InfinityMegaWorld-Cinematic.zip` into
   `.minecraft/shaderpacks/`, then enable it in
   **Options → Video Settings → Shader Packs**. Exposure, saturation,
   contrast, vignette and film warmth are adjustable from the shader pack's
   settings screen.

## Build from source

```bash
cd infinity-mega-world
./gradlew build        # jar lands in build/libs/
```

The first build downloads Minecraft and the Fabric toolchain, so it needs
internet access and a few minutes.

Other useful commands:

```bash
python3 scripts/validate.py           # validate JSON, textures and shaders
python3 scripts/generate_textures.py  # regenerate the procedural textures (needs Pillow)
bash scripts/package_shaderpack.sh    # produce dist/InfinityMegaWorld-Cinematic.zip
./gradlew runClient                   # launch a dev client with the mod loaded
```

## Project layout

```
infinity-mega-world/
├── build.gradle / settings.gradle / gradle.properties   Fabric Loom build
├── src/main/java/com/infinitymegaworld/                 mod entrypoint
├── src/main/resources/
│   ├── fabric.mod.json                                  mod metadata
│   └── assets/
│       ├── infinitymegaworld/                           icon, lang
│       └── minecraft/textures/block/                    32x texture overrides
├── shaderpack/InfinityMegaWorld-Cinematic/              Iris/OptiFine shader pack
└── scripts/                                             generate / validate / package
```

## How it works

- **Textures:** everything under the mod's `assets/minecraft/` tree is loaded
  by Fabric's resource loader as an always-active resource layer, so the
  overrides apply the moment the game starts — no code, no pack.mcmeta, no
  "enable pack" step. Only statically-rendered vanilla textures are
  overridden (animated ones like sea lanterns are deliberately skipped so no
  frame metadata is needed), and `grass_block_top` stays grayscale so biome
  color tinting keeps working.
- **Shaders:** the pack defines only the `final` composite pass, so terrain,
  entities, water and weather all keep the engine's default rendering — that
  makes it compatible with essentially every GPU and other visual mods, while
  still delivering the filmic color grade.
- **Extending:** add a new generator function in
  `scripts/generate_textures.py`, run it, then re-run
  `scripts/validate.py` — it checks sizes, formats and the animated-texture
  pitfalls for you.

## Verification status

Checked automatically in CI-less environments via `scripts/validate.py`
(22 checks: JSON syntax, fabric.mod.json schema, PNG format/size/tiling
constraints, grayscale grass, shader structure). Java sources compile clean
under `javac -Werror -Xlint:all --release 21`. GLSL is written against the
GLSL 1.20 spec used by Iris/OptiFine core shaders; run it once in-game after
building, as shader engines are the only authoritative validators.

## License

MIT — see [LICENSE](LICENSE).
