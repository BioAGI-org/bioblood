#!/bin/sh
# Build the library for Python (build/libbio.so and bio.h), then the web page (build/bioblood.html).
# The page needs `wasm-ld`, from the package `lld`. Without it, use `cabi/build.sh python`.
set -eu
cd "$(dirname "$0")/.."
mkdir -p build
blood build cabi --emit cdylib --emit-header build/bio.h -o build/libbio.so
[ "${1:-}" = python ] && exit
blood build cabi --target wasm32-unknown-unknown --emit cdylib -o build/bio.wasm
python3 - <<'PYTHON'
import base64, pathlib
wasm = base64.b64encode(pathlib.Path("build/bio.wasm").read_bytes()).decode()
page = pathlib.Path("cabi/page.html").read_text().replace("WASM_BASE64", wasm)
pathlib.Path("build/bioblood.html").write_text(page)
PYTHON
echo "open build/bioblood.html in a browser"
