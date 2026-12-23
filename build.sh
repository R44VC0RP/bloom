#!/bin/sh
# Build doom.wasm: Blood for size, then Binaryen. Needs Blood 0.0.19, wasm-ld, Binaryen, Node and brotli.
# To play, put the shareware doom1.wad (v1.9) beside index.html and run `bun serve.js`.
set -e
cd "$(dirname "$0")"
T=.toolchain
mkdir -p $T
[ -x $T/blood ] && BLOOD=${BLOOD:-$T/blood}
export BLOOD_WASM_LD=${BLOOD_WASM_LD:-/opt/homebrew/opt/lld@22/bin/wasm-ld} BLOOD_CPU=-mno-simd128
"${BLOOD:-blood}" build doom.tick --target wasm32-unknown-unknown --emit cdylib --opt z --symbols -o $T/raw.wasm
# Traps still trap, but no longer record which check failed.
wasm-dis --all-features $T/raw.wasm -o $T/raw.wat
node -e '
const fs = require("fs"), f = process.argv[1]
fs.writeFileSync(f, fs.readFileSync(f, "utf8").replace(/\n \(func \$__blood_trap_\w+((?: \(param [^)]*\))*)[\s\S]*?\n \)/g, (all, p) => all.split("\n")[1] + "\n  (unreachable)\n )").replace(/^/, "")
  .replace(/\n \(export "(?!memory|tick)[^\n]*/g, ""))
' $T/raw.wat
wasm-opt --all-features $OPTS --flatten --rereloop --converge -Oz --strip-debug --strip-producers --strip-target-features $T/raw.wat -o doom.wasm
# Tell index.html where the picture, sound and WAD live inside the state struct.
node -e '
const fs = require("fs"), size = { u32: 4, i32: 4, f32: 4, u16: 2, u8: 1 }, at = {}
for (const [, name, body] of fs.readFileSync("doom.blood", "utf8").matchAll(/@repr\(C\)\n(?:@derive\(Copy\)\n)?pub struct (\w+) \{([^}]*)\}/g)) {
  let o = 0
  for (const [, field, type, n = 1] of body.matchAll(/(\w+): \[?(\w+)(?:; (\d+))?/g)) {
    const align = { u8: 1, u16: 2 }[type] ?? 4
    at[field] = o = Math.ceil(o / align) * align
    o += size[type] * n
  }
  size[name] = Math.ceil(o / 4) * 4
}
const line = "const OUT=" + at.out + ",AUD=" + at.aud + ",WAD=" + at.wad + ",SIZE=" + size.G
fs.writeFileSync("index.html", fs.readFileSync("index.html", "utf8").replace(/const OUT=.*/, line))
'
echo "doom.wasm $(wc -c < doom.wasm) bytes, $(brotli -q 11 -c doom.wasm | wc -c) brotli"
