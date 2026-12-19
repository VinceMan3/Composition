PY="$USERPROFILE/.venvs/composition/Scripts/python.exe"
"$PY" clay.py $1 $1.npz ${2:-.003} | tail -1 && "$PY" sculpt.py $1 | tail -1
