import bpy,numpy as np,math,random
from mathutils import Vector
def start(samples=64,res=(900,1200)):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    if 'cycles' not in bpy.context.preferences.addons: bpy.ops.preferences.addon_enable(module='cycles')
    P=bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type='OPTIX'; P.get_devices()
    for d in P.devices: d.use=d.type=='OPTIX'
    sc.render.engine='CYCLES'; sc.cycles.device='GPU'; sc.cycles.samples=samples; sc.cycles.use_denoising=True; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.012; sc.cycles.max_bounces=5
    sc.render.resolution_x,sc.render.resolution_y=res; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; return sc
def mesh(name,V,F,attrs={},mat=None,smooth=True):
    V=np.asarray(V)[:,[0,2,1]]*[1,-1,1]; F=np.asarray(F); me=bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel().astype(np.int32))
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype=np.int32)); me.update(calc_edges=True)
    if smooth: me.shade_smooth()
    for k,v in attrs.items(): a=me.attributes.new(k,'FLOAT','POINT'); a.data.foreach_set('value',np.asarray(v,np.float32))
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o
class NT:
    def __init__(s,mat): s.t=mat.node_tree; s.n=s.t.nodes
    def add(s,ty,**k):
        x=s.n.new('ShaderNode'+ty)
        for a,v in k.items():
            if a.startswith('_'): setattr(x,a[1:],v)
        return x
    def link(s,a,b): s.t.links.new(a,b)
def mat(name,col,rough=.6,metal=0,bump=0,scale=40,var=0,emit=0,spec=.4):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=NT(m); b=n.n['Principled BSDF']; c=(*col,1)
    b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Specular IOR Level'].default_value=spec
    if emit: b.inputs['Emission Color'].default_value=c; b.inputs['Emission Strength'].default_value=emit
    if bump or var:
        tc=n.add('TexCoord'); no=n.add('TexNoise'); no.inputs['Scale'].default_value=scale; no.inputs['Detail'].default_value=6; n.link(tc.outputs['Object'],no.inputs['Vector'])
        if bump: bu=n.add('Bump'); bu.inputs['Strength'].default_value=bump; bu.inputs['Distance'].default_value=.006; n.link(no.outputs['Fac'],bu.inputs['Height']); n.link(bu.outputs['Normal'],b.inputs['Normal'])
        if var:
            n2=n.add('TexNoise'); n2.inputs['Scale'].default_value=scale/9; n2.inputs['Detail'].default_value=5; n.link(tc.outputs['Object'],n2.inputs['Vector'])
            r=n.add('ValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.68
            r.color_ramp.elements[0].color=(*[x*(1-var) for x in col],1); r.color_ramp.elements[1].color=(*[min(1,x*(1+var)) for x in col],1); n.link(n2.outputs['Fac'],r.inputs['Fac']); n.link(r.outputs['Color'],b.inputs['Base Color'])
    return m
def fin(o,m,bev=.004):
    o.data.materials.append(m)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2; b.limit_method='ANGLE'
    return o
# Shapes are made straight from their points rather than with Blender's add-object operators, which
# get slower with every object already there: a whole gym has thousands.
CUBE=((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))
def _made(name,V,F,loc,rot,smooth=None):
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.update()
    if smooth is not None: me.shade_smooth(); me.set_sharp_from_angle(angle=smooth)
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; return o
def _cube(s): return [(a*s[0]/2,b*s[1]/2,e*s[2]/2) for a in (-1,1) for b in (-1,1) for e in (-1,1)]
def box(c,s,m,rot=(0,0,0),bev=.004):
    return fin(_made('Cube',_cube(s),CUBE,c,rot),m,bev)
def cyl(a,b,r,m,seg=24,bev=0):
    a,b=Vector(a),Vector(b); d=b-a; L=d.length/2
    V=[(r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),z) for z in (-L,L) for i in range(seg)]
    F=[(i,(i+1)%seg,seg+(i+1)%seg,seg+i) for i in range(seg)]+[tuple(range(seg,2*seg)),tuple(range(seg-1,-1,-1))]
    return fin(_made('Cylinder',V,F,(a+b)/2,d.to_track_quat('Z','Y').to_euler(),.6),m,bev)
def beam(a,b,w,h,m):
    a,b=Vector(a),Vector(b); d=b-a
    return fin(_made('Cube',_cube((d.length,w,h)),CUBE,(a+b)/2,d.to_track_quat('X','Z').to_euler()),m,.006)
def plate(c,axis,r,m,face=None,th=.045,ink=None,txt='45'):
    """an old deep-dish iron plate, turned on a profile"""
    pr=[(.025,.5),(.07,.5),(.085,.28),(r*.72,.2),(r*.8,.42),(r*.86,.5),(r*.97,.5),(r,.38)]
    prof=pr+[(a,-b) for a,b in pr[::-1]]; seg=56; V=[];F=[]
    for i in range(seg):
        an=2*math.pi*i/seg
        for a,b in prof: V.append((a*math.cos(an),a*math.sin(an),b*th))
    k=len(prof)
    for i in range(seg):
        for j in range(k): F.append((i*k+j,((i+1)%seg)*k+j,((i+1)%seg)*k+(j+1)%k,i*k+(j+1)%k))
    me=bpy.data.meshes.new('plate'); me.from_pydata(V,[],F); me.update(); o=bpy.data.objects.new('plate',me); bpy.context.collection.objects.link(o)
    q=Vector(axis).to_track_quat('Z','Y'); o.location=c; o.rotation_euler=q.to_euler(); me.materials.append(m)
    me.shade_smooth(); me.set_sharp_from_angle(angle=.5)
    if ink:
        for s in (0,math.pi):
            cu=bpy.data.curves.new('t','FONT'); cu.body=txt; cu.size=r*.34; cu.extrude=.003; cu.align_x='CENTER'; cu.align_y='CENTER'; t=bpy.data.objects.new('t',cu); bpy.context.collection.objects.link(t)
            t.parent=o; t.location=(-math.sin(s)*r*.5,math.cos(s)*r*.5,th*.24); t.rotation_euler=(0,0,s); cu.materials.append(ink)
    return o
def light(kind,loc,to,e,col,size=.3,**k):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=col
    if kind=='AREA': l.size=size
    else: l.shadow_soft_size=size
    for a,v in k.items(): setattr(l,a,v)
    o=bpy.data.objects.new('l',l); o.location=loc; bpy.context.collection.objects.link(o); o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def camera(loc,to,lens):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=36; o=bpy.data.objects.new('c',c); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o); bpy.context.scene.camera=o; return o
def clay(name,base,crease,hair,sss=.12,rough=.5,amount=1,grain=.35):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=NT(m); b=n.n['Principled BSDF']
    at=lambda k:(lambda a:(setattr(a,'attribute_name',k),a)[1])(n.add('Attribute'))
    mix=lambda f,A,B:(lambda x:(setattr(x,'data_type','RGBA'),n.link(f,x.inputs[0]),n.link(A,x.inputs[6]) if hasattr(A,'links') else setattr(x.inputs[6],'default_value',(*A,1)),n.link(B,x.inputs[7]) if hasattr(B,'links') else setattr(x.inputs[7],'default_value',(*B,1)),x.outputs[2])[-1])(n.add('Mix'))
    tc=n.add('TexCoord'); nz=n.add('TexNoise'); nz.inputs['Scale'].default_value=7; nz.inputs['Detail'].default_value=4; n.link(tc.outputs['Object'],nz.inputs['Vector'])
    v=n.add('MapRange'); v.inputs[1].default_value=.3; v.inputs[2].default_value=.7; n.link(nz.outputs['Fac'],v.inputs[0])
    col=mix(v.outputs[0],[x*.82 for x in base],[x*1.12 for x in base]); col=mix(at('hair').outputs['Fac'],col,hair)
    cr=n.add('Math'); cr.operation='MULTIPLY'; cr.inputs[1].default_value=amount; n.link(at('crease').outputs['Fac'],cr.inputs[0]); cr.use_clamp=True
    col=mix(cr.outputs[0],col,crease); n.link(col,b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=rough; b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.02,.008,.004); b.inputs['Subsurface Scale'].default_value=1
    # finger-worked: big soft dents and a fine tooth
    n1=n.add('TexNoise'); n1.inputs['Scale'].default_value=38; n1.inputs['Detail'].default_value=2; n2=n.add('TexNoise'); n2.inputs['Scale'].default_value=260; n2.inputs['Detail'].default_value=3
    for q in (n1,n2): n.link(tc.outputs['Object'],q.inputs['Vector'])
    b1=n.add('Bump'); b1.inputs['Strength'].default_value=grain; b1.inputs['Distance'].default_value=.007; n.link(n1.outputs['Fac'],b1.inputs['Height'])
    b2=n.add('Bump'); b2.inputs['Strength'].default_value=grain*.7; b2.inputs['Distance'].default_value=.0018; n.link(n2.outputs['Fac'],b2.inputs['Height']); n.link(b1.outputs['Normal'],b2.inputs['Normal']); n.link(b2.outputs['Normal'],b.inputs['Normal'])
    return m
def figure(pose,skin,cloth,yaw=None):
    D=np.load(pose+'.fig.npz'); c=D['cav']
    crease=.5*np.clip((c-np.percentile(c,84))/(np.percentile(c,99.3)-np.percentile(c,84)),0,1)
    crease=np.maximum(crease,np.clip((.5-D['ao'])/.5,0,.5)); crease=np.clip(crease+.34*D['groove']+.5*D['valley'],0,1)
    o=mesh('fig',D['V'],D['F'],dict(crease=crease,hair=D['hair'],pid=D['piece'],part=D['part'],rh=D['rh'] if 'rh' in D else D['ao']*0+1),skin)
    T=np.load(pose+'.trunks.npz'); t=mesh('trunks',T['V'],T['F'],dict(band=T['band'],cut=T['cut'],seam=np.hypot(T['rest'][:,2]+.0,0*T['cut'])+(np.abs(T['rest'][:,0])<.11)),cloth)
    y=-math.radians(float(D['face']) if yaw is None else yaw)
    ft=D['V'][D['V'][:,1]<.1]; cx,cy=(ft[:,0].min()+ft[:,0].max())/2,-(ft[:,2].min()+ft[:,2].max())/2
    for x in (o,t): x.rotation_euler=(0,0,y); x.location=(-(cx*math.cos(y)-cy*math.sin(y)),-(cx*math.sin(y)+cy*math.cos(y)),-.0070)
    return o,t

def trunks(col,rough=.75):
    m=mat('trunks',col,rough,bump=.25,scale=350); n=NT(m); b=n.n['Principled BSDF']
    a=n.add('Attribute'); a.attribute_name='cut'; g=n.add('Math'); g.operation='GREATER_THAN'; g.inputs[1].default_value=0; n.link(a.outputs['Fac'],g.inputs[0]); n.link(g.outputs[0],b.inputs['Alpha'])
    d=n.add('Attribute'); d.attribute_name='band'; q=n.add('Math'); q.operation='LESS_THAN'; q.inputs[1].default_value=.016; n.link(d.outputs['Fac'],q.inputs[0])
    x=n.add('Mix'); x.data_type='RGBA'; x.inputs[6].default_value=(*col,1); x.inputs[7].default_value=(*[c*.4 for c in col],1); n.link(q.outputs[0],x.inputs[0]); n.link(x.outputs[2],b.inputs['Base Color']); return m

def arc(o,word,r,size,at,ink,z,flip=False):
    """raised letters set round a circle on the face of o"""
    f=bpy.data.fonts.get('Arial Bold') or bpy.data.fonts.load('C:/Windows/Fonts/arialbd.ttf'); W=[]
    for ch in word:
        if ch==' ': W.append(size*.35); continue
        W.append(size*({'I':.36,"'":.28,'1':.6,'M':.92,'W':1.02}.get(ch,.78)))
    t=-sum(W)/2
    for ch,w in zip(word,W):
        a=(t+w/2)/r; t+=w
        if ch==' ': continue
        cu=bpy.data.curves.new('t','FONT'); cu.font=f; cu.body=ch; cu.size=size; cu.extrude=.0022; cu.align_x='CENTER'; cu.align_y='CENTER'; q=bpy.data.objects.new('t',cu); bpy.context.collection.objects.link(q); q.parent=o
        an=(at-a) if not flip else (at+a); q.location=(r*math.cos(an),r*math.sin(an),z); q.rotation_euler=(0,0,an-math.pi/2 if not flip else an+math.pi/2); cu.materials.append(ink)
TH={45:.043,35:.036,25:.032}; RAD={45:.225,35:.19,25:.155}
def disc(c,axis,lb,m,ink,spin=0):
    """a plate with a real hole; c is its middle"""
    r,th=RAD[lb],TH[lb]; o=plate(c,axis,r,m,th=th); 
    q=Vector(axis).to_track_quat('Z','Y'); from mathutils import Quaternion
    o.rotation_euler=(q@Quaternion((0,0,1),spin)).to_euler(); z=th*.2+.001
    arc(o,"YORK",r*.60,r*.235,math.pi/2,ink,z); arc(o,f"{lb} LBS",r*.60,r*.19,-math.pi/2,ink,z,True)
    return o
def woodmat(name,cols,axis=0,rough=.7,bump=.6,paint=None,wear=.5,fine=1):
    """sawn timber: long grain, knots, cracks and dirt; paint=(colour) covers it except where it has worn off"""
    m=bpy.data.materials.new(name); m.use_nodes=True; n=NT(m); b=n.n['Principled BSDF']; L=n.link
    tc=n.add('TexCoord'); oi=n.add('ObjectInfo'); ad=n.add('VectorMath'); cm=n.add('CombineXYZ'); mu=n.add('Math'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=37; L(oi.outputs['Random'],mu.inputs[0])
    for i in range(3): L(mu.outputs[0],cm.inputs[i])
    L(tc.outputs['Object'],ad.inputs[0]); L(cm.outputs[0],ad.inputs[1]); P=ad.outputs[0]
    def noi(sc,det,stretch,dist=0):
        mp=n.add('Mapping'); v=[1,1,1]; v[axis]=stretch; mp.inputs['Scale'].default_value=v; L(P,mp.inputs[0]); x=n.add('TexNoise'); x.inputs['Scale'].default_value=sc; x.inputs['Detail'].default_value=det; x.inputs['Distortion'].default_value=dist; L(mp.outputs[0],x.inputs['Vector']); return x.outputs['Fac']
    def ramp(f,a,c0,b_,c1):
        r=n.add('ValToRGB'); e=r.color_ramp.elements; e[0].position=a; e[1].position=b_; e[0].color=(*c0,1); e[1].color=(*c1,1); L(f,r.inputs[0]); return r.outputs[0]
    def mixc(f,A,B,mode='MIX'):
        x=n.add('Mix'); x.data_type='RGBA'; x.blend_type=mode
        if hasattr(f,'links'): L(f,x.inputs[0])
        else: x.inputs[0].default_value=f
        for s_,v in ((6,A),(7,B)):
            if hasattr(v,'links'): L(v,x.inputs[s_])
            else: x.inputs[s_].default_value=(*v,1)
        return x.outputs[2]
    g=noi(55*fine,8,.045,.6); g2=noi(210*fine,4,.03); blotch=noi(3.2,6,.5); crack=noi(30*fine,3,.02,1.2)
    col=ramp(g,.32,cols[0],.68,cols[1]); col=mixc(ramp(blotch,.35,(0,0,0),.7,(1,1,1)),mixc(1,col,(.42,.40,.40),'MULTIPLY'),col)
    ck=ramp(crack,.30,(1,1,1),.345,(0,0,0)); col=mixc(ck,col,[x*.15 for x in cols[0]])
    hv=n.add('HueSaturation'); mr=n.add('MapRange'); mr.inputs[3].default_value=.6; mr.inputs[4].default_value=1.35; L(oi.outputs['Random'],mr.inputs[0]); L(mr.outputs[0],hv.inputs['Value']); L(col,hv.inputs['Color']); col=hv.outputs[0]
    h=n.add('Math'); h.operation='MULTIPLY_ADD'; h.inputs[1].default_value=.7; L(g,h.inputs[0]); q=n.add('Math'); q.operation='MULTIPLY'; q.inputs[1].default_value=.3; L(g2,q.inputs[0]); L(q.outputs[0],h.inputs[2]); ht=h.outputs[0]
    s_=n.add('Math'); s_.operation='SUBTRACT'; L(ht,s_.inputs[0]); L(ck,s_.inputs[1]); ht=s_.outputs[0]
    if paint:
        a=noi(7,9,.35,.3); z=n.add('Math'); z.operation='MULTIPLY_ADD'; z.inputs[1].default_value=.45; L(g,z.inputs[0]); L(a,z.inputs[2]); w=ramp(z.outputs[0],1.0-wear*.42,(0,0,0),1.03-wear*.42,(1,1,1))
        pc=mixc(ramp(blotch,.3,(0,0,0),.75,(1,1,1)),[x*.65 for x in paint],[x*1.5 for x in paint]); col=mixc(w,pc,col)
        L(ramp(w,0,(rough*.75,)*3,1,(.9,)*3),b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value=rough
    L(col,b.inputs['Base Color']); bu=n.add('Bump'); bu.inputs['Strength'].default_value=bump; bu.inputs['Distance'].default_value=.004; L(ht,bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal']); return m
