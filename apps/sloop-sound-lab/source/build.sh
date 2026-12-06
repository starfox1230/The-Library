#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
src=$(realpath "${1:?Path to SLOOP source required}")
gen=${2:-$src/build/gen}
out=${3:-$here}
cd "$here"
CC=${CC:-clang}
mkdir -p "$gen"
for pair in tables:tables samples:samples drumkits:drumkits fm6_patches:fm6; do
    name=${pair#*:}; file="$gen/felucca_${name}.h"
    if [[ ! -e $file ]]; then (cd "$src" && python3 "tools/gen_${pair%:*}.py" "$file"); fi
done
flags=(--target=wasm32 -O2 -fwrapv -fno-strict-aliasing -ffreestanding)
shim="$src/tools/wasm_shim"
"$CC" "${flags[@]}" -fno-builtin -c "$shim/mem.c" -o "$out/audition_mem.o"
exports=(preview_init preview_note preview_panic preview_frames preview_rate preview_render audition_catalog_count audition_engine_name audition_preset_count audition_preset_name audition_bank audition_drum_count audition_drum_name audition_drum_style audition_lane_name audition_preset audition_drum audition_hit)
args=(); for fn in "${exports[@]}"; do args+=("-Wl,--export=$fn"); done
"$CC" "${flags[@]}" -nostdlib -w -I"$shim" -I"$gen" -I"$src/firmware/host" -I"$src/firmware/src" audition_bridge.c "$out/audition_mem.o" -Wl,--no-entry -Wl,--export-memory -Wl,--initial-memory=16777216 -Wl,-z,stack-size=131072 "${args[@]}" -o "$out/audition.wasm"
rm "$out/audition_mem.o"
