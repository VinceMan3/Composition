PY="$USERPROFILE/.venvs/composition/Scripts/python.exe"
for k in boxing levrone flag; do "$PY" art.py $k 1 2>&1 | grep -E "Error|line [0-9]"; done
bash go.sh bulb wide 1.5 128; bash go.sh dim wide 1.5 128
bash go.sh bulb room 1.5 128; bash go.sh dim room 1.5 128
for c in torso hands feet walls; do bash go.sh bulb $c 1 80; done; bash go.sh bulb plates .9 80
bash go.sh bulb hall 1 96; bash go.sh dim hall 1 96
echo ALLDONE
