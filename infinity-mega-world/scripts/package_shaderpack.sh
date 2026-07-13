#!/usr/bin/env bash
# Package the cinematic shader pack into a distributable zip.
# The zip drops straight into .minecraft/shaderpacks/ (Iris or OptiFine).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DIST="$ROOT/dist"
NAME="InfinityMegaWorld-Cinematic"

mkdir -p "$DIST"
rm -f "$DIST/$NAME.zip"

(cd "$ROOT/shaderpack/$NAME" && zip -r -X "$DIST/$NAME.zip" . -x '.*')

echo
echo "Shader pack written to dist/$NAME.zip"
echo "Install: copy it into your .minecraft/shaderpacks/ folder, then select"
echo "it in Options > Video Settings > Shader Packs (Iris or OptiFine)."
