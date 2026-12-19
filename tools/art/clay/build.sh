PY="$USERPROFILE/.venvs/composition/Scripts/python.exe"
# build.sh [sculpt]: sculpt him (2 minutes) if asked, then the light model
if [ "$1" = sculpt ]; then GRAIN=0 CUT=0 "$PY" sculpt.py rest 2>&1 | grep -E "Error|line [0-9]|done"; fi
"$PY" live.py m ${T:-230000} 2>&1 | grep -E "fewest|saved|Error|line|sky" ; "$PY" pack.py m/live.npz m/figure.bin
