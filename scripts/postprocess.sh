#!/bin/bash
set -e
if [ $# -ne 1 ]; then echo "usage: scripts/postprocess.sh <run directory>"; exit 1; fi
: "${DAMASK_ROOT:?set DAMASK_ROOT to the DAMASK 2.0.3 installation directory}"
export PYTHONPATH="$DAMASK_ROOT/python${PYTHONPATH:+:$PYTHONPATH}"
PR="$DAMASK_ROOT/processing/post/postResults.py"
cd "$1"
OUT=$(ls *.spectralOut | head -1)
N=$(grep -c 'increment [0-9]* converged' run.log)
"${PYTHON:-python3}" "$PR" --cr f,p -r 1 "$N" 1 --increments -q --map avg --prefix avg_ --dir postProc "$OUT"
"${PYTHON:-python3}" "$PR" --cr f,p -r "$N" "$N" 1 --increments --separation x,y,z --split -q --dir postProc "$OUT"
"${PYTHON:-python3}" "$PR" --co accumulatedshear_slip -r "$N" "$N" 1 --increments --separation x,y,z --split -q --dir postProc_slip "$OUT"
echo "tables written to $1/postProc and $1/postProc_slip"
