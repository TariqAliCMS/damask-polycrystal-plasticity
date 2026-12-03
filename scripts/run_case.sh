#!/bin/bash
set -e
if [ $# -ne 2 ]; then
  echo "usage: scripts/run_case.sh <64x64x32|128x128x64> <compression|tension|shear>"; exit 1
fi
: "${DAMASK_SPECTRAL:?set DAMASK_SPECTRAL to the DAMASK_spectral executable (DAMASK 2.0.3)}"
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
GRID=$1; MODE=$2
W="$REPO/runs/${GRID}_${MODE}"
mkdir -p "$W"
cp "$REPO/inputs/polycrystal_20grains_${GRID}.geom" "$W/"
cp "$REPO/inputs/${MODE}.load" "$W/"
cp "$REPO/inputs/material.config" "$W/"
cd "$W"
"$DAMASK_SPECTRAL" --geom "polycrystal_20grains_${GRID}.geom" --load "${MODE}.load" > run.log 2>&1
echo "$GRID $MODE: $(grep -c 'increment [0-9]* converged' run.log) increments converged -> $W"
