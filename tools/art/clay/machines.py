# The machines of an old school gym, for scene.py. Every one is built facing us at the middle of the
# floor and then put where it goes by at(). Sizes are real ones, in meters. Frames are `paint`, so a
# finish in layers.py can turn them chrome or gold; pads are `vinyl`, weights are `iron_`.
rubber=mat('rubber',(.018,.018,.019) if style!='day' else (.045,.047,.05),.72,bump=.25,scale=220,var=.2)
def at(x,y,deg,fn,*a,**k):
    for o in bpy.data.objects: o['_was']=1      # marked on the object, not by name (see thing() in scene.py)
    fn(*a,**k); e=bpy.data.objects.new('stand',None); bpy.context.collection.objects.link(e)
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if not o.get('_was') and o is not e and o.parent is None: o.parent=e
    e.location=(x,y,0); e.rotation_euler=(0,0,math.radians(deg)); bpy.context.view_layer.update()
def tube(P,r,m,bend=.05,closed=False):      # steel tube or cable through these points, bent round at the corners
    P=[Vector(p) for p in P]; out=[]; n=len(P)
    for i,p in enumerate(P):
        if not closed and i in (0,n-1): out.append(p); continue
        a,b=P[i-1]-p,P[(i+1)%n]-p; k=min(bend,a.length*.48,b.length*.48); s,e_=p+a.normalized()*k,p+b.normalized()*k
        for j in range(9): t=j/8; out.append(s*(1-t)**2+p*2*t*(1-t)+e_*t*t)
    cu=bpy.data.curves.new('tube','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=5; cu.use_fill_caps=True; sp=cu.splines.new('POLY'); sp.points.add(len(out)-1); sp.use_cyclic_u=closed; sp.use_smooth=True
    for q_,p in zip(sp.points,out): q_.co=(*p,1)
    o=bpy.data.objects.new('tube',cu); bpy.context.collection.objects.link(o); cu.materials.append(m); return o
def pad(c,s,rot=(0,0,0),r=.026):      # upholstery: a full, rounded cushion with a line of piping where the cover is sewn, on a board
    o=box(c,s,vinyl,rot=rot,bev=0); b=o.modifiers.new('b','BEVEL'); b.width=min(r,min(s)*.45); b.segments=6; bpy.context.view_layer.objects.active=o; bpy.ops.object.shade_smooth()
    M=Matrix.LocRotScale(Vector(c),mathutils.Euler(rot),None); th=min(range(3),key=lambda i:s[i]); u,v=[i for i in range(3) if i!=th]; a,b_,k=s[u]/2,s[v]/2,.024; L=[]
    for su,sv in ((1,1),(-1,1),(-1,-1),(1,-1)): p=[0,0,0]; p[u]=su*(a-.001); p[v]=sv*(b_-.001); L.append(M@Vector(p))
    tube(L,.0032,vinyl,bend=k,closed=True); return o
import mathutils
def roll(a,b,r=.058):      # a foam roller on a bar, with its end caps
    a,b=Vector(a),Vector(b); d=(b-a).normalized(); o=cyl(a,b,r,vinyl,40,.012); o.modifiers['b'].segments=5
    for p,s in ((a,-1),(b,1)): cyl(p,p+d*s*.006,r*.52,nail,28,.002); cyl(p+d*s*.006,p+d*s*.013,.012,chrome,18,.002)
def pulley(c,axis,r=.052,cheeks=True):      # a grooved wheel between two plates
    c,ax=Vector(c),Vector(axis).normalized()
    for s in (-1,1): cyl(c+ax*s*.004,c+ax*s*.013,r,iron_,40,.003)
    cyl(c-ax*.005,c+ax*.005,r*.84,iron_,36); cyl(c-ax*.024,c+ax*.024,.011,chrome,18,.002); cyl(c-ax*.030,c+ax*.030,.007,nail,6)
    if cheeks:
        up=Vector((0,0,1)) if abs(ax.z)<.9 else Vector((0,1,0))
        for s in (-1,1): beam(c+ax*s*.019-up*.02,c+ax*s*.019+up*(r+.035),.0065,.036,paint) if abs(ax.x)<.5 else beam(c+ax*s*.019-up*.02,c+ax*s*.019+up*(r+.035),.036,.0065,paint)
def foot(a,b,w=.06,h=.06):      # a floor beam with rubber feet
    beam((a[0],a[1],h/2+.008),(b[0],b[1],h/2+.008),w,h,paint)
    for p in (a,b): box((p[0],p[1],.009),(w+.02,w+.02,.018),rubber)
def bolt(p,axis,r=.011): p,ax=Vector(p),Vector(axis).normalized(); cyl(p,p+ax*.004,r*1.5,nail,20); cyl(p+ax*.004,p+ax*.012,r,nail,6,.001)
def stack(x,y,z0=.10,n=16,w=.27,top=2.0,pin=7,lift=0,num=True):      # a weight stack: plates on two rods, a pin in the one you use
    h_=.0305
    for s in (-1,1): cyl((x+s*w*.33,y,z0-.03),(x+s*w*.33,y,top),.0095,chrome,20); cyl((x+s*w*.33,y,z0-.03),(x+s*w*.33,y,z0-.002),.021,rubber,20,.003)
    for i in range(n):
        z=z0+h_*(i+.5)+(lift if i>=n-pin else 0); box((x,y,z),(w,.105,h_-.0035),iron_,bev=.0035); cyl((x,y-.0535,z),(x,y-.0515,z),.0055,nail,12)
        if num:
            cu=bpy.data.curves.new('n','FONT'); cu.body=str((n-i)*10+10*(i<0)); cu.size=.0165; cu.extrude=.0006; cu.align_x='CENTER'; cu.align_y='CENTER'; t=bpy.data.objects.new('n',cu); bpy.context.collection.objects.link(t); t.location=(x-w*.30,y-.0532,z); t.rotation_euler=(math.pi/2,0,0); cu.materials.append(raised)
    zt=z0+h_*n+lift; box((x,y,zt+.012),(w*.92,.09,.022),steel,bev=.004); cyl((x,y,zt+.02),(x,y,zt+.075),.013,chrome,20,.003)
    zp=z0+h_*(n-pin+.5)+lift; cyl((x,y-.05,zp),(x,y-.085,zp),.0045,chrome,12); cyl((x,y-.085,zp),(x,y-.112,zp),.0125,red,24,.004)
    return zt+.075
def grip(a,b,r=.0165): cyl(a,b,r,rubber,24,.004)
def clip(p):      # the snap hook between a cable and what hangs from it
    x,y,z=p; tube([(x-.008,y,z),(x-.012,y,z-.020),(x-.009,y,z-.044),(x+.009,y,z-.044),(x+.012,y,z-.020),(x+.008,y,z)],.0032,chrome,.012,True); cyl((x,y,z-.006),(x,y,z+.022),.0068,nail,14,.002)
# ---- what hangs on a cable. Each hangs from p
def latbar(p,w=1.18):
    x,y,z=p; tube([(x-w/2,y,z-.115),(x-w/2+.13,y,z-.030),(x-.16,y,z-.030),(x+.16,y,z-.030),(x+w/2-.13,y,z-.030),(x+w/2,y,z-.115)],.0135,chrome,.05); cyl((x,y,z-.022),(x,y,z+.004),.007,chrome,14); box((x,y,z-.026),(.05,.018,.03),chrome,bev=.005)
    for s in (-1,1): a,b=Vector((x+s*(w/2-.125),y,z-.0345)),Vector((x+s*w/2,y,z-.1165)); d=(b-a).normalized(); grip(a+d*.012,b+d*.004,.0180)
def shortbar(p,w=.46,ez=False):
    x,y,z=p; k=.026 if ez else 0
    tube([(x-w/2,y,z-.045),(x-w*.30,y,z-.045-k*.2),(x-w*.17,y,z-.045-k),(x-w*.06,y,z-.045),(x+w*.06,y,z-.045),(x+w*.17,y,z-.045-k),(x+w*.30,y,z-.045-k*.2),(x+w/2,y,z-.045)],.0135,chrome,.03); cyl((x,y,z-.045),(x,y,z-.030),.020,chrome,24,.003); tube([(x-.012,y,z-.034),(x-.012,y,z-.006),(x+.012,y,z-.006),(x+.012,y,z-.034)],.004,chrome,.012)
    for s in (-1,1): cyl((x+s*w/2,y,z-.045),(x+s*(w/2+.010),y,z-.045),.018,chrome,24,.003)
def dhandle(p,w=.105):
    x,y,z=p; tube([(x-w/2,y,z-.150),(x-w/2,y,z-.105),(x-.004,y,z-.006),(x+.004,y,z-.006),(x+w/2,y,z-.105),(x+w/2,y,z-.150)],.0042,chrome,.02); cyl((x-w/2-.006,y,z-.150),(x+w/2+.006,y,z-.150),.0085,chrome,16); grip((x-w/2+.006,y,z-.150),(x+w/2-.006,y,z-.150),.0165)
def vhandle(p):
    x,y,z=p; tube([(x-.062,y+.055,z-.13),(x-.062,y-.055,z-.13),(x,y-.012,z-.012),(x+.062,y-.055,z-.13),(x+.062,y+.055,z-.13)],.0085,chrome,.018); box((x,y,z-.012),(.030,.024,.020),chrome,bev=.004)
    for s in (-1,1): grip((x+s*.062,y+.058,z-.13),(x+s*.062,y-.045,z-.13),.0165)
def triceprope(p):
    x,y,z=p; lea=bpy.data.materials.get('rope') or mat('rope',(.20,.11,.05),.55,bump=.3,scale=300); cyl((x,y,z-.02),(x,y,z-.006),.012,chrome,20,.002)
    for s in (-1,1): tube([(x+s*.002,y,z-.012),(x+s*.024,y,z-.10),(x+s*.034,y,z-.27)],.0125,lea,.06); cyl((x+s*.034,y,z-.262),(x+s*.0365,y,z-.318),.0225,rubber,28,.006)
def ankle(p):
    x,y,z=p; o=cyl((x,y-.0,z-.115),(x,y,z-.055),.050,cord,40,.004); tube([(x-.012,y,z-.055),(x-.012,y,z-.008),(x+.012,y,z-.008),(x+.012,y,z-.055)],.004,chrome,.012)
# ---- the machines
def crossover(w=2.36,h=2.24):      # two towers and the beam across, with a pull-up bar
    for s in (-1,1):
        X=s*w/2
        for d in (-.155,.155): box((X+d,0,h/2),(.055,.075,h),paint); bolt((X+d,-.038,h-.07),(0,-1,0)); bolt((X+d,-.038,.12),(0,-1,0))
        foot((X,-.42),(X,.42),.075,.065); box((X,0,.05),(.36,.09,.06),paint); box((X,0,h-.03),(.366,.09,.065),paint)
        t=stack(X,0,.115,17,.225,h-.07,pin=6); tube([(X,0,t-.01),(X,0,h-.10)],.0034,cord)
        xi=X-s*.155-s*.0; box((X-s*.20,-.035,h-.13),(.05,.05,.16),paint); pulley((X-s*.215,-.085,h-.15),(1,0,0),.050); box((X-s*.20,-.035,.17),(.05,.05,.14),paint); pulley((X-s*.215,-.085,.155),(1,0,0),.050)
        c_=(X-s*.215,-.137,h-.165); e_=(X-s*.235,-.150,1.66); tube([c_,e_],.0036,cord); clip((e_[0],e_[1],e_[2]-.012)); dhandle((e_[0],e_[1],e_[2]-.056))
        clip((X-s*.215,-.137,.235)); cyl((X-s*.215,-.137,.245),(X-s*.215,-.137,.262),.014,rubber,18,.004)
    box((0,.0,h+.02),(w+.36,.075,.07),paint); 
    tube([(-.62,-.03,h-.0),(-.62,-.26,h-.02),(-.62,-.26,h-.02)],.015,paint,.01); tube([(.62,-.03,h-.0),(.62,-.26,h-.02),(.62,-.26,h-.02)],.015,paint,.01)
    tube([(-.86,-.26,h-.11),(-.62,-.26,h-.02),(.62,-.26,h-.02),(.86,-.26,h-.11)],.0155,chrome,.05)
    for s in (-1,1): grip((s*.72,-.26,h-.0575),(s*.862,-.26,h-.111),.0195); grip((s*.18,-.26,h-.02),(s*.32,-.26,h-.02),.0195)
def pulldown(h=2.20):      # sit facing the stack, knees under the rollers
    for s in (-1,1): box((s*.185,.42,h/2),(.055,.075,h),paint); bolt((s*.185,.381,h-.08),(0,-1,0)); bolt((s*.185,.381,.14),(0,-1,0))
    box((0,.42,h-.035),(.425,.08,.075),paint); box((0,.42,.055),(.425,.08,.06),paint); foot((-.36,.42),(.36,.42)); foot((0,.40),(0,-.62),.07); foot((-.27,-.62),(.27,-.62))
    t=stack(0,.42,.115,17,.275,h-.075,pin=7); beam((0,.44,h+.015),(0,-.34,h+.015),.065,.07,paint); beam((0,.40,h-.36),(0,-.02,h-.02),.045,.05,paint)
    pulley((0,.395,h-.085),(1,0,0),.052); pulley((0,-.29,h-.085),(1,0,0),.052); tube([(0,.42,t-.01),(0,.42,h-.09)],.0034,cord); tube([(0,.39,h-.032),(0,-.29,h-.032)],.0034,cord); tube([(0,-.343,h-.085),(0,-.345,1.80)],.0034,cord)
    clip((0,-.345,1.785)); latbar((0,-.345,1.742),1.04)
    beam((0,-.12,.05),(0,-.12,.60),.06,.06,paint); box((0,-.12,.40),(.075,.075,.10),paint,bev=.006); cyl((.036,-.12,.42),(.066,-.12,.42),.008,chrome,14); cyl((.066,-.12,.42),(.092,-.12,.42),.021,red,24,.006)
    beam((0,-.12,.60),(0,-.12,.70),.045,.045,chrome); cyl((-.235,-.14,.70),(.235,-.14,.70),.0135,chrome,20)
    for s in (-1,1): roll((s*.040,-.14,.70),(s*.230,-.14,.70),.062)
    beam((0,-.44,.05),(0,-.44,.42),.06,.06,paint); box((0,-.44,.425),(.22,.26,.02),paint); pad((0,-.44,.472),(.34,.36,.075))
def cablerow():      # the long low seat, feet on the plates, close grip on the cable
    for s in (-1,1): box((s*.17,.86,.80),(.055,.075,1.60),paint)
    box((0,.86,1.575),(.395,.08,.07),paint); foot((-.33,.86),(.33,.86)); t=stack(0,.86,.115,17,.25,1.55,pin=8); pulley((0,.80,1.49),(1,0,0),.045); tube([(0,.86,t-.01),(0,.86,1.50)],.0034,cord)
    foot((0,.84),(0,-.95),.075,.065); foot((-.26,-.95),(.26,-.95)); beam((0,.52,.05),(0,.52,.50),.055,.055,paint); pulley((0,.455,.46),(1,0,0),.048,False)
    for s in (-1,1): beam((s*.021,.52,.46),(s*.021,.44,.46),.007,.045,paint)
    for s in (-1,1): beam((s*.04,.40,.17),(s*.24,.40,.17),.04,.04,paint); o=box((s*.175,.375,.255),(.13,.022,.26),steel,rot=(-.35,0,0),bev=.006); [cyl((s*.175-.045,.36+j*.017,.19+j*.048),(s*.175+.045,.36+j*.017,.19+j*.048),.0035,nail,8) for j in range(4)]
    for y in (-.28,-.80): beam((0,y,.06),(0,y,.35),.055,.055,paint)
    beam((0,-.14,.36),(0,-.93,.36),.09,.035,paint); pad((0,-.54,.415),(.27,.80,.075)); tube([(0,.405,.475),(0,.10,.53)],.0034,cord); vhandle((0,.02,.60))
def legext():      # sit back, shins behind the roller; the weight hangs behind the seat
    foot((-.30,.50),(.30,.50)); foot((-.30,-.34),(.30,-.34)); foot((0,.50),(0,-.34),.075,.065)
    for s in (-1,1): beam((s*.17,.50,.05),(s*.17,.50,1.38),.05,.06,paint)
    box((0,.50,1.365),(.39,.07,.06),paint); t=stack(0,.50,.115,15,.24,1.34,pin=6); pulley((0,.47,1.30),(1,0,0),.040); tube([(0,.50,t-.01),(0,.50,1.30)],.0034,cord)
    for s in (-1,1): beam((s*.16,-.24,.05),(s*.16,-.20,.60),.05,.05,paint); beam((s*.16,.24,.05),(s*.16,.24,.58),.05,.05,paint); beam((s*.16,-.24,.60),(s*.16,.30,.57),.045,.05,paint)
    pad((0,-.005,.665),(.42,.46,.085),(-.06,0,0),.03); pad((0,.275,.965),(.40,.085,.60),(-.20,0,0),.03); beam((0,.32,.62),(0,.42,1.06),.05,.05,paint)
    for s in (-1,1): tube([(s*.20,.10,.58),(s*.275,.10,.60),(s*.275,.02,.74),(s*.275,-.10,.75)],.0135,chrome,.04); grip((s*.275,.01,.742),(s*.275,-.115,.751),.018)
    cyl((-.235,-.245,.60),(.235,-.245,.60),.015,chrome,24)
    for s in (-1,1): cyl((s*.19,-.245,.60),(s*.212,-.245,.60),.050,nail,36,.004); beam((s*.222,-.245,.60),(s*.222,-.285,.235),.045,.016,paint)
    cyl((.232,-.245,.60),(.256,-.245,.60),.098,paint,48,.005); cyl((.256,-.245,.60),(.260,-.245,.60),.080,steel,48,.002); bolt((.260,-.245,.60),(1,0,0),.014)
    cyl((-.245,-.285,.235),(.245,-.285,.235),.0135,chrome,20)
    for s in (-1,1): roll((s*.018,-.325,.235),(s*.205,-.325,.235),.066)
    tube([(.244,-.165,.555),(.244,.20,.13),(.244,.42,.105)],.0036,cord,.05)
def legcurl():      # face down on a pad that breaks at the hips, heels under the roller
    for y in (-.66,.52): foot((-.29,y),(.29,y))
    foot((0,-.66),(0,.52),.075,.065); beam((0,-.52,.05),(0,-.46,.56),.06,.06,paint); beam((0,.36,.05),(0,.32,.55),.06,.06,paint); beam((0,-.60,.52),(0,-.02,.655),.055,.05,paint); beam((0,-.02,.655),(0,.54,.55),.055,.05,paint)
    pad((0,-.36,.635),(.36,.60,.085),(.225,0,0),.03); pad((0,.265,.665),(.36,.62,.085),(-.185,0,0),.03)
    for s in (-1,1): tube([(s*.03,-.40,.55),(s*.215,-.40,.55),(s*.215,-.47,.44),(s*.215,-.58,.43)],.0135,chrome,.035); grip((s*.215,-.475,.436),(s*.215,-.60,.429),.018)
    cyl((-.245,.52,.545),(.245,.52,.545),.015,chrome,24)
    for s in (-1,1): cyl((s*.17,.52,.545),(s*.195,.52,.545),.048,nail,36,.004); beam((s*.03,.50,.545),(s*.185,.52,.545),.04,.04,paint); beam((s*.215,.52,.545),(s*.215,.90,.700),.045,.016,paint)
    cyl((-.232,.885,.695),(.232,.885,.695),.0135,chrome,20)
    for s in (-1,1): roll((s*.018,.885,.750),(s*.200,.885,.750),.066)
    beam((.232,.52,.545),(.232,.66,.30),.045,.02,paint); cyl((.232,.655,.31),(.42,.655,.31),.0245,chrome,32,.003); t=.258
    for lb in (25,25): disc((t+TH[lb]/2,.655,.31),(1,0,0),lb,iron_,raised,spin=.4); t+=TH[lb]+.001
def pecdec():      # forearms on the tall pads, squeeze them together
    for s in (-1,1): box((s*.175,.52,.96),(.055,.07,1.92),paint); bolt((s*.175,.484,1.84),(0,-1,0))
    box((0,.52,1.90),(.405,.08,.075),paint); foot((-.40,.52),(.40,.52)); foot((0,.52),(0,-.42),.075,.065); foot((-.29,-.42),(.29,-.42)); t=stack(0,.52,.115,17,.25,1.87,pin=7); tube([(0,.52,t),(0,.52,1.86)],.0034,cord)
    beam((0,.16,.05),(0,.16,1.86),.07,.07,paint); beam((0,.16,1.88),(0,.52,1.88),.07,.07,paint); pad((0,.085,1.02),(.27,.085,.72),(-.04,0,0),.03); beam((0,.10,.44),(0,-.24,.44),.055,.045,paint); beam((0,-.12,.05),(0,-.12,.44),.055,.055,paint); pad((0,-.10,.50),(.36,.38,.085),r=.03)
    beam((-.40,.13,1.84),(.40,.13,1.84),.065,.07,paint)
    for s in (-1,1):
        X=s*.37; cyl((X,.13,1.735),(X,.13,1.905),.032,chrome,32,.004); cyl((X,.13,1.700),(X,.13,1.752),.10,paint,48,.005); cyl((X,.13,1.696),(X,.13,1.700),.082,steel,40)
        k=(s*.47,-.20); beam((X,.13,1.725),(k[0],k[1],1.725),.05,.05,paint); beam((k[0],k[1],1.75),(k[0],k[1],.88),.045,.045,paint)
        pad((k[0]-s*.016,k[1]-.060,1.17),(.155,.085,.44),(0,0,s*.10),.034); tube([(k[0],k[1]-.02,1.46),(k[0],k[1]-.15,1.47),(k[0],k[1]-.15,1.60)],.0125,chrome,.03); grip((k[0],k[1]-.15,1.49),(k[0],k[1]-.15,1.60),.0175)
        tube([(X,.23,1.728),(s*.10,.40,1.728),(s*.03,.50,1.82)],.0034,cord,.04)
def tbar(lb=(45,45,45),turn=0):      # one end pinned to the floor, plates on the other, stand over it
    box((0,.0,.03),(.62,1.05,.035),paint); [box((s*.205,-.02,.050),(.17,.62,.007),rubber,bev=.002) for s in (-1,1)]
    [cyl((s*.205+dx,-.30+dy*.056,.0535),(s*.205+dx+.022,-.30+dy*.056,.0535),.003,nail,6) for s in (-1,1) for dx in (-.06,-.012,.036) for dy in range(11)]
    foot((0,.5),(0,1.10),.08,.05); foot((-.24,1.10),(.24,1.10)); [box((s*.034,1.06,.15),(.012,.10,.18),paint) for s in (-1,1)]; cyl((-.052,1.06,.185),(.052,1.06,.185),.013,chrome,20); [bolt((s*.041,1.06,.185),(s,0,0),.012) for s in (-1,1)]
    a,b=Vector((0,1.06,.185)),Vector((0,-.92,.335)); d=(b-a).normalized(); P=lambda t:a+d*t
    beam(P(0),P(1.78),.050,.050,paint); cyl(P(1.76),P(1.795),.040,chrome,36,.004); cyl(P(1.78),P(2.22),.0245,chrome,32,.003); t=1.797
    for j,l_ in enumerate(lb): disc(P(t+TH[l_]/2),d,l_,iron_,raised,spin=.25*j+turn); t+=TH[l_]+.001
    cyl(P(t),P(t+.024),.036,nail,32,.004); up=Vector((0,-d.z,-d.y)).normalized(); up=up if up.z>0 else -up
    h_=P(1.28)+up*.075; beam(P(1.28),h_,.045,.045,paint); tube([h_+Vector((-.30,-.05,0)),h_+Vector((-.13,0,0)),h_+Vector((.13,0,0)),h_+Vector((.30,-.05,0))],.0145,chrome,.05)
    for s in (-1,1): grip(h_+Vector((s*.305,-.0515,0)),h_+Vector((s*.185,-.0165,0)),.019)
    beam((-.13,-.62,.05),(-.13,-.62,.255),.045,.045,paint); beam((.13,-.62,.05),(.13,-.62,.255),.045,.045,paint); beam((-.155,-.62,.262),(.155,-.62,.262),.05,.03,paint); foot((-.24,-.62),(.24,-.62))
def dips(w=.56,h=1.32):
    for s in (-1,1):
        beam((s*w/2,.16,.05),(s*w/2,.16,h),.06,.06,paint); foot((s*w/2,.42),(s*w/2,-.42)); beam((s*w/2,-.36,.05),(s*w/2,.14,.62),.04,.045,paint); cyl((s*w/2,.16,h),(s*w/2,-.42,h),.019,chrome,28,.003); grip((s*w/2,-.44,h),(s*w/2,-.20,h),.024)
    beam((-w/2,.16,.52),(w/2,.16,.52),.05,.06,paint); foot((-w/2,.40),(w/2,.40)); box((0,.16,h+.02),(w+.06,.06,.06),paint); pad((0,.115,h+.02),(.30,.07,.34),r=.028)
def legsled():      # the slanted leg press: sit low, push the sled up the rails
    foot((-.40,.92),(.40,.92),.07,.07); foot((-.40,-.62),(.40,-.62),.07,.07)
    for s in (-1,1):
        foot((s*.36,.92),(s*.36,-.62),.07,.07); cyl((s*.27,-.30,.30),(s*.27,.90,1.50),.0225,chrome,32); beam((s*.36,.92,.05),(s*.36,.92,1.56),.06,.06,paint); beam((s*.36,-.32,.05),(s*.36,-.32,.32),.06,.06,paint); beam((s*.36,-.34,.25),(s*.36,.94,1.53),.05,.05,paint)
    box((0,.92,1.54),(.78,.07,.07),paint); box((0,-.32,.27),(.72,.06,.06),paint)
    o=pad((0,-.42,.30),(.42,.34,.09),(.5,0,0),.03); pad((0,-.74,.60),(.42,.62,.09),(-.95+math.pi,0,0),.03); beam((0,-.62,.10),(0,-.80,.56),.06,.06,paint)
    c=Vector((0,.42,1.02)); n=Vector((0,-1,-1)).normalized(); t=Vector((0,-1,1)).normalized()
    box(c+n*.05,(.52,.55,.035),paint,rot=(-math.pi/4,0,0),bev=.006); box(c+n*.071,(.46,.49,.008),rubber,rot=(-math.pi/4,0,0),bev=.002)
    for s in (-1,1):
        X=s*.27; cyl(Vector((X,.30,.90)),Vector((X,.54,1.14)),.040,paint,32,.004); cyl((s*.27,.42,1.02),(s*.62,.42,1.02),.0245,chrome,32,.003); k=.31
        for lb in (45,45): disc((s*(k+TH[lb]/2+.09),.42,1.02),(s,0,0),lb,iron_,raised,spin=.3*s); k+=TH[lb]+.001
        tube([(s*.36,-.30,.36),(s*.45,-.36,.42),(s*.45,-.46,.42)],.0135,chrome,.03); grip((s*.45,-.36,.42),(s*.45,-.47,.42),.018)
def platform(w=2.44,d=2.0):      # oak to stand on, rubber where the plates land
    oak=woodmat_('oak',((.36,.22,.105),(.52,.34,.17)),1,.42,.25) if style=='day' else woodmat('oak',((.10,.052,.024),(.19,.105,.05)),1,.42,.3)
    n=10
    for i in range(n): k=1.22/n; box((-.61+k*(i+.5),0,.019),(k-.002,d-.08,.034),oak,bev=.0015)
    for s in (-1,1): box((s*(.61+(w/2-.65)/2+.0),0,.019),(w/2-.655,d-.08,.036),rubber,bev=.003); box((s*(w/2-.02),0,.021),(.04,d,.042),steel,bev=.003)
    for s in (-1,1): box((0,s*(d/2-.02),.021),(w-.08,.04,.042),steel,bev=.003)
def chalk(h=.86):      # a bowl of chalk on a stand
    for i in range(3): a=i*2.094+.5; tube([(math.cos(a)*.20,math.sin(a)*.20,.012),(math.cos(a)*.03,math.sin(a)*.03,h*.55),(0,0,h-.03)],.0125,paint,.12); cyl((math.cos(a)*.20,math.sin(a)*.20,0),(math.cos(a)*.20,math.sin(a)*.20,.02),.022,rubber,20,.004)
    pr=[(.02,-.03),(.09,-.022),(.150,.02),(.178,.075),(.184,.078),(.184,.086),(.172,.084),(.142,.032),(.02,.004)]; sg=64; V=[(r*math.cos(2*math.pi*i/sg),r*math.sin(2*math.pi*i/sg),h+z) for i in range(sg) for r,z in pr]; k=len(pr)
    me=bpy.data.meshes.new('bowl'); me.from_pydata(V,[],[(i*k+j,((i+1)%sg)*k+j,((i+1)%sg)*k+j+1,i*k+j+1) for i in range(sg) for j in range(k-1)]); me.shade_smooth(); o=bpy.data.objects.new('bowl',me); bpy.context.collection.objects.link(o); me.materials.append(paint)
    wh=mat_('chalk',(.80,.80,.78),.95,bump=.8,scale=60) if style=='day' else mat('chalk',(.62,.60,.56),.95,bump=.8,scale=60); r_=random.Random(2)
    cyl((0,0,h+.02),(0,0,h+.052),.152,wh,48,.012)
    for i in range(6): a=r_.uniform(0,6.3); q_=r_.uniform(.02,.09); box((math.cos(a)*q_,math.sin(a)*q_,h+.068),(.055,.055,.030),wh,rot=(r_.uniform(-.3,.3),r_.uniform(-.3,.3),a),bev=.006)
def stands(z=1.36):      # two squat stands
    for s in (-1,1):
        X=s*.56; foot((X,-.26),(X,.26)); foot((X-.18,0),(X+.18,0)); beam((X,0,.05),(X,0,z-.25),.06,.06,paint); beam((X,0,z-.35),(X,0,z),.042,.042,chrome); tube([(X,-.055,z+.075),(X,-.050,z+.005),(X,.050,z+.005),(X,.055,z+.11)],.011,nail,.03); cyl((X+.03,0,z-.30),(X+.06,0,z-.30),.007,chrome,12); cyl((X+.06,0,z-.30),(X+.085,0,z-.30),.02,red,22,.005)
# ---- what hangs on the walls
def board(x,z,w,h):      # the handles for the cables, each on its own hook
    box((x,WY-.012,z),(w,.024,h),wood2,bev=.004)
    for s in (-1,1): box((x+s*(w/2-.02),WY-.016,z),(.035,.03,h+.02),wood2,bev=.004)
    def hook(u,v): cyl((u,WY-.024,v),(u,WY-.030,v),.013,nail,18); tube([(u,WY-.026,v),(u,WY-.075,v-.004),(u,WY-.080,v+.02)],.0042,nail,.015)
    y=WY-.062; T=z+h/2
    for s in (-1,1): hook(x+s*.16,T-.055)
    tube([(x-.34,y,T-.135),(x-.25,y,T-.052),(x+.25,y,T-.052),(x+.34,y,T-.135)],.0135,chrome,.05); [grip((x+s*.262,y,T-.064),(x+s*.341,y,T-.136),.018) for s in (-1,1)]
    for u,f in ((-.30,triceprope),(-.16,vhandle),(0,dhandle),(.15,dhandle),(.30,ankle)): hook(x+u,T-.225); f((x+u,y,T-.215))
    hook(x+.09,T-.46); shortbar((x+.09,y,T-.45),.44); hook(x+.09,T-.575); shortbar((x+.09,y,T-.565),.40,True)
def slate(x,z,w,h,lines,size=.075):      # a chalkboard with a line or two on it
    sl=mat_('slate',(.055,.075,.07),.8,bump=.2,scale=30,var=.3) if style=='day' else mat('slate',(.016,.020,.019),.8,bump=.2,scale=30,var=.4); ch=mat_('chalkline',(.80,.80,.76),.95) if style=='day' else mat('chalkline',(.55,.53,.48),.95)
    box((x,WY-.010,z),(w,.02,h),sl,bev=0); [box((x,WY-.016,z+s*(h/2+.016)),(w+.064,.032,.034),wood2,bev=.004) for s in (-1,1)]; [box((x+s*(w/2+.016),WY-.016,z),(.034,.032,h),wood2,bev=.004) for s in (-1,1)]; box((x,WY-.035,z-h/2-.012),(w*.9,.06,.014),wood2,bev=.003)
    cyl((x+.10,WY-.045,z-h/2+.001),(x+.17,WY-.045,z-h/2+.001),.006,ch,12); box((x-.18,WY-.042,z-h/2+.012),(.10,.035,.03),cloth_ if 'cloth_' in globals() else cream,bev=.006)
    for i,l in enumerate(lines):
        cu=bpy.data.curves.new('w','FONT'); cu.body=l; cu.size=size*(1.25 if i==0 else 1); cu.extrude=.0005; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.space_character=1.12; t=bpy.data.objects.new('w',cu); bpy.context.collection.objects.link(t); t.location=(x,WY-.0215,z+h/2-(i+.75)*h/(len(lines)+.35)); t.rotation_euler=(math.pi/2,0,0); cu.materials.append(ch)
def framed(k,x,z,w): im=bpy.data.images.load(os.path.abspath(f'pic-{k}.png')); pic(k,x,z,w,w*im.size[1]/im.size[0])
# ---- the places to train, each with its own things. thing() names them for layers.py.
# A phone sees about .72 m to each side where he stands and 1.06 m at the back wall, and he hides
# the middle third; so the main things stand between, and the rest shows on a wide screen or when he steps back.
def spaces(which):
    if which=='cables':
        at(0,1.62,0,crossover,1.94); thing('crossover'); at(-.62,2.50,10,pulldown); thing('pulldown'); at(.60,1.60,-9,cablerow); thing('cable row')
        board(.70,1.56,.76,.74); thing('attachments'); at(-2.10,1.3,30,legext); thing('far left'); dbrack(2.05,2.80,.86); thing('far right')
        slate(-1.62,1.62,.80,.52,('FORM FIRST','THEN WEIGHT')); thing('wall')
    if which=='legs':
        at(-.58,1.15,16,legext); thing('leg extension'); at(.62,1.55,-14,legcurl); thing('leg curl'); at(1.62,2.05,0,legsled); thing('leg sled'); calf(-.70,2.44); thing('calf raise')
        tree(2.55,1.0); thing('far right'); at(-2.05,1.5,20,stands); thing('far left'); slate(.68,1.80,.62,.40,('NEVER SKIP','LEGS'),.066); clock(-1.45,1.95,.11); thing('wall')
    if which=='iron':
        at(-.58,2.35,8,pecdec); thing('pec dec'); at(.60,1.02,0,tbar); thing('t-bar'); at(.68,2.66,0,dips); thing('dip bars')
        framed('boxing',.68,1.98,.50); framed('ph-side-chest',-1.36,1.86,.24); framed('ph-back',-1.36,1.40,.24); framed('ph-victory',1.24,1.86,.24); framed('ph-lat-spread',1.24,1.42,.24); framed('levrone',1.75,1.80,.30); thing('wall')
        bench(2.0,.95,math.radians(-140)); thing('far right'); tree(-2.1,1.4); thing('far left')
    if which=='platform':
        at(0,1.46,0,platform); thing('platform'); bar(1.53,.267,0,.610,(45,45,45,25),.27); thing('deadlift bar'); at(-.60,.22,0,chalk); thing('chalk'); at(0,2.78,0,stands); thing('squat stands'); at(1.60,.75,0,lambda:tree(0,0)); thing('tree here')
        flag('flag',-.70,1.90,.62,.40); clock(.72,2.02,.10); slate(.72,1.55,.52,.46,('SQUAT','BENCH','DEADLIFT'),.056); thing('wall')
        kettle(-1.55,1.0,.095); kettle(-1.85,1.15,.085); thing('far left'); at(2.35,1.7,-25,dips); thing('far right')
