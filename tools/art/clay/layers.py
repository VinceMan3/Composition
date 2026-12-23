# scene.py hands over to this when LAYERS=folder is set: the empty room first (it keeps everyone's
# shadows apart: `shade` is only them, see-through, so they fall on any wall), then every standing thing on its own see-through picture, in every metal it can be earned in.
# Everything else still lights it and is mirrored in it; it only is not seen. cut.py makes the pictures.
#   name: what it is made of, how far behind him it stands, and its finishes: which material turns into which
from bpy_extras.object_utils import world_to_camera_view as see
import json
gold=mat_('gold',(.86,.55,.13),.20,1,bump=.05,scale=140) if style=='day' else mat('gold',(.80,.47,.10),.22,1,bump=.05,scale=140)
goldin=mat_('goldin',(.42,.23,.045),.32,1) if style=='day' else mat('goldin',(.36,.18,.03),.34,1)
shine=mat_('shine',(.80,.81,.83),.10,1,bump=.02,scale=140) if style=='day' else mat('shine',(.72,.71,.70),.13,1,bump=.02,scale=140)
m_=[m for m in bpy.data.materials if m.node_tree]; calmer(style,m_); aged(m_)
sc.view_settings.look='AgX - Base Contrast'; sc.view_settings.exposure+=-.1 if style=='day' else .3
CH={'paint':shine,'iron':shine}; GO={'paint':gold,'iron':gold,'frame':gold,'silver':gold,'chrome':gold,'mat':gold}
KIT={
 'rack':(['rack'],1.55,{'':{},'-chrome':{'paint':shine},'-gold':{'paint':gold}}),
 'bar':(['bar','towel'],1.4775,{'':{},'-chrome':{'iron':shine},'-black':{'chrome':gold},'-gold':{'iron':gold,'chrome':gold}}),
 'plates':(['wall plate 1','wall plate 2','wall plate 3'],3.02,{'':{},'-chrome':{'iron':shine},'-gold':{'iron':gold}}),
 'bells':(['dumbbell rack'],2.86,{'':{},'-gold':{'silver':gold}}),
 'bench':(['bench'],-.95,{'':{},'-chrome':{'paint':shine},'-gold':{'paint':gold}}),
 'kettle':(['kettlebell'],.12,{'':{},'-chrome':{'iron':shine},'-gold':{'iron':gold}}),
 'dumbbell':(['dumbbell'],-.55,{'':{}}),
 'cup':(['block'],.95,{'':{}}), 'cup-chrome':(['block','cup'],.95,{'':{'chrome':shine}}), 'cup-gold':(['block','cup'],.95,{'':{'chrome':gold}}),
 'gloves':(['peg'],1.50,{'':{}}), 'gloves-red':(['peg','gloves'],1.50,{'':{}}), 'gloves-gold':(['peg','gloves'],1.50,{'':{'leather':gold}}),
 'photo':(['frame','backing'],3.16,{'':{}}), 'photo-hung':(['frame','photo'],3.16,{'':{}}), 'photo-gold':(['frame','photo'],3.16,{'':{'frame':gold}}),
 'rope':(['rope'],1.45,{'':{},'-gold':{'rope':gold,'handle':gold,'brass':goldin}}),
 'tree':(['plate tree'],.62,{'':{}}), 'preacher':(['preacher curl'],.10,{'':{}}), 'calf':(['calf raise'],1.22,{'':{}}), 'press':(['leg press'],1.75,{'':{}}), 'bag':(['bag'],2.55,{'':{}}), 'cable':(['cables'],2.50,{'':{}}), 'rack-wall':(['wall'],3.14,{'':{}}), 'kettle2':(['kettlebell 2'],.55,{'':{}}), 'dumbbell2':(['dumbbell 2'],.05,{'':{}})}
ALL={'':{},'-chrome':{'paint':shine},'-gold':{'paint':gold}}      # a machine's frame: painted, chrome, gold
if SPACE!='rack': KIT={
 'none':{},
 'cables':{'crossover':(['crossover'],1.55,ALL),'pulldown':(['pulldown'],2.42,ALL),'row':(['cable row'],1.55,ALL),'handles':(['attachments'],3.10,{'':{},'-gold':{'chrome':gold}}),
           'cables-wall':(['wall'],3.14,{'':{}}),'cables-left':(['far left'],1.30,{'':{}}),'cables-right':(['far right'],2.80,{'':{}})},
 'legs':{'legext':(['leg extension'],1.15,ALL),'legcurl':(['leg curl'],1.50,ALL),'sled':(['leg sled'],2.05,ALL),'calves':(['calf raise'],2.44,ALL),
         'legs-wall':(['wall'],3.14,{'':{}}),'legs-left':(['far left'],1.50,{'':{}}),'legs-right':(['far right'],1.00,{'':{}})},
 'iron':{'pecdec':(['pec dec'],2.35,ALL),'tbar':(['t-bar'],.90,{'':{},'-chrome':{'paint':shine,'iron':shine},'-gold':{'paint':gold,'iron':gold}}),'dips':(['dip bars'],2.60,ALL),
         'iron-wall':(['wall'],3.14,{'':{}}),'iron-right':(['far right'],.95,{'':{}}),'iron-left':(['far left'],1.40,{'':{}})},
 'platform':{'floorbar':(['deadlift bar'],1.53,{'':{},'-chrome':{'iron':shine},'-gold':{'iron':gold,'chrome':gold}}),'stands':(['squat stands'],2.78,{'':{},'-chrome':{'paint':shine},'-gold':{'paint':gold,'chrome':gold}}),
             'chalk':(['chalk'],.22,{'':{}}),'tree2':(['tree here'],.70,{'':{}}),'platform-wall':(['wall'],3.14,{'':{}}),'platform-left':(['far left'],1.05,{'':{}}),'platform-right':(['far right'],1.60,{'':{}})}}[SPACE]
if GYM:
    for k_ in KITDROP.get(SPACE,[]): KIT.pop(k_,None)
only=os.environ.get('ONLY','').split(); DIR=os.path.abspath(LAYERS); os.makedirs(DIR,exist_ok=True)
mine={k:[o for t_ in v[0] for o in THINGS[t_]] for k,v in KIT.items()}; waits=[o for t_ in ('photo','cup','gloves') for o in THINGS.get(t_,[])]      # not in the room until earned: no shadow either
loose=sorted({o for v in mine.values() for o in v},key=lambda o:o.name); allo=[o for o in bpy.data.objects if o.type in ('MESH','CURVE','FONT')]
if only==['names']: print({k:sorted({m.name for o in v for m in o.data.materials if m}) for k,v in mine.items()}); sys.exit()
def seen(objs,catch=()):
    for o in allo: o.visible_camera=o in objs or o in catch; o.is_shadow_catcher=o in catch
    for o in waits: o.hide_render=o not in objs
    for o in THINGS.get('backing',[]): o.hide_render=bool(objs) and o not in objs
def frame_of(objs,pad=.05):
    bpy.context.view_layer.update(); P=[see(sc,cam,o.matrix_world@Vector(c)) for o in objs for c in o.bound_box]; W_,H_=RES
    a=[max(0,min(p.x for p in P)-pad*H_/W_/4),min(1,max(p.x for p in P)+pad*H_/W_/4),max(0,min(p.y for p in P)-pad/4),min(1,max(p.y for p in P)+pad/4)]
    return [math.floor(a[0]*W_/2)*2/W_,math.ceil(a[1]*W_/2)*2/W_,math.floor(a[2]*H_/2)*2/H_,math.ceil(a[3]*H_/2)*2/H_]
def swap(objs,how):
    old=[]
    for o in objs:
        for i,sl in enumerate(o.material_slots):
            nm=sl.material.name.split('.')[0]; to=how.get('iron' if nm=='plate' else nm)
            if to: old.append((sl,sl.material)); sl.link='OBJECT'; sl.material=to
    return old
flat=[o for t_ in ('platform',) for o in THINGS.get(t_,[])]      # lies on the floor, so it goes with the shadows
BACK=os.environ.get('BACK')      # only the room behind him, with the things of his own area taken out
jobs=[('room' if SPACE=='none' or BACK else 'shade',[],{},[0,1,0,1],None)] if not only or 'shade' in only else []
for k,(t_,y,fin) in KIT.items():
    if (not only or k.split('-')[0] in only) and not BACK:
        for f_,how in fin.items(): jobs.append((k+f_,mine[k],how,frame_of(mine[k]),()))
had=f'{DIR}/{style}.json'; had=json.load(open(had))['box'] if only and os.path.exists(had) else {}      # with ONLY, the ones drawn before stay
json.dump({'size':RES,'y':{k+f_:v[1] for k,v in KIT.items() for f_ in v[2]},'box':{**had,**{j[0]:j[3] for j in jobs}}},open(f'{DIR}/{style}.json','w'))
sc.cycles.adaptive_threshold=.03; sc.cycles.denoiser='OPTIX'; sc.render.use_persistent_data=True      # quick, and as clean once the noise is taken out
sc.render.use_border=True; sc.render.use_crop_to_border=True
def shoot(tail,catching):
    for name,objs,how,bx,catch in jobs:
        for o in THINGS.get('rack',[]) if SPACE=='rack' else []: o.hide_render=name.split('-')[0]=='bar'      # the bar whole, without the black patch where a hook hid it
        if name=='room':
            for o in allo: o.visible_camera=o not in loose; o.is_shadow_catcher=False
            for o in waits: o.hide_render=True
        elif name=='shade':
            held={o for v in THINGS.values() for o in v}
            for o in allo: o.visible_camera=o not in held or o in flat; o.is_shadow_catcher=o not in held
            for o in waits: o.hide_render=True
        else: seen(set(objs),set(catch or ()) if catching else ())
        sc.render.film_transparent=name!='room'; sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=bx
        sc.render.image_settings.color_mode='RGBA'; old=swap(objs,how); sc.render.filepath=f'{DIR}/{style}-{name}-{tail}.png'; bpy.ops.render.render(write_still=True)
        for sl,m_ in old: sl.material=m_
    print('done',tail,round(time.time()-t0))
print('built',round(time.time()-t0),len(jobs)); shoot('c',True)
def over(kind):
    m=bpy.data.materials.new(kind); m.use_nodes=True; n=NT(m); n.n.clear(); e=n.add('Emission'); o=n.add('OutputMaterial'); c=n.add('CombineColor'); n.link(c.outputs[0],e.inputs[0]); n.link(e.outputs[0],o.inputs[0])
    if kind=='a':
        r=n.add('ObjectInfo'); n.link(r.outputs['Random'],c.inputs[0]); d=n.add('CameraData'); v=n.add('Math'); v.operation='DIVIDE'; v.inputs[1].default_value=12; n.link(d.outputs['View Z Depth'],v.inputs[0]); n.link(v.outputs[0],c.inputs[2])
    else:
        g=n.add('NewGeometry'); s=n.add('SeparateXYZ'); n.link(g.outputs['Normal'],s.inputs[0])
        for i in (0,2): v=n.add('Math'); v.operation='MULTIPLY_ADD'; v.inputs[1].default_value=.5; v.inputs[2].default_value=.5; n.link(s.outputs[i],v.inputs[0]); n.link(v.outputs[0],c.inputs[0 if i==0 else 1])
    return m
for o in bpy.data.objects:
    if o.type=='LIGHT': o.hide_render=True
cam.data.dof.use_dof=False; sc.cycles.samples=1; sc.cycles.use_denoising=False; sc.cycles.max_bounces=0; sc.cycles.filter_width=.01; sc.view_settings.view_transform='Raw'; sc.view_settings.look='None'; sc.world.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
sc.render.resolution_percentage=200
jobs=[j for j in jobs if j[0]!='shade']
for kd in 'an': bpy.context.view_layer.material_override=over(kd); jobs=[j for j in jobs if j[0]=='room' or not any(j[0]==b+e for b in KIT for e in ('-chrome','-gold','-black') if b+e not in KIT)]; shoot(kd,False)
