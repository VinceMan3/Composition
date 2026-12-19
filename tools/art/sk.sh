# sk.sh name pose yaw zoom pan [panX] [seed]
python3 hires.py ${LIVE:-live8} /tmp/$1-w.png 550 720 $2 $3 $4 $5 ${6:-0} 2>/dev/null
sed "s/--paper:#fff!/--paper:#ff00ff!/" hires.py > hiresm.py; python3 hiresm.py ${LIVE:-live8} /tmp/$1-m.png 550 720 $2 $3 $4 $5 ${6:-0} 2>/dev/null
python3 ballpoint.py /tmp/$1-w.png /tmp/$1-m.png /tmp/$1.png ${7:-7}
