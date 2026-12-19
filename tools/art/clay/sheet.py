"""contact sheet of every pose on the floor: python sheet.py poses.json out yaw [feet]"""
import sys,os,json; from lib import *
src,out,yaw=sys.argv[1:4]; feet=len(sys.argv)>4
exec(open('feet.py').read().split('k=pos[')[0].replace("sys.argv[1] if len(sys.argv)>1 else 'poses.json'","src").replace('take(np.uint32,m)','idx=take(np.uint32,m).reshape(-1,3)'))
R=260 if not feet else 300; sc=start(10,(R,R if feet else 360)); sc.render.image_settings.file_format='PNG'
m_=mat('c',(.5,.28,.18),.6); fl=mat('fl',(.08,.08,.09),.8); box((0,0,-.05),(8,8,.1),fl,bev=0)
light('AREA',(-1.6,-1.8,2.6),(0,0,.6),110,(1,1,1),.15); sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.25,.25,.28,1)
from PIL import Image as I
names=[k for k in J['out'] if k not in('boxer-a','boxer-b','spread','tribute','stand')]; cols=5; H=R if feet else 360; S=I.new('RGB',(R*cols,H*3))
for i,k in enumerate(names):
    M=np.array(J['out'][k]['mats']).reshape(-1,2,4); q=sum(car(M[jn[:,a],0],M[jn[:,a],1],pos)*w[:,a:a+1] for a in range(4)); q[:,1]-=.007
    o=mesh('f',q,idx,{},m_); c=(q[q[:,1]<.06].min(0)+q[q[:,1]<.06].max(0))/2; a=math.radians(float(yaw)+J['out'][k]['face'])
    t=(c[0],-c[2],.1 if feet else .9); d=2.2 if feet else 5; camera((t[0]+d*math.sin(a),t[1]-d*math.cos(a),.45 if feet else 1.3),t,95 if feet else 78)
    sc.render.filepath=os.path.abspath('_s'+out); bpy.ops.render.render(write_still=True); S.paste(I.open('_s'+out).convert('RGB'),(i%cols*R,i//cols*H)); bpy.data.objects.remove(o)
S.save(out)
