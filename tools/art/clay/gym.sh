# The whole gym for the Map, every wall and every place to train: bash gym.sh folder [day bulb]
# Run it in a working copy of this folder that also has the wall pictures (pic-*.png) and gloves.blend.
# One Blender at a time. What is already there is kept, so a stopped run carries on where it was.
out=$1; shift; looks=${*:-day bulb}
for l in $looks; do
  for w in planks brick hall concrete tin; do [ -f $out/walls/$w/$l.done ] || { SPACE=none ROOM=$w LAYERS=$out/walls/$w python scene.py $l x lt .85 32 mapwide && touch $out/walls/$w/$l.done; }; done
  for s in rack cables legs iron platform; do [ -f $out/spaces/$s/$l.done ] || { SPACE=$s LAYERS=$out/spaces/$s python scene.py $l x lt .85 32 mapwide && touch $out/spaces/$s/$l.done; }; done
done
