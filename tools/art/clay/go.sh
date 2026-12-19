PY="$USERPROFILE/.venvs/composition/Scripts/python.exe"
# go.sh style cam q samples
n=$1-$2; "$PY" scene.py $1 front-double-biceps $n $3 $4 $2 2>&1 | grep -E "Error|error|line|built|colour|done"; "$PY" post.py $1 $n $n.png 2>&1 | grep -E "Error|line"
