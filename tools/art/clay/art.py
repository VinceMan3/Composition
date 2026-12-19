"""our own wall art, black and white: python art.py boxing|levrone|flag"""
import sys,os; from lib import *
import math
K=sys.argv[1]; q=float(sys.argv[2]) if len(sys.argv)>2 else 1; R=dict(boxing=(1600,1200),levrone=(960,1290),flag=(1680,1080))[K]
sc=start(96,tuple(int(v*q) for v in R)); sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.004,.004,.004,1); rn=random.Random(5)
g=lambda v:(v,v,v); J=__import__('json').load(open('poses.json'))['out']
leather=mat('gl',g(.035),.22,bump=.1,scale=60,spec=.7); white=mat('wh',g(.6),.7,bump=.2,scale=200); dark=mat('dk',g(.02),.6)
def skin(v,boots=False):
    m=clay('s',g(v),g(v*.12),g(.012),sss=0,rough=.36,amount=.8,grain=.12)
    if boots:
        n=NT(m); b=n.n['Principled BSDF']; src=b.inputs['Base Color'].links[0].from_socket; a=n.add('Attribute'); a.attribute_name='rh'
        for lim,c in ((.27,.62),(.225,.012)):
            x=n.add('Mix'); x.data_type='RGBA'; t=n.add('Math'); t.operation='LESS_THAN'; t.inputs[1].default_value=lim; n.link(a.outputs['Fac'],t.inputs[0]); n.link(t.outputs[0],x.inputs[0]); n.link(src,x.inputs[6]); x.inputs[7].default_value=(*g(c),1); src=x.outputs[2]
        n.link(src,b.inputs['Base Color'])
    return m
def man(pose,sk,cl,at,yaw=None,gloves=False):
    f,t=figure(pose,sk,cl,yaw); P=J[pose]
    for o in (f,t): o.location.x+=at[0]; o.location.y+=at[1]; o.location.z+=at[2]
    if gloves:
        for s in 'lr':
            i=P['names'].index('hand.'+s); W=Vector(P['head'][i]); D=(Vector(P['tail'][i])-W).normalized(); tb=Vector(P['head'][P['names'].index('thumb2.'+s)]); sw=lambda v:Vector((v[0],-v[2],v[1])); L=[]
            def blob(c,r,d):
                bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=48,ring_count=24,location=sw(c),rotation=sw(d).to_track_quat('X','Z').to_euler()); o=bpy.context.object; o.scale=r; bpy.ops.object.shade_smooth(); o.data.materials.append(leather); L.append(o)
            blob(W+D*.088,(.088,.070,.074),D); blob(tb+(tb-W-D*.08)*.45,(.050,.028,.028),D)
            L.append(cyl(sw(W-D*.055),sw(W+D*.028),.050,leather,40,.008)); L.append(cyl(sw(W-D*.030),sw(W-D*.008),.052,white,40,.004))
            for o in L: o.parent=f
    return f,t
def striped(c,r):      # a white band down each side seam
    m=trunks(c,r); n=NT(m); b=n.n['Principled BSDF']; src=b.inputs['Base Color'].links[0].from_socket; a=n.add('Attribute'); a.attribute_name='seam'; t=n.add('Math'); t.operation='LESS_THAN'; t.inputs[1].default_value=.024; n.link(a.outputs['Fac'],t.inputs[0])
    x=n.add('Mix'); x.data_type='RGBA'; n.link(t.outputs[0],x.inputs[0]); n.link(src,x.inputs[6]); x.inputs[7].default_value=(*g(.6),1); n.link(x.outputs[2],b.inputs['Base Color']); return m
if K=='boxing':
    canvas=mat('cv',g(.42),.8,bump=.25,scale=90,var=.25); box((0,.3,-.06),(6,4.2,.12),canvas,bev=.02)
    man('boxer-a',skin(.42,True),striped(g(.018),.3),(.43,.05,0),yaw=44,gloves=True); man('boxer-b',skin(.17,True),trunks(g(.55),.45),(-.42,0,0),yaw=-34,gloves=True)
    ropem=mat('rp',g(.20),.6,bump=.4,scale=200)
    for z in (.42,.80,1.18):
        cyl((-1.75,1.95,z),(4,1.55,z),.014,ropem,16); cyl((-1.75,1.95,z),(-4,-.6,z+.02),.014,ropem,16); box((-1.72,1.95,z),(.09,.09,.06),white)
    cyl((-1.78,2.0,-.2),(-1.78,2.0,1.36),.045,white,32,.004)
    for i in range(16):       # ringside, with cameras
        x=-2.6+.36*i+rn.uniform(-.1,.1); y=2.65+rn.uniform(-.1,.5); z=-.02+rn.uniform(-.07,.10)
        for c,r in (((x,y,z+.02),(.085,.10,.115)),((x,y+.05,z-.28),(.23,.14,.22))):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=c); o=bpy.context.object; o.scale=r; bpy.ops.object.shade_smooth(); o.data.materials.append(mat('p',g(rn.uniform(.03,.14)),.7))
        if i%3==1:
            cx=x+.10; box((cx,y-.16,z+.0),(.13,.08,.10),dark); cyl((cx,y-.20,z),(cx,y-.25,z),.03,dark,24); cyl((cx+.11,y-.16,z-.05),(cx+.11,y-.16,z+.12),.012,leather,12)
            cyl((cx+.11,y-.18,z+.17),(cx+.11,y-.14,z+.17),.075,mat('ref',g(.7),.2,1),40,.01); bpy.ops.mesh.primitive_uv_sphere_add(radius=.026,location=(cx+.11,y-.2,z+.17)); bpy.context.object.data.materials.append(mat('fl',g(1),emit=30 if i in (4,10) else 6))
            if i in (4,10): light('POINT',(cx+.11,y-.3,z+.2),(0,0,0),14,(1,1,1),.05)
    light('AREA',(-.9,-2.6,3.4),(0,0,1),230,(1,1,1),.35); light('AREA',(1.2,1.4,3.2),(0,0,1),130,(1,1,1),.4); light('AREA',(-2.3,1,2.2),(-.3,0,1.1),50,(1,1,1),.4)
    cm=camera((.05,-5.4,.62),(.0,0,.94),108); cm.data.dof.use_dof=True; cm.data.dof.focus_distance=5.3; cm.data.dof.aperture_fstop=1.0
    for i in range(70):       # sweat flying off the punch
        r=rn.uniform(.05,.34); t=rn.uniform(1.9,3.6); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=rn.uniform(.0012,.0034),location=(-.46+r*math.cos(t),-.05+rn.uniform(-.1,.1),1.62+r*math.sin(t)*.9)); bpy.context.object.data.materials.append(white)
elif K=='levrone':
    man('tribute',skin(.30),trunks(g(.012),.5),(0,0,0))
    light('AREA',(-1.7,-1.7,3.0),(0,0,1.3),110,(1,1,1),.25); light('AREA',(1.5,1.1,2.3),(0,0,1.3),120,(1,1,1),.3); light('AREA',(-1.4,1.2,1.8),(0,0,1.2),45,(1,1,1),.3)
    back=mat('bk',g(.10),.9,var=.5,scale=14); box((0,1.6,1.2),(6,.05,4),back); light('AREA',(.6,.9,2.6),(.2,1.6,1.6),16,(1,1,1),.5)
    camera((0,-5,1.2),(.0,0,1.375),155)
else:
    man('spread',skin(.36),trunks(g(.012),.5),(.40,0,0),yaw=205)
    ms=[mat('c%d'%i,g(v),.8) for i,v in enumerate((.04,.09,.16,.26,.4))]
    for r_ in range(13):      # a full house
        for i in range(46):
            x=-4.6+.2*i+rn.uniform(-.06,.06)+(.1 if r_%2 else 0); y=3.0+r_*.45; z=-.10+r_*.115+rn.uniform(-.04,.04)
            for c,r in (((x,y,z),(.062,.07,.085)),((x,y+.03,z-.20),(.12,.09,.14))):
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=c); o=bpy.context.object; o.scale=r; bpy.ops.object.shade_smooth(); o.data.materials.append(rn.choice(ms))
    for i in range(26): bpy.ops.mesh.primitive_uv_sphere_add(radius=.02,location=(rn.uniform(-4,4),9,rn.uniform(2.1,3.4))); bpy.context.object.data.materials.append(mat('l',g(1),emit=12))
    light('AREA',(-1.6,-1.8,3.0),(.3,0,1.3),95,(1,1,1),.25); light('AREA',(1.8,1.4,2.4),(.3,0,1.3),150,(1,1,1),.3); light('AREA',(0,2,4.5),(0,4.5,0),260,(1,1,1),2)
    cm=camera((0,-5.2,1.15),(0,0,1.42),112); cm.data.dof.use_dof=True; cm.data.dof.focus_distance=5.2; cm.data.dof.aperture_fstop=1.4
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - High Contrast'; sc.render.filepath=os.path.abspath(f'art-{K}.png'); bpy.ops.render.render(write_still=True)
import numpy as np; from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as ni
im=np.asarray(Image.open(f'art-{K}.png').convert('L')).astype(float)/255; im=im+.6*(im-ni.gaussian_filter(im,1.2)); im=im+.35*ni.gaussian_filter(np.clip(im-.75,0,1),14*q)
im=np.clip(im+ni.gaussian_filter(np.random.default_rng(1).normal(size=im.shape),.6)*.035,0,1); im=.025+.95*im
im=Image.fromarray((im.clip(0,1)*255).astype('uint8'))
if K=='flag':
    W,H=im.size; f=ImageFont.truetype('C:/Windows/Fonts/impact.ttf',int(H*.215)); d=ImageDraw.Draw(im)
    for t,y in (('BURN',.40),('YOUR',.61),('BOATS',.82)): b=d.textbbox((0,0),t,font=f); d.text((W*.065-b[0],H*y-(b[3]+b[1])/2),t,font=f,fill=226)
    for x in (.028,.972):
        for y in (.044,.956): d.ellipse([W*x-16*q,H*y-16*q,W*x+16*q,H*y+16*q],fill=120)
if K=='boxing': im=im.transpose(Image.FLIP_LEFT_RIGHT)
if K!='flag':      # a paper border, like a print
    W,H=im.size; b=int(W*.035); o=Image.new('L',(W+2*b,H+2*b),214); o.paste(im,(b,b)); im=o
im.convert('RGB').save(f'pic-{K}.png')
