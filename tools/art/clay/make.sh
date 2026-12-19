PY="$USERPROFILE/.venvs/composition/Scripts/python.exe"
[ -n "$2" ] && "$PY" clay.py $1 $1.npz .0025 | tail -1; "$PY" sculpt.py $1 2>&1 | grep -E "Error|line [0-9]|done"
