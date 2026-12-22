# The whole gym for the Map: bash gym.sh folder [day bulb]
# One connected gym (gym.py): for each area, the room behind it in each kind of wall (rooms/<area>/<wall>),
# then its shadows and each thing standing in it (spaces/<area>). Run it in a working copy of this folder
# that also has the wall pictures (pic-*.png) and gloves.blend. One Blender at a time. What is already
# there is kept, so a stopped run carries on where it was.
out=$1; shift; looks=${*:-day bulb}
own() { case $1 in rack) echo planks;; platform) echo hall;; cables) echo brick;; iron) echo concrete;; legs) echo tin;; esac; }
for l in $looks; do
  for s in rack platform cables iron legs; do
    for w in planks brick hall concrete tin; do d=$out/rooms/$s/$w; [ -f $d/$l.done ] || { GYM=1 BACK=1 SPACE=$s ROOM=$w LAYERS=$d python scene.py $l x lt 1 28 mapwide && touch $d/$l.done; }; done
    d=$out/spaces/$s; [ -f $d/$l.done ] || { GYM=1 SPACE=$s ROOM=$(own $s) LAYERS=$d python scene.py $l x lt 1 28 mapwide && touch $d/$l.done; }
  done
done
