import sys,os,time; from lib import *; from mathutils import Matrix
style,pose,out=sys.argv[1:4]; MAP=len(sys.argv)>6 and sys.argv[6] in ('map','mapwide'); EMPTY=MAP or len(sys.argv)>6 and sys.argv[6] in ('room','hall'); q=float(sys.argv[4]) if len(sys.argv)>4 else .5
CAM=sys.argv[6] if len(sys.argv)>6 else 'wide'; Q=dict(wide=(1080,1440),torso=(1200,1200),arm=(1200,1000),plates=(1000,1300),walls=(1300,1000),face=(1000,1000),beams=(1400,900),feet=(1300,800),hands=(1300,700),room=(780,1688),hall=(1600,1000),map=(1480,2510),mapwide=(3450,2510)); random.seed(4); RES=tuple(int(v*q)//2*2 for v in Q[CAM]); sc=start(int(sys.argv[5]) if len(sys.argv)>5 else 40,RES); t0=time.time()
S=dict(
 bulb=dict(skin=((.50,.25,.15),(.12,.022,.014),(.14,.06,.035)),cloth=(.15,.01,.02),key=(1,.74,.50),fill=(.75,.35,.3),rim=(1,.42,.16)),
 comic=dict(skin=((.62,.31,.18),(.13,.006,.012),(.12,.045,.03)),cloth=(.22,.01,.025),key=(1,.80,.58),fill=(.9,.25,.12),rim=(1,.35,.15)),
 dim=dict(skin=((.36,.20,.145),(.15,.005,.012),(.08,.04,.035)),cloth=(.10,.006,.014),key=(1,.72,.52),fill=(.42,.26,.6),rim=(1,.22,.15)),
 day=dict(skin=((.50,.25,.15),(.12,.022,.014),(.14,.06,.035)),cloth=(.05,.12,.22),key=(1,.965,.91),fill=(.80,.90,1),rim=(1,.95,.88)),
 stand=dict(skin=((.50,.36,.27),(.13,.022,.018),(.40,.28,.20)),cloth=(.44,.31,.23),key=(1,.80,.60),fill=(.8,.4,.25),rim=(1,.5,.25)))[style]
# the lights-up gym (day): the same room, painted white, pale oak overhead, blue pads, brass where it counts
DAY=dict(wall=(.70,.71,.70),bat=(.72,.73,.72),floor=(.36,.375,.38),iron=(.030,.045,.070),paint=(.62,.64,.65),steel=(.62,.62,.62),vinyl=(.085,.215,.36),rust=(.45,.30,.10),frame=(.50,.33,.115),
    raised=(.62,.43,.15),cord=(.10,.10,.10),brass=(.62,.40,.12),nail=(.50,.40,.24),leather=(.075,.20,.34),tape=(.74,.72,.66),bak=(.40,.24,.11),towel=(.72,.73,.72),silver=(.66,.66,.66),rope=(.50,.36,.16))
WOODS=dict(plank=(((.60,.60,.585),(.74,.74,.72)),(.70,.71,.70),.10),rail=(((.60,.60,.585),(.74,.74,.72)),(.73,.74,.735),.10),beam=(((.36,.225,.115),(.56,.38,.21)),None,.5),roof=(((.58,.56,.52),(.72,.70,.66)),(.71,.71,.69),.12),pale=(((.36,.225,.115),(.56,.38,.21)),None,.5),handle=(((.30,.17,.07),(.48,.30,.14)),None,.5))
if style=='day':
    mat_,woodmat_=mat,woodmat
    def mat(name,col,*a,**k):
        k={**k,'var':min(k.get('var',0),.06)}; a=(a[0],)+a[1:] if a else a
        return mat_(name,DAY.get(name,col),*a,**k)
    def woodmat(name,cols,*a,**k):
        c,pt,wr=WOODS.get(name,(cols,k.get('paint'),k.get('wear',.5))); k.update(paint=pt,wear=wr); return woodmat_(name,c,*a,**k)
wall=mat('wall',(.022,.021,.024),.7,bump=.35,scale=30,var=.5); batten=mat('bat',(.032,.029,.031),.6,bump=.3,scale=40,var=.4)
wood=mat('wood',(.07,.033,.017),.75,bump=.8,scale=35,var=.55); floor=mat('floor',(.022,.022,.024),.42,bump=.5,scale=160,var=.45,spec=.5)
iron=mat('iron',(.02,.02,.022),.45,.6,bump=.5,scale=90,var=.5); paint=mat('paint',(.016,.016,.019),.38,.2,bump=.12,scale=120,var=.4); steel=mat('steel',(.42,.40,.38),.32,1,bump=.1,scale=200)
vinyl=mat('vinyl',(.095,.006,.015),.34,bump=.16,scale=120,var=.25,spec=.55); ink=mat('ink',(.42,.38,.31),.7); rust=mat('rust',(.17,.065,.025),.75,.3,bump=.6,scale=80,var=.5); frame=mat('frame',(.065,.025,.013),.45,bump=.3,scale=60)
cream=mat('cream',(.46,.36,.22),.8); red=mat('red',(.25,.015,.02),.6)
# the room
plank=woodmat('plank',((.022,.014,.010),(.060,.040,.027)),2,.7,.8,paint=(.015,.0145,.017),wear=.36); rail=woodmat('rail',((.030,.016,.010),(.09,.048,.027)),0,.7,.7,paint=(.024,.022,.025),wear=.55)
beamw=woodmat('beam',((.045,.019,.009),(.15,.070,.032)),0,.72,1.0); roofw=woodmat('roof',((.05,.022,.010),(.16,.075,.033)),1,.75,.8)
iron_=mat('iron',(.022,.021,.022),.42,.75,bump=.35,scale=150,var=.45); raised=mat('raised',(.30,.28,.25),.5,.6,bump=.2,scale=200,var=.3)
chrome=mat('chrome',(.62,.61,.60),.2,1,bump=.03,scale=90); silver=mat('silver',(.50,.50,.50),.33,1,bump=.10,scale=160,var=.22); cord=mat('cord',(.012,.011,.011),.5); brass=mat('brass',(.35,.20,.07),.35,1); nail=mat('nail',(.09,.08,.075),.5,.9)
WY=3.16                       # the face of the back wall
# the walls and floor of the Map's gym: ROOM=planks (Papa's garage), brick, hall, concrete or tin. SPACE says which things stand in it
LAYERS=os.environ.get('LAYERS'); EXPORT=os.environ.get('EXPORT'); ROOM=os.environ.get('ROOM','planks'); SPACE=os.environ.get('SPACE','rack'); plain_=mat_ if style=='day' else mat; dk=.42 if style!='day' else 1      # the dark look has the same walls, only deeper
if ROOM!='planks':
    fl=dict(brick=(.045,.047,.05),hall=(.42,.24,.11),concrete=(.035,.037,.04),tin=(.21,.205,.195))[ROOM]; floor=plain_('floor2',[c*dk for c in fl],.55 if ROOM!='hall' else .3,bump=.5 if ROOM!='hall' else .1,scale=160 if ROOM!='tin' else 14,var=.3)
_preshell=set(bpy.data.objects.keys())
box((0,-2,-.05),(7,11,.1),floor,bev=0)
for x in (-1.22,1.22): box((x,-2,.001),(.008,11,.003),paint,bev=0)
for y in (-2.2,.2,2.6): box((0,y,.001),(7,.008,.003),paint,bev=0)
box((0,3.35,1.9),(7,.1,3.8),paint,bev=0); box((-3.2,-2,1.6),(.1,11,3.4),wall,bev=0); box((3.2,-2,1.6),(.1,11,3.4),wall,bev=0)
R_=random.Random(8); x=-2.6 if ROOM=='planks' else 9; seams=[]
while x<2.6:                  # boards of different widths, not quite flush
    w=R_.uniform(.135,.20); y=WY+.02+R_.uniform(0,.006); box((x+w/2,y,1.25),(w-.005,.04,2.5),plank,rot=(0,R_.uniform(-.0015,.0015),0),bev=.0035); seams.append((x,w)); x+=w
if ROOM!='planks':
    Rb=random.Random(3); HEAP={}; hue=lambda c:[v*dk for v in c]
    def slab(c,d,m):      # thousands of these: one mesh for each material
        V,F=HEAP.setdefault(m.name,(m,[],[]))[1:]; n=len(V)
        V+=[(c[0]+a*d[0]/2,c[1]+b*d[1]/2,c[2]+e*d[2]/2) for a in (-1,1) for b in (-1,1) for e in (-1,1)]; F+=[[n+i for i in f] for f in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))]
    def course(put,L,h,w,H,g,mt):
        for j in range(int(H/h)+1):
            u=-L/2-(j%2)*w/2
            while u<L/2: put(u+w/2,(j+.5)*h,w-g,h-g,mt(j,u)); u+=w
    if ROOM=='tin':      # corrugated sheets, a seam every so often, screws along the rails
        tin=plain_('tin',hue((.50,.53,.55)),.42,.75,bump=.25,scale=40,var=.22)
        def sheet(L,put):
            n=int(L/.0095); V=[];F=[]
            for i in range(n+1): u=-L/2+L*i/n; d_=.011*math.sin(u*2*math.pi/.076)-.004*(int((u+L/2)/.76)%2); V+=[put(u,d_,0),put(u,d_,2.5)]
            me=bpy.data.meshes.new('tin'); me.from_pydata(V,[],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)]); me.shade_smooth(); o=bpy.data.objects.new('tin',me); bpy.context.scene.collection.objects.link(o); me.materials.append(tin)
        sheet(6.24,lambda u,d_,z:(u,WY+.012+d_,z)); [sheet(6.4,lambda u,d_,z,s=s:(s*(3.115+d_),u,z)) for s in (-1,1)]
        for z in (.75,1.55):
            for i in range(80): cyl((-3.02+i*.076,WY+.004,z),(-3.02+i*.076,WY-.004,z),.0052,nail,8)
    else:
        bricks=[plain_(f'br{i}',hue(c),.85,bump=.6,scale=70,var=.35) for i,c in enumerate(((.30,.095,.055),(.24,.075,.045),(.36,.13,.075),(.20,.07,.05)))]; mortar=plain_('mortar',hue((.42,.38,.33)),.95,bump=.5,scale=90)
        # the block walls: cream over blue by day, and over deep maroon with the lights down
        over_=plain_('blockcream',(.87,.85,.70) if style=='day' else (.69,.655,.50),.5,bump=.08,scale=60,var=.05); low_=plain_('blockblue',(.045,.12,.21) if style=='day' else (.075,.009,.018),.45,bump=.08,scale=60,var=.08); conc=plain_('conc',hue((.27,.27,.265)),.9,bump=.9,scale=9,var=.45)
        h_,w_,g_,mt_=dict(brick=(.075,.225,.012,lambda j,u:Rb.choice(bricks)),hall=(.20,.40,.008,lambda j,u:low_ if j<6 else over_),concrete=(1.25,1.25,.012,lambda j,u:conc))[ROOM]
        box((0,WY+.045,1.25),(6.4,.04,2.6),mortar,bev=0); box((-3.135,-.0,1.25),(.03,6.6,2.6),mortar,bev=0); box((3.135,0,1.25),(.03,6.6,2.6),mortar,bev=0)
        course(lambda u,z,a,b,m:slab((u,WY+.02+Rb.uniform(0,.006),z),(a,.04,b),m),6.2,h_,w_,2.45,g_,mt_)
        for sd in (-1,1): course(lambda u,z,a,b,m:slab((sd*3.115,u,z),(.04,a,b),m),6.2,h_,w_,2.45,g_,mt_)
        for nm,(m,V_,F_) in HEAP.items(): me=bpy.data.meshes.new(nm); me.from_pydata(V_,[],F_); o=bpy.data.objects.new(nm,me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    if ROOM=='hall':
        oaks=[plain_(f'fp{i}',hue(c),.28,bump=.08,scale=30,var=.3) for i,c in enumerate(((.42,.24,.11),(.36,.20,.09),(.46,.27,.13),(.39,.22,.10),(.33,.18,.08)))]
        for i in range(52): box((-3.05+i*.118,-.5,.0015),(.112,8,.004),oaks[i%5],bev=0)
for s in (-1,1):
    y=-3.0 if ROOM=='planks' else 9
    while y<3.1: w=R_.uniform(.15,.22); box((s*3.13,y+w/2,1.25),(.04,w-.005,2.5),plank,bev=.0035); y+=w
for z in (.085,2.27): box((0,WY-.018,z),(6.2,.036,.14),rail,bev=.005)
for x,w in seams:
    for z in (.085,2.27):
        for dz in (-.035,.035): cyl((x+w/2+R_.uniform(-.02,.02),WY-.037,z+dz),(x+w/2,WY-.034,z+dz),.0045,nail,10)
# trusses: every post and strut lands on timber
BT=2.34; TIES=(-.9,.1,1.6,2.85)
FRONT=[]
for y in TIES:
    tie=beam((-3.1,y,BT+.09),(3.1,y,BT+.09),.075,.18,beamw)
    if y<0: FRONT.append(tie)
    beam((0,y,BT+.18),(0,y,3.62),.07,.12,beamw)
    for s in (-1,1):
        beam((s*3.15,y,BT+.17),(0,y,3.72),.07,.15,beamw); beam((s*.06,y+.0,BT+.20),(s*1.25,y,3.11),.06,.10,beamw)
for x in (-1.9,1.9): beam((x,-2,BT+.21),(x,3.15,BT+.21),.10,.06,beamw)
import math as _m
for s in (-1,1):
    L_=_m.hypot(3.15,1.38); n_=19
    for i in range(n_): k=(i+.5)/n_; o=beam((s*(3.15-3.15*k),-2.5,BT+.26+1.38*k+.02),(s*(3.15-3.15*k),3.3,BT+.26+1.38*k+.02),L_/n_-.006,.022,beamr:=roofw); o.rotation_euler.rotate_axis('X',-s*_m.atan2(1.38,3.15))
# bare bulbs: a cable clipped along the underside of a tie beam, a lampholder screwed to the beam, a short drop
def bulb(x,y,z,col,e):
    cyl((x,y,BT-.022),(x,y,BT+.002),.034,paint,28,.003); cyl((x,y,BT-.045),(x,y,BT-.02),.012,brass,16)
    cyl((x,y,z+.085),(x,y,BT-.03),.0042,cord,10); cyl((x,y,z+.048),(x,y,z+.092),.0185,cord,24,.003); cyl((x,y,z+.036),(x,y,z+.050),.0165,brass,20)
    V=[];F=[];pr=[(.0005,-.040),(.014,-.0375),(.026,-.030),(.0345,-.016),(.0365,-.002),(.033,.012),(.025,.025),(.0175,.034),(.0150,.042)]; sg=36
    for i in range(sg):
        a=2*math.pi*i/sg; V+=[(r*math.cos(a),r*math.sin(a),h) for r,h in pr]
    k=len(pr); F=[(i*k+j,((i+1)%sg)*k+j,((i+1)%sg)*k+j+1,i*k+j+1) for i in range(sg) for j in range(k-1)]
    me=bpy.data.meshes.new('b'); me.from_pydata(V,[],F); me.shade_smooth(); o=bpy.data.objects.new('b',me); o.location=(x,y,z); bpy.context.collection.objects.link(o); me.materials.append(mat('glow',col,emit=e)); o.visible_shadow=False
def cable(y,xs,half=3.0):
    cu=bpy.data.curves.new('cable','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0042; sp=cu.splines.new('BEZIER'); pts=[]; x=-half
    while x<=half: pts.append(x); x+=.5
    pts=sorted(set(round(p,3) for p in pts if min(abs(p-q) for q in xs)>.12)|set(xs)); sp.bezier_points.add(2*len(pts)-2)
    for i,p in enumerate(pts):
        sp.bezier_points[2*i].co=(p,y-.041,BT+.03)
        if i<len(pts)-1: sp.bezier_points[2*i+1].co=((p+pts[i+1])/2,y-.042,BT+.012)
        box((p,y-.041,BT+.03),(.012,.012,.018),nail,bev=.001)
    for b_ in sp.bezier_points: b_.handle_left_type=b_.handle_right_type='AUTO'
    o=bpy.data.objects.new('cable',cu); bpy.context.collection.objects.link(o); cu.materials.append(cord)
    for p in xs: cyl((p,y-.041,BT+.03),(p,y-.030,BT-.012),.0042,cord,8)
B={'bulb':1,'comic':1.15,'dim':.45,'stand':.75,'day':.55}[style]
for x,y,z,c,e in ((-1.02,1.6,2.10,(1,.42,.12),46),(.86,1.6,2.13,(1,.62,.32),34),(-.22,2.85,2.19,(1,.5,.2),28))+(((-2.35,1.6,2.12,(1,.46,.15),34),(2.40,1.6,2.12,(1,.55,.24),34)) if MAP else ()):
    bulb(x,y,z,c,e*B); light('POINT',(x,y,z-.02),(0,0,0),62*B*(.5 if abs(x)>2 else 1 if x>-.5 else 1.25),c,.05)
cable(1.6,[-2.35,-1.02,.86,2.40] if MAP else [-1.02,.86]); cable(2.85,[-.22])
GYM=os.environ.get('GYM')
if GYM:      # one connected gym: gym.py puts up the whole building instead of this one box
    for o in [o for o in bpy.data.objects if o.name not in _preshell]: bpy.data.objects.remove(o,do_unlink=True)
    FRONT=[]
# a barbell the way they are made: thin shaft, shoulder, thick sleeve; plates slide up against the shoulder
def bar(y,z,cx,half,lbs,sleeve=.26):
    cyl((cx-half,y,z),(cx+half,y,z),.0145,chrome,28)
    for s in (-1,1):
        X=cx+s*half; cyl((X,y,z),(X+s*.018,y,z),.036,chrome,36,.003); cyl((X,y,z),(X+s*(.018+sleeve),y,z),.0245,chrome,36,.003); t=.018
        for j,lb in enumerate(lbs): disc((X+s*(t+TH[lb]/2+.0005),y,z),(s,0,0),lb,iron_,raised,spin=.6*j+.3*s); t+=TH[lb]+.001
        cyl((X+s*t,y,z),(X+s*(t+.022),y,z),.034,nail,32,.003)      # collar
# ---- where things stand on the floor (across, back). CHECK=1 makes sure no two of them touch, and draws the room from above
SPOT=dict(rack=(1.20,1.55),bench=(.90,.38),tree=(-.93,.50),floorbar=1.15,bells=((-.60,-.36,.35),(-.50,-.66,.10)),kettles=((.44,-.42,.085),),bag=(-1.62,1.9))
THINGS={}
# Each object is marked once it has been seen, on the object itself: not by its name, as Blender gives the
# name of a deleted object to the next new one, and such a new object (a plate of the deadlift bar, Dec 22)
# would be taken for an old one and left out of its thing.
def thing(name):      # everything made since the last call belongs to this one
    new=[o for o in bpy.data.objects if not o.get('_seen') and o.type in ('MESH','CURVE','FONT')]
    for o in bpy.data.objects: o['_seen']=1
    if name: THINGS[name]=new
thing(None)
# power rack, back right, with the bar sitting in its hooks
if not MAP:
    RX,RB=SPOT['rack']
    for x in (RX,RX+1.1):
        for y in (RB,RB+1): box((x,y,1.1),(.07,.07,2.2),paint)
        box((x,RB+.5,2.165),(.07,.93,.07),paint); box((x,RB+.5,.035),(.07,1.3,.07),paint)
    for y in (RB,RB+1): box((RX+.55,y,2.165),(1.03,.07,.07),paint)
    for x in (RX,RX+1.1):
        for i in range(17): cyl((x,RB-.0345,.35+.1*i),(x,RB-.037,.35+.1*i),.013,nail,16)
        box((x,RB-.065,1.245),(.05,.075,.035),nail); box((x,RB-.098,1.277),(.05,.012,.06),nail); box((x,RB-.040,1.28),(.06,.010,.16),nail)
    bar(RB-.0725,1.277,RX+.55,.655,(45,45),.20); thing('rack')
# maroon bench, turned to us, right
def bench(x,y,rot,inc=.9):
    e=bpy.data.objects.new('e',None); bpy.context.collection.objects.link(e); P=[]
    P.append(box((0,-.30,.44),(.29,.36,.075),vinyl,bev=.02)); b=box((0,.0,.0),(.29,.80,.075),vinyl,bev=.02); b.location=(0,-.08+.40*math.cos(inc),.45+.40*math.sin(inc)); b.rotation_euler=(inc,0,0); P.append(b)
    P+= [box((0,.06,.22),(.06,1.15,.06),paint),box((0,-.48,.04),(.46,.06,.06),paint),box((0,.62,.04),(.56,.06,.06),paint),beam((0,-.42,.06),(0,-.25,.40),.06,.05,paint),beam((0,.58,.06),(0,.16,.42),.06,.05,paint),beam((0,.45,.22),(0,.27,.72),.05,.04,paint)]
    for o in P: o.parent=e
    e.location=(x,y,0); e.rotation_euler=(0,0,rot)
if not MAP: bench(*SPOT['bench'],math.radians(-38)); thing('bench')
# plate tree, left: pegs point at us and every plate sits on one
def tree(x,y):
    box((x,y,.68),(.07,.07,1.36),paint); box((x,y-.02,.025),(.46,.62,.05),paint)
    for z,lb,k in ((.37,45,4),(.82,35,4),(1.20,25,3)):
        cyl((x,y,z),(x,y-.30,z),.0240,chrome,32,.003); cyl((x,y-.030,z),(x,y-.052,z),.040,nail,32,.003); t=.053
        for j in range(k): disc((x,y-t-TH[lb]/2,z),(0,-1,0),lb,iron_,raised,spin=(.5*j if j<k-1 else {45:-.12,35:.1,25:-.06}[lb])); t+=TH[lb]+.001
if not MAP: tree(*SPOT['tree']); thing('plate tree')
# two plates leaning on the back wall, side by side with air between them
def lean(x,lb,spin=0):
    th=math.atan(.24); r=RAD[lb]; h=TH[lb]/2; disc((x,WY-.037-(r*math.sin(th)+h*math.cos(th)),r*math.cos(th)+h*math.sin(th)),(0,-math.cos(th),math.sin(th)),lb,iron_,raised,spin)
if not MAP: lean(-.56,45,.15); thing('wall plate 1'); lean(-.02,35,-.1); thing('wall plate 2'); lean(.50,45,-.2); thing('wall plate 3')
# one jump rope over a hook
def rope(x,z,WY=WY):      # WY: the face of what it hangs on
    lea=mat('rope',(.20,.11,.05),.55,bump=.3,scale=300); hnd=woodmat('handle',((.12,.05,.02),(.25,.12,.05)),2,.4,.2)
    cyl((x,WY,z),(x,WY-.085,z),.007,nail,14); cyl((x,WY-.085,z-.002),(x,WY-.085,z+.022),.007,nail,14); cyl((x,WY+.001,z),(x,WY-.006,z),.022,nail,24)
    cu=bpy.data.curves.new('rope','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0055; cu.bevel_resolution=4
    def run(P):
        sp=cu.splines.new('NURBS'); sp.points.add(len(P)-1); sp.use_endpoint_u=True; sp.order_u=4
        for p,q in zip(sp.points,P): p.co=(*q,1)
    top=z+.0125
    for j,(w,h) in enumerate(((.060,.40),(.078,.46),(.094,.50))):
        y=WY-.022-.014*j; run([(x,y,top),(x,y,top),(x+.012,y,top),(x+w*.55,y,top-h*.22),(x+w,y,top-h*.62),(x+w*.8,y,top-h*.93),(x,y,top-h*1.03),(x-w*.8,y,top-h*.93),(x-w,y,top-h*.62),(x-w*.55,y,top-h*.22),(x-.012,y,top),(x,y,top),(x,y,top)])
    y=WY-.066; run([(x-.034,y,z-.56),(x-.034,y,z-.4),(x-.026,y,z-.15),(x-.014,y,top-.004),(x,y,top),(x,y,top),(x+.014,y,top-.004),(x+.026,y,z-.15),(x+.036,y,z-.36),(x+.036,y,z-.50)])
    o=bpy.data.objects.new('rope',cu); bpy.context.collection.objects.link(o); cu.materials.append(lea)
    for s,l in ((-.034,.55),(.036,.49)): cyl((x+s,y,z-l),(x+s,y,z-l-.135),.0135,hnd,24,.004); cyl((x+s,y,z-l+.004),(x+s,y,z-l-.012),.0145,brass,24,.002)
if not MAP: rope(-.70,1.36); thing('rope')
# pictures
def pic(k,x,z,w,h):
    f=os.path.abspath(f'pic-{k}.png')
    if not os.path.exists(f): return
    fw=.035; y=WY-.016
    for s in (-1,1): box((x+s*(w/2+fw/2),y,z),(fw,.032,h+2*fw),frame,bev=.005); box((x,y,z+s*(h/2+fw/2)),(w+.002,.032,fw),frame,bev=.005)
    bpy.ops.mesh.primitive_plane_add(size=1,location=(x,WY-.010,z),rotation=(math.pi/2,0,0)); o=bpy.context.object; o.scale=(w+.004,h+.004,1)
    m=mat('p'+k,(1,1,1),.28,spec=.35); n=NT(m); im=n.add('TexImage'); im.image=bpy.data.images.load(f); n.link(im.outputs[0],n.n['Principled BSDF'].inputs['Base Color']); o.data.materials.append(m)
def flag(k,x,z,w,h):
    f=os.path.abspath(f'pic-{k}.png')
    if not os.path.exists(f): return
    nx,nz=90,60; V=[];F=[]; U_=[]
    for j in range(nz+1):
        for i in range(nx+1):
            a,b_=i/nx,j/nz; e=4*a*(1-a); sag=.022*e*(b_**2)-.006*e*(1-b_); hold=min(1,min(math.hypot(a-p,(b_-q)*h/w) for p in (0,1) for q in (0,1))*4)
            yy=.010+hold*(.010+.007*math.sin(a*17+b_*3)*(1-b_*.4)+.004*math.sin(a*31-b_*6)+.004*math.sin(b_*9+a*4)); pull=.010*math.sin(math.pi*b_)
            V.append((x+(a-.5)*(w-2*pull),WY-yy,z+(b_-.5)*h-sag)); U_.append((a,b_))
    F=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)]
    me=bpy.data.meshes.new('flag'); me.from_pydata(V,[],F); ul=me.uv_layers.new(); 
    for lp in me.loops: ul.data[lp.index].uv=U_[lp.vertex_index]
    me.shade_smooth(); o=bpy.data.objects.new('flag',me); bpy.context.collection.objects.link(o); m=mat('f'+k,(1,1,1),.8,bump=.15,scale=900,spec=.15); n=NT(m); im=n.add('TexImage'); im.image=bpy.data.images.load(f); n.link(im.outputs[0],n.n['Principled BSDF'].inputs['Base Color']); me.materials.append(m)
    for p in (-1,1):
        for q_ in (-1,1): cyl((x+p*(w/2-.014),WY,z+q_*(h/2-.014)),(x+p*(w/2-.014),WY-.016,z+q_*(h/2-.014)),.0075,brass,20,.001)
if MAP: pass
else: pic('boxing',-1.10,1.76,.60,.46); flag('flag',1.035,1.88,.48,.31); pic('levrone',.78,1.27,.32,.43)
# ---- more of the gym (Dec 19): a heavy bag on a chain, a shop clock, a shelf with Papa's radio, a kettlebell, a towel
leather=mat('leather',(.085,.014,.014),.42,bump=.35,scale=60,var=.4,spec=.5); tape=mat('tape',(.30,.27,.22),.8,bump=.2,scale=200); bak=mat('bak',(.05,.018,.008),.35,bump=.12,scale=90,var=.35); cloth_=mat('towel',(.42,.38,.31),.95,bump=.9,scale=260,var=.12)
def bag(x,y,top=1.78,h=.98,r=.165):
    for a in range(4):
        q=math.pi/4+a*math.pi/2; cyl((x+r*.86*math.cos(q),y+r*.86*math.sin(q),top),(x,y,top+.24),.006,nail,10); 
    n_=11
    for i in range(n_):      # the chain, link by link
        z=top+.25+i*(BT-top-.27)/n_; d=.012; e=(d,0) if i%2 else (0,d); cyl((x-e[0],y-e[1],z),(x-e[0],y-e[1],z+.034),.0042,nail,8); cyl((x+e[0],y+e[1],z),(x+e[0],y+e[1],z+.034),.0042,nail,8)
    cyl((x,y,top-h),(x,y,top),r,leather,64,.03)
    for z in (top-.05,top-h+.06): cyl((x,y,z-.012),(x,y,z+.012),r+.004,bak,64,.004)
    for z in (top-h*.42,top-h*.48,top-h*.54): cyl((x,y,z-.026),(x,y,z+.026),r+.003,tape,64,.003)
def clock(x,z,r=.13):
    y=WY-.012; cyl((x,y+.012,z),(x,y-.030,z),r,paint,64,.008); cyl((x,y-.026,z),(x,y-.0315,z),r*.90,cream,64)
    for i in range(12): a=i*math.pi/6; l=.022 if i%3==0 else .012; beam((x+math.sin(a)*(r*.84),y-.033,z+math.cos(a)*(r*.84)),(x+math.sin(a)*(r*.84-l),y-.033,z+math.cos(a)*(r*.84-l)),.005,.002,paint)
    for a,l,w_ in ((5.02,r*.48,.009),(1.32,r*.70,.006)): beam((x,y-.035,z),(x+math.sin(a)*l,y-.035,z+math.cos(a)*l),w_,.002,paint)
    cyl((x,y-.030,z),(x,y-.039,z),.008,red,20)
def shelf(x,z,w=.62):
    box((x,WY-.10,z),(w,.20,.028),rail,bev=.004)
    for s in (-1,1): beam((x+s*(w/2-.07),WY-.01,z-.13),(x+s*(w/2-.07),WY-.16,z-.012),.022,.022,paint); box((x+s*(w/2-.07),WY-.008,z-.08),(.022,.012,.15),paint)
    X=x-.07; Z=z+.014; box((X,WY-.10,Z+.085),(.27,.11,.17),bak,bev=.022); box((X-.045,WY-.157,Z+.085),(.145,.004,.115),cream,bev=.002)      # the radio
    for i in range(9): box((X-.045,WY-.160,Z+.037+.012*i),(.135,.004,.004),bak,bev=0)
    cyl((X+.085,WY-.154,Z+.055),(X+.085,WY-.172,Z+.055),.020,brass,28,.003); cyl((X+.085,WY-.154,Z+.115),(X+.085,WY-.160,Z+.115),.027,cream,28,.002); cyl((X+.10,WY-.06,Z+.16),(X+.20,WY-.05,Z+.40),.0022,chrome,8)
    cyl((x+.16,WY-.10,Z),(x+.16,WY-.10,Z+.085),.042,steel,40,.004); cyl((x+.245,WY-.10,Z),(x+.245,WY-.10,Z+.07),.030,red,32,.004)
def kettle(x,y,r=.095):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=48,ring_count=28,location=(x,y,r*.9)); o=bpy.context.object; o.scale=(1,1,.93); bpy.ops.object.shade_smooth(); o.data.materials.append(iron_)
    cu=bpy.data.curves.new('kh','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0165; cu.bevel_resolution=6; sp=cu.splines.new('NURBS'); P_=[(x-.062,y,r*1.45),(x-.075,y,r*2.05),(x-.055,y,r*2.60),(x+.055,y,r*2.60),(x+.075,y,r*2.05),(x+.062,y,r*1.45)]; sp.points.add(5); sp.use_endpoint_u=True; sp.order_u=4
    for p,q in zip(sp.points,P_): p.co=(*q,1)
    o=bpy.data.objects.new('kh',cu); bpy.context.collection.objects.link(o); cu.materials.append(iron_)
thing('pictures')
if MAP: pass
else: bag(*SPOT['bag']); thing('bag'); clock(-.50,2.02,.12); thing('clock')
for i_,k_ in enumerate([] if MAP else SPOT['kettles']): kettle(*k_); thing(f'kettlebell {i_+1}')
# two silver dumbbells by his feet
def bell(x,y,rot,r=.068):
    c_,s_=math.cos(rot),math.sin(rot); P=lambda t:(x+c_*t,y+s_*t,r)
    cyl(P(-.075),P(.075),.0135,silver,28); cyl(P(-.045),P(.045),.0160,nail,28,.003)
    for k in (-1,1):
        cyl(P(k*.060),P(k*.068),.026,silver,32,.002)
        for j,q_ in enumerate((.86,1,1,.86)): cyl(P(k*(.068+.0235*j)),P(k*(.0910+.0235*j)),r*q_,silver,56,.004)
        cyl(P(k*.160),P(k*.168),.020,nail,6,.002)
for i_,k_ in enumerate([] if MAP else SPOT['bells']): bell(*k_); thing(f'dumbbell {i_+1}')
# a loaded bar on the floor behind him
if not MAP: bar(SPOT['floorbar'],.225,0,.60,(45,45),.16); thing('floor bar')
# ==== the gym behind him on the Map (round 6): a rack framing him, and the rest of it out to the sides,
# where a wide screen can see it. One thing per line, so moving something is changing two numbers.
wood2=woodmat('pale',((.10,.05,.022),(.24,.13,.06)),0,.6,1.0)
def rack(cx,cy,w,d=1.0,h=2.18,bz=1.42,lbs=(45,45,35),barred=True):
    a,b=cx-w/2,cx+w/2
    for x in (a,b):
        for y in (cy,cy+d): box((x,y,h/2),(.075,.075,h),paint)
        box((x,cy+d/2,h-.035),(.075,d-.07,.075),paint); box((x,cy+d/2,.035),(.075,d+.34,.07),paint)
        for i in range(17): cyl((x,cy-.037,.35+.1*i),(x,cy-.040,.35+.1*i),.013,nail,16)
        box((x,cy+d/2,.78),(.05,d-.07,.05),paint)
    for y in (cy,cy+d): box((cx,y,h-.035),(w-.07,.075,.075),paint)
    box((cx,cy+d,.06),(w-.07,.075,.10),paint)
    if barred:
        for x in (a,b): box((x,cy-.065,bz-.032),(.05,.075,.035),nail); box((x,cy-.098,bz),(.05,.012,.06),nail)
        if lbs: bar(cy-.0725,bz,cx,w/2+.045,lbs,.24)
def dbrack(cx,cy,w,tiers=(.24,.54,.84),n=5):      # angled shelves of silver dumbbells, ends toward us
    paint=iron if style=='day' else globals()['paint']      # dark by day, or it is lost against the white wall
    for s in (-1,1):
        box((cx+s*w/2,cy,.50),(.05,.06,1.0),paint); box((cx+s*w/2,cy,.025),(.06,.46,.05),paint)
    for z in tiers:
        for dy in (-.09,.09): box((cx,cy+dy,z+dy*.45),(w,.035,.035),paint)
        for i in range(n):
            x=cx-w/2+.05+(w-.10)*(i+.5)/n; r=.052+.011*i/n; z0=z+r+.012
            p=lambda t:(x,cy+t,z0+t*.45)
            cyl(p(-.07),p(.07),.014,silver,20)
            for k in (-1,1):
                for j,q in enumerate((.86,1,1,.86)): cyl(p(k*(.062+.022*j)),p(k*(.083+.022*j)),r*q,silver,40,.003)
                cyl(p(k*.150),p(k*.158),.017,nail,6,.002)
def legpress(cx,cy,w=.74,h=1.95):      # the old kind: on your back, pushing straight up
    for x in (cx-w/2,cx+w/2):
        for y in (cy-.28,cy+.28): cyl((x,y,0),(x,y,h),.024,steel,28)
        box((x,cy,h),(.07,.68,.07),paint); box((x,cy,.035),(.07,.95,.07),paint)
    box((cx,cy-.28,h),(w,.07,.07),paint); box((cx,cy+.28,h),(w,.07,.07),paint)
    z=1.08; box((cx,cy,z),(w+.10,.66,.05),paint,bev=.01); box((cx,cy-.02,z-.035),(w-.16,.50,.025),rust)
    for x in (cx-w/2,cx+w/2):
        for y in (cy-.28,cy+.28): cyl((x,y,z-.07),(x,y,z+.10),.042,paint,24,.003)
    for s in (-1,1):
        X=cx+s*(w/2+.05); cyl((X,cy,z+.07),(X+s*.30,cy,z+.07),.024,chrome,24); box((X-s*.02,cy,z+.05),(.06,.10,.14),paint); t=.02
        for lb in (45,45,45): disc((X+s*(t+TH[lb]/2),cy,z+.07),(s,0,0),lb,iron_,raised,spin=.4*s); t+=TH[lb]+.001
    b=box((cx,cy-.10,.15),(.42,.72,.09),vinyl,bev=.025); b.rotation_euler=(.10,0,0); h_=box((cx,cy-.56,.22),(.34,.22,.08),vinyl,bev=.025); h_.rotation_euler=(-.45,0,0); box((cx,cy-.1,.07),(.10,1.0,.07),paint)
def cable_(cx,cy,w=.42,h=2.16):
    for x in (cx-w/2,cx+w/2): box((x,cy,h/2),(.06,.08,h),paint); cyl((x+(.07 if x<cx else -.07),cy,.08),(x+(.07 if x<cx else -.07),cy,h-.05),.010,chrome,16)
    box((cx,cy,h),(w+.06,.10,.08),paint); box((cx,cy,.04),(w+.10,.55,.08),paint)
    for i in range(15): box((cx,cy,.14+.052*i),(w-.10,.12,.046),iron_,bev=.005)
    cyl((cx,cy,.9),(cx,cy,h-.08),.004,chrome,8); cyl((cx-.015,cy-.30,h-.02),(cx+.015,cy-.30,h-.02),.062,paint,32,.004); beam((cx,cy,h),(cx,cy-.34,h),.05,.07,paint)
    cyl((cx,cy-.362,h-.03),(cx,cy-.362,1.62),.004,chrome,8); beam((cx-.26,cy-.362,1.60),(cx+.26,cy-.362,1.60),.026,.026,chrome)
    for s in (-1,1): beam((cx+s*.25,cy-.362,1.60),(cx+s*.40,cy-.362,1.52),.028,.028,cord)
def preacher(x,y,rot):
    e=bpy.data.objects.new('e',None); bpy.context.collection.objects.link(e); L=[]
    p=box((0,-.12,.80),(.56,.36,.07),vinyl,bev=.02); p.rotation_euler=(.82,0,0); L.append(p); L.append(box((0,.42,.46),(.34,.30,.07),vinyl,bev=.02))
    L+=[beam((0,0,.06),(0,0,.74),.07,.07,paint),beam((0,.42,.06),(0,.42,.43),.07,.07,paint),box((0,.2,.04),(.07,1.0,.07),paint),box((0,-.28,.04),(.56,.07,.07),paint),box((0,.66,.04),(.46,.07,.07),paint)]
    for s in (-1,1): L.append(beam((s*.24,-.26,.62),(s*.24,-.34,.78),.03,.03,paint))
    for o in L: o.parent=e
    e.location=(x,y,0); e.rotation_euler=(0,0,rot)
    c_,s_=math.cos(rot),math.sin(rot); q=lambda a,b,z:(x+c_*a-s_*b,y+s_*a+c_*b,z); cyl(q(-.55,-.35,.80),q(.55,-.35,.80),.013,chrome,20)
    for s in (-1,1): disc(q(s*.47,-.35,.80),(s*c_,s*s_,0),25,iron_,raised,spin=.3)
def calf(cx,cy,w=.62,h=1.72):
    for x in (cx-w/2,cx+w/2): box((x,cy+.2,h/2),(.06,.06,h),paint); box((x,cy,.035),(.06,.8,.07),paint)
    box((cx,cy+.2,h),(w+.06,.06,.06),paint); box((cx,cy-.12,.10),(w-.06,.16,.14),wood2,bev=.01)
    for s in (-1,1): b=box((cx+s*.15,cy-.04,1.42),(.13,.30,.10),vinyl,bev=.03); beam((cx+s*.15,cy+.22,1.50),(cx+s*.15,cy-.18,1.49),.04,.05,paint)
    beam((cx,cy+.2,1.50),(cx,cy+.62,1.50),.05,.06,paint); disc((cx+.05,cy+.55,1.44),(1,0,0),45,iron_,raised); disc((cx-.05,cy+.55,1.44),(-1,0,0),45,iron_,raised)
def towel(x,y,z,w=.16,l=.34):      # thrown over the bar: down the front, down the back
    V=[];F=[];n=14;m=40
    for j in range(m+1):
        t=j/m*2-1
        for i in range(n+1):
            a=i/n-.5; fold=.006*math.sin(a*19+t*2)+.004*math.sin(a*41)
            s=abs(t)*l; y_=(.019+fold*min(1,s*9))*(-1 if t<0 else 1) if s>.03 else .019*math.sin(t*l/.03*math.pi/2)
            V.append((x+a*w*(1-.10*min(1,s*3)),y+y_,z+(.019*math.cos(min(1,s/.03)*math.pi/2))-max(0,s-.03)*(1 if t<0 else .8)))
    F=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(m) for i in range(n)]
    me=bpy.data.meshes.new('towel'); me.from_pydata(V,[],F); me.shade_smooth(); o=bpy.data.objects.new('towel',me); bpy.context.collection.objects.link(o); me.materials.append(cloth_); k=o.modifiers.new('s','SOLIDIFY'); k.thickness=.006
def rack_things(earn=True):      # Papa's corner: everything in it, and with earn the things that wait to be earned
    thing(None)
    rack(0,1.55,1.16,bz=1.46,lbs=None); thing('rack')
    bar(1.4775,1.46,0,1.16/2+.045,(45,35),.24); thing('bar'); towel(.40,1.4775,1.46); thing('towel')
    dbrack(-1.10,2.86,.86); thing('dumbbell rack')
    lean(.42,45,.2); thing('wall plate 1'); lean(.86,35,-.1); thing('wall plate 2')
    tree(2.78,.62); thing('plate tree')
    bench(.66,-.95,math.radians(-158)); thing('bench')
    bell(-.46,-.55,.5); thing('dumbbell'); kettle(-.62,.12,.085); thing('kettlebell')
    legpress(1.98,1.75); thing('leg press'); cable_(-2.02,2.60); thing('cables'); calf(-2.52,1.22); thing('calf raise')
    preacher(-1.95,.10,math.radians(25)); thing('preacher curl'); bag(1.28,2.55,1.62,.92,.15); thing('bag')
    lean(-.05,45,.5); thing('wall plate 3'); kettle(1.42,.55,.095); thing('kettlebell 2'); bell(1.55,.05,1.0); thing('dumbbell 2')
    # the wall: old photographs hung wherever there was room (across, up, width; None keeps the picture's shape)
    for k,x,z,w in (('boxing',-1.06,1.93,.44),('ph-side-chest',-.40,1.955,.20),('ph-victory',0,1.985,.175),('ph-back',.40,1.955,.20),('levrone',.92,1.90,.26),
                    ('ph-archer',-1.10,1.45,.20),('ph-lat-spread',-.46,1.43,.185),('ph-triceps',-.16,1.43,.17),('ph-kneel',.14,1.43,.17),('ph-biceps',.45,1.43,.20),
                    ('ph-vacuum',-1.46,1.93,.19),('ph-atlas',-1.42,1.46,.18),('ph-thighs',1.72,1.95,.20),('ph-mantis',2.62,1.50,.20)):
        im=bpy.data.images.load(os.path.abspath(f'pic-{k}.png')); pic(k,x,z,w,w*im.size[1]/im.size[0])
    flag('flag',2.28,1.93,.56,.36); clock(1.24,2.06,.09); shelf(3.05 if GYM else -2.35,1.62,.56); thing('wall'); rope(-.583,1.25,1.55-.036); thing('rope')      # on the left post of the rack, as the gloves are on the right one
    # what can be earned (app/gym.js): the places that wait for it, and the things. They are only seen in their own pictures (LAYERS)
    if (LAYERS or EXPORT) and earn:
        gx,gz=.583,.745; gy=1.55-.036      # a peg on the front of the right rack post, below his hand
        cyl((gx,gy,gz),(gx,gy-.05,gz+.006),.006,chrome,16); cyl((gx,gy-.05,gz+.006),(gx,gy-.054,gz+.0065),.011,chrome,20); thing('peg')
        px,pz,pw=-.40,.80,.155; ph=pw*1.35
        fw=.035; y=WY-.016
        for s_ in (-1,1): box((px+s_*(pw/2+fw/2),y,pz),(fw,.032,ph+2*fw),frame,bev=.005); box((px,y,pz+s_*(ph/2+fw/2)),(pw+.002,.032,fw),frame,bev=.005)
        thing('frame'); box((px,WY-.006,pz),(pw+.004,.008,ph+.004),mat('backing',(.30,.21,.12),.9,bump=.3,scale=300,var=.1)); thing('backing')
        bpy.ops.mesh.primitive_plane_add(size=1,location=(px,WY-.012,pz),rotation=(math.pi/2,0,0)); o=bpy.context.object; o.scale=(pw+.004,ph+.004,1); m=mat('p_earned',(1,1,1),.28,spec=.35); n=NT(m); im=n.add('TexImage'); im.image=bpy.data.images.load(os.path.abspath('pic-ph-earned.png')); n.link(im.outputs[0],n.n['Principled BSDF'].inputs['Base Color']); o.data.materials.append(m); thing('photo')
        # a cup on a wooden block, between his leg and the rack
        tx,ty=-.43,.95; box((tx,ty,.05),(.20,.20,.10),wood2,bev=.008); box((tx,ty-.101,.05),(.09,.004,.035),brass,bev=.001); thing('block')
        def turned(pr,m_,sg=56):
            V=[(r*math.cos(2*math.pi*i/sg),r*math.sin(2*math.pi*i/sg),h) for i in range(sg) for r,h in pr]; k_=len(pr)
            F=[(i*k_+j,((i+1)%sg)*k_+j,((i+1)%sg)*k_+j+1,i*k_+j+1) for i in range(sg) for j in range(k_-1)]
            me=bpy.data.meshes.new('cup'); me.from_pydata(V,[],F); me.shade_smooth(); o=bpy.data.objects.new('cup',me); o.location=(tx,ty,.10); bpy.context.collection.objects.link(o); me.materials.append(m_)
        turned([(.0005,.0),(.062,.0),(.062,.018),(.050,.026),(.024,.036),(.014,.060),(.012,.085),(.021,.095),(.021,.104),(.012,.114),(.014,.130),(.034,.146),(.058,.172),(.071,.205),(.078,.245),(.084,.285),(.090,.290),(.090,.297),(.079,.297),(.070,.245),(.050,.18),(.0005,.150)],chrome)
        for s_ in (-1,1):
            cu=bpy.data.curves.new('ear','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0062; cu.bevel_resolution=5; sp=cu.splines.new('NURBS'); sp.points.add(5); sp.use_endpoint_u=True; sp.order_u=4
            for p,q_ in zip(sp.points,((.078,.270),(.118,.285),(.135,.245),(.112,.200),(.080,.190),(.060,.180))): p.co=(tx+s_*q_[0],ty,.10+q_[1],1)
            o=bpy.data.objects.new('ear',cu); bpy.context.collection.objects.link(o); cu.materials.append(chrome)
        thing('cup')
        if True:
            with bpy.data.libraries.load(os.path.abspath('gloves.blend')) as (src,dst): dst.objects=[n for n in src.objects if src.objects]
            K=.074; M=Matrix.Translation((gx,gy-.052,gz-1.42*K+.004))@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Scale(K,4)
            G=[o for o in dst.objects if o and o.type in ('MESH','CURVE')]
            for o in G: bpy.context.collection.objects.link(o)
            bpy.context.view_layer.update()
            for o in G: o.matrix_world=M@o.matrix_world
            bpy.context.view_layer.update(); thing('gloves')
if MAP and SPACE!='rack': thing(None); exec(open('machines.py').read()); spaces(SPACE)
elif MAP:
    rack_things()
if GYM: exec(open('gym.py').read())
if EXPORT: exec(open('export.py').read()); sys.exit()      # the whole gym as real 3D, for the app and for videos (export.py)
if os.environ.get('CHECK'):
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); box((0,0,.9),(.62,.40,1.8),red); thing('him')
    def tree_of(objs):
        V=[];F=[]
        for o in objs:
            e=o.evaluated_get(dg); me=e.to_mesh(); n=len(V)
            if me: V+=[o.matrix_world@v.co for v in me.vertices]; F+=[[n+i for i in p.vertices] for p in me.polygons]; e.to_mesh_clear()
        return (BVHTree.FromPolygons(V,F),V) if F else None
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); T={k:t for k,v in THINGS.items() if (t:=tree_of(v))}; bad=0; near=[]
    for i,a in enumerate(T):
        for b in list(T)[i+1:]:
            if T[a][0].overlap(T[b][0]): print('TOUCHING:',a,'and',b); bad+=1
            else: gap=min(T[b][0].find_nearest(v)[3] for v in T[a][1][::7]); near.append((gap,a,b))
    print('touching pairs:',bad,'| closest:',', '.join(f'{a} to {b} {g*100:.0f} cm' for g,a,b in sorted(near)[:6]))
    if os.environ['CHECK']!='top': sys.exit(bad>0)
    cd=bpy.data.cameras.new('top'); cd.type='ORTHO'; cd.ortho_scale=TOP[2] if GYM else 6.8; c_=bpy.data.objects.new('top',cd); c_.location=(TOP[0],TOP[1],2.28) if GYM else (0,1.1,2.28); bpy.context.collection.objects.link(c_); sc.camera=c_; light('AREA',(0,-1,2.25),(0,1.2,0),160,(1,.9,.8),2)
    sc.render.resolution_x,sc.render.resolution_y=1000,900; sc.cycles.samples=24; sc.view_settings.exposure=1.5; sc.render.filepath=os.path.abspath(out+'-top.png'); bpy.ops.render.render(write_still=True); sys.exit(bad>0)
# him
D=S; skin=clay('clay',D['skin'][0],D['skin'][1],D['skin'][2],sss=.06,amount={'bulb':.85,'comic':1,'dim':1,'stand':.75,'day':.85}[style],grain=.16,rough=.47)
lift=0
if not EMPTY: f,t=figure(pose,skin,trunks(D['cloth']))
if style=='stand':
    lift=.09; f.location.z=t.location.z=lift; bx=mat('base',(.16,.075,.035),.5,bump=.5,scale=25,var=.4); box((0,0,.045),(.98,.72,.09),bx,bev=.012)
# the light: one hard key up and to the left like a bare bulb, a low warm bounce, a rim from behind
k={'bulb':1,'comic':.95,'dim':.5,'stand':.95,'day':.9}[style]
light('AREA',(-2.0,-1.75,2.28) if style=='dim' else (-2.35,-.95,2.25),(.05,0,1.05),(125 if style=='dim' else 112)*k,D['key'],.2)
if MAP:      # his own lamp hangs right beside the front beam: keep it off that one, or its end glares
    k_=bpy.context.object if bpy.context.object and bpy.context.object.type=='LIGHT' else [o for o in bpy.data.objects if o.type=='LIGHT'][-1]; cl=bpy.data.collections.new('not the front beam')
    for o in FRONT: cl.objects.link(o)
    k_.light_linking.receiver_collection=cl
    for o in cl.collection_objects: o.light_linking.link_state='EXCLUDE'
light('AREA',(1.5,-2.3,1.0),(0,0,.9),{'bulb':3,'comic':4,'dim':4,'stand':5,'day':20}[style],D['fill'],1.2)
light('AREA',(1.35,1.0,2.1),(0,0,1.1),{'bulb':80,'comic':95,'dim':70,'stand':60,'day':40}[style],D['rim'],.4)
light('AREA',(-1.3,1.2,1.7),(0,0,1.0),{'bulb':28,'comic':45,'dim':26,'stand':25,'day':20}[style],D['rim'],.4)
light('AREA',(0,-1.5,2.4),(0,2.6,1.0),{'bulb':22,'comic':34,'dim':9,'stand':16,'day':40}[style],(1,.95,.88) if style=='day' else (1,.62,.36),1)
if style=='day': light('AREA',(-2.6,-3.4,2.1),(.4,1.8,.8),230,(.86,.93,1),2.2)      # daylight from an open garage door behind the camera, a little to the left
sc.world.node_tree.nodes['Background'].inputs[0].default_value={'dim':(.010,.007,.018,1),'day':(.30,.33,.36,1)}.get(style,(.016,.012,.012,1))
cam=camera(*dict(wide=((0,-5.2,1.02),(0,0,1.035),76),torso=((0,-5.2,1.25),(0,0,1.335),225),arm=((.1,-5.2,1.4),(.36,0,1.50),330),face=((0,-5.2,1.6),(0,0,1.6),560),plates=((-.55,-3.2,.95),(-.86,.5,.72),88),walls=((0,-1.2,1.4),(-.78,3.1,1.62),95),beams=((0,-2.0,1.5),(0,2.0,2.35),52),feet=((.9,-5.1,.55),(0,0,.17),330),hands=((0,-5.2,1.55),(0,0,1.66),560),room=((0,-5.2,1.12),(0,0,.36),54),hall=((0,-5.2,1.3),(0,0,1.22),46),map=((0,-6.6,.95),(0,0,.95),54.013),mapwide=((0,-6.6,.95),(0,0,.95),54.013))[CAM])
if MAP: cam.data.shift_y=-.10/4.40      # the picture runs from 1.35 m below his feet's line to 3.05 m above it

sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.7 if CAM=='plates' else 0
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_depth='16'
if MAP and LAYERS: exec(open('layers.py').read()); sys.exit()
sc.render.filepath=os.path.abspath(out+'-c.png'); print('built',time.time()-t0); bpy.ops.render.render(write_still=True); print('colour',time.time()-t0)
if os.environ.get('QUICK'): sys.exit()      # a rough look, without the ink
# what the ink pass reads: object, crease, depth; then which way things face
def over(kind):
    m=bpy.data.materials.new(kind); m.use_nodes=True; n=NT(m); n.n.clear(); e=n.add('Emission'); o=n.add('OutputMaterial'); c=n.add('CombineColor'); n.link(c.outputs[0],e.inputs[0]); n.link(e.outputs[0],o.inputs[0])
    if kind=='a':
        r=n.add('ObjectInfo'); n.link(r.outputs['Random'],c.inputs[0]); a=n.add('Attribute'); a.attribute_name='crease'; n.link(a.outputs['Fac'],c.inputs[1]); d=n.add('CameraData'); v=n.add('Math'); v.operation='DIVIDE'; v.inputs[1].default_value=12; n.link(d.outputs['View Z Depth'],v.inputs[0]); n.link(v.outputs[0],c.inputs[2])
    else:
        g=n.add('NewGeometry'); s=n.add('SeparateXYZ'); n.link(g.outputs['Normal'],s.inputs[0])
        for i in (0,2): v=n.add('Math'); v.operation='MULTIPLY_ADD'; v.inputs[1].default_value=.5; v.inputs[2].default_value=.5; n.link(s.outputs[i],v.inputs[0]); n.link(v.outputs[0],c.inputs[0 if i==0 else 1])
        h=n.add('ObjectInfo'); n.link(h.outputs['Object Index'],c.inputs[2])
    return m
if not EMPTY: f.pass_index=1; t.pass_index=0   # the room on its own has nobody in it
for o in bpy.data.objects:
    if o.type=='LIGHT': o.hide_render=True
# the cut edge of the trunks has to stay cut
if not EMPTY:
    me=t.data; 
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); ly=bm.verts.layers.float['cut']; bmesh.ops.delete(bm,geom=[v for v in bm.verts if v[ly]<0],context='VERTS'); bm.to_mesh(me); bm.free()
cam.data.dof.use_dof=False; sc.cycles.samples=1; sc.cycles.use_denoising=False; sc.cycles.max_bounces=0; sc.cycles.filter_width=.01; sc.view_settings.view_transform='Raw'; sc.view_settings.look='None'; sc.world.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
sc.render.resolution_percentage=200
for kd in 'an': bpy.context.view_layer.material_override=over(kd); sc.render.filepath=os.path.abspath(f'{out}-{kd}.png'); bpy.ops.render.render(write_still=True)
print('done',time.time()-t0)
