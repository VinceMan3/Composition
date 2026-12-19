"""clay check of one pose: python look.py pose out view..."""
import sys,os; from lib import *
pose,out=sys.argv[1:3]; R=640; sc=start(24,(R,R)); m=clay('c',(.50,.25,.15),(.12,.022,.014),(.14,.06,.035),sss=.06,amount=.85,grain=.16,rough=.47)
f,t=figure(pose,m,trunks((.15,.01,.02)))
import json; P=json.load(open('poses.json'))['out'][pose]; N=P['names']; from mathutils import Vector as Ve
bpy.context.view_layer.update(); at=lambda n:f.matrix_world@Ve((P['head'][N.index(n)][0],-P['head'][N.index(n)][2],P['head'][N.index(n)][1]))
light('AREA',(-2.3,-1.6,2.6),(0,0,1.2),120,(1,.85,.7),.2); light('AREA',(2,-1.5,1.2),(0,0,1.2),14,(1,1,1),1); light('AREA',(1,2,2.4),(0,0,1.2),90,(1,.8,.6),.4); light('AREA',(-1,2.4,1.4),(0,0,1.2),40,(1,.9,.8),.8); sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.06,.06,.07,1)
box((0,0,-.05),(9,9,.1),mat('fl',(.06,.06,.07),.8),bev=0)
def V(c,az,el,dist,lens): a=math.radians(az); return ((c[0]+dist*math.sin(a),c[1]-dist*math.cos(a),c[2]+dist*el),tuple(c),lens)
hd=at('head')+Ve((0,0,.06)); hl=at('middle1.l'); hr=at('middle1.r'); pe=at('pelvis')-Ve((0,0,.03)); ft=(0,0,.12)
W=dict(front=V((0,0,1.0),0,0,5,88),back=V((0,0,1.0),180,0,5,88),side=V((0,0,1.0),80,0,5,88),torso=V((0,0,1.28),0,0,5,230),backt=V((0,0,1.28),180,.05,5,230),head=V(hd,0,0,4,420),head2=V(hd,40,0,4,420),head3=V(hd,90,0,4,420),handl=V(hl,0,0,2.2,340),handl2=V(hl,180,0,2.2,340),handl3=V(hl,80,0,2.2,340),handr=V(hr,0,0,4,620),handr2=V(hr,120,0,4,620),trunk=V(pe,0,0,4,330),trunk2=V(pe,50,0,4,330),trunk3=V(pe,180,0,4,330),legs=V((0,0,.55),0,0,5,170),feet=V(ft,0,.12,4,260),feet2=V(ft,70,.12,4,260),feet3=V(ft,180,.12,4,260))
import PIL.Image as I
vs=sys.argv[3:]; c=min(4,len(vs)); S=I.new('RGB',(R*c,R*-(-len(vs)//c)))
for i,v in enumerate(vs):
    camera(*W[v]); sc.render.filepath=os.path.abspath('_l'+out); bpy.ops.render.render(write_still=True); S.paste(I.open('_l'+out).convert('RGB'),(i%c*R,i//c*R))
S.save(out)
