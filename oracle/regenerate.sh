#!/bin/sh
# Rebuild every generated Blood file by asking biop-ai. Usage: BIOP_AI=/path/to/biop-ai oracle/regenerate.sh
set -eu
cd "$(dirname "$0")/.."
: "${BIOP_AI:?set BIOP_AI to a checkout of BioAGI-org/biop-ai}"
for script in oracle/*.py; do
    name=$(basename "$script" .py)
    case "$name" in *_data) out="$name.blood" ;; *) out="${name}_golden_tests.blood" ;; esac
    uv run --quiet --no-project --with-editable "$BIOP_AI" python "$script" > "$out.tmp"
    mv "$out.tmp" "$out"
    echo "wrote $out"
done
