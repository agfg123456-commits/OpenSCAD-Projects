#!/usr/bin/env bash
# Export one STL per part and filament colour into stl/
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p stl
command -v openscad >/dev/null || { echo "openscad not found" >&2; exit 1; }

job() { # part name, then -D overrides
    local out="stl/$1.stl" log; shift
    # OpenSCAD fails on an empty part, i.e. a colour this part does not use
    if ! log=$(openscad -o "$out" "$@" number_line.scad 2>&1); then
        grep -q "top level object is empty" <<<"$log" || { echo "$log" >&2; return 1; }
    fi
}
export -f job

{
    names=(board1_0-10 board2_11-20 board3_21-30 board4_31-40 board5_41-50)
    for c in white green black red; do
        for b in 0 1 2 3 4; do
            echo "job ${names[$b]}_$c -D 'view=\"board\"' -D board=$b -D 'colour=\"$c\"'"
        done
        for t in frog car bunny ladybug apple; do
            echo "job token_${t}_$c -D 'view=\"token\"' -D 'token=\"$t\"' -D 'colour=\"$c\"'"
        done
    done
    echo "job peg_print_5 -D 'view=\"peg\"'"
} | tr '\n' '\0' | xargs -0 -P "$(nproc)" -I{} bash -c '{}'
