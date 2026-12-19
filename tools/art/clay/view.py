"""quick look: python view.py figfile out mode(clay|part|fib) view..."""
import sys,os,time; from lib import *
f,out,mode=sys.argv[1:4]; sc=start(16,(700,700)); D=np.load(f)
V=D['V'];F=D['F'];at={}
m=bpy.data.materials.new('v'); m.use_nodes=True; n=NT(m); b=n.n['Principled BSDF']; b.inputs['Roughness'].default_value=.6; b.inputs['Base Color'].default_value=(.45,.27,.18,1)
if mode!='clay':
    r=np.random.default_rng(3).random((60,3))*.8+.1
    c=r[D['part'].astype(int)%60] if mode=='part' else np.abs(D['fib'])
    at={'cr':c[:,0],'cg':c[:,1],'cb':c[:,2]}; k=n.add('CombineColor')
    for i,q in enumerate(at): a=n.add('Attribute'); a.attribute_name=q; n.link(a.outputs['Fac'],k.inputs[i])
    n.link(k.outputs[0],b.inputs['Base Color'])
o=mesh('f',V,F,at,m)
light('AREA',(-1.6,-1.6,2.6),(0,0,1.2),70,(1,1,1),.2); light('AREA',(2,-1,1.2),(0,0,1.2),10,(1,1,1),1); light('AREA',(1,2,2.4),(0,0,1.2),40,(1,1,1),.4); sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.1,.1,.1,1)
W=dict(front=((0,-4,1.35),(0,0,1.32),130),chest=((0,-4,1.25),(0,0,1.25),230),fist=((.26,-4,1.69),(.26,0,1.69),800),arm=((-.33,-4,1.5),(-.33,0,1.5),330),armr=((.33,-4,1.5),(.33,0,1.5),330),side=((-3.4,-2,1.4),(-.1,0,1.35),150),full=((0,-5,1),(0,0,.95),95),back=((0,4,1.35),(0,0,1.32),130),head=((0,-4,1.62),(0,0,1.62),420),head2=((1.8,-3.2,1.62),(0,0,1.62),420),legs=((0,-4,.5),(0,0,.5),130))
import PIL.Image as I
ims=[]
for v in sys.argv[4:]:
    a,t,l=W[v]; camera(a,t,l); sc.render.filepath=os.path.abspath(f'_v.png'); bpy.ops.render.render(write_still=True); ims.append(I.open('_v.png').convert('RGB'))
s=I.new('RGB',(700*len(ims),700)); [s.paste(i,(700*j,0)) for j,i in enumerate(ims)]; s.save(out)
