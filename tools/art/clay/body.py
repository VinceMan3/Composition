# The trunk and legs, muscle by muscle, on top of the smoothed lump. Everything is given for
# his left side and mirrored. Places are (across, up) seen from the front or the back, and
# (forward, up) seen from the side, in meters, as he stands in the rest pose.
#   swell(view, place, (half wide, half tall), how high, turned): a belly (or, below zero, a hollow)
#   line(view, points, how deep, how wide): a cut between two muscles (or, below zero, a cord)
from scipy.interpolate import PchipInterpolator as Pc_
_x=np.arange(sd.shape[0])*vx+lo[0]; _y=np.arange(sd.shape[1])*vx+lo[1]; _z=np.arange(sd.shape[2])*vx+lo[2]; ADD=[]; DEEP=dict(back=2.35,side=1.5,front=1.25)      # how strongly each side is cut: the smoothing later takes some of it away
def heights():
    global Hf,Hb,Hs
    k=(_x>-.002)&(_x<.30); t=sd[k]>0; t=t&~((np.abs(_x[k])>.19)[:,None,None]&(_y>1.02)[None,:,None])
    Hf=(np.where(t.any(2),_z[t.shape[2]-1-np.argmax(t[:,:,::-1],2)],np.nan),_x[k]); Hb=(np.where(t.any(2),_z[np.argmax(t,2)],np.nan),_x[k]); Hs=np.where(t.any(0),_x[k][t.shape[0]-1-np.argmax(t[::-1],0)],np.nan)
def lift(view,P):
    P=np.atleast_2d(np.array(P,float)); iy=np.clip(np.round((P[:,1]-_y[0])/vx).astype(int),0,len(_y)-1)
    if view=='side': iz=np.clip(np.round((P[:,0]-_z[0])/vx).astype(int),0,len(_z)-1); return np.c_[Hs[iy,iz],P[:,1],P[:,0]]
    H,xs=Hf if view=='front' else Hb; ix=np.clip(np.round((P[:,0]-xs[0])/vx).astype(int),0,len(xs)-1); return np.c_[P[:,0],P[:,1],H[ix,iy]]
def stamp(lo_,hi_,fn):
    for s in (1,-1):
        a,b=(lo_*[s,1,1],hi_*[s,1,1]); a,b=np.minimum(a,b),np.maximum(a,b); i0=np.maximum(((a-lo)/vx).astype(int),0); i1=np.minimum(((b-lo)/vx).astype(int)+1,sd.shape)
        sl=tuple(slice(p,q) for p,q in zip(i0,i1)); g=np.stack(np.meshgrid(_x[sl[0]]*s,_y[sl[1]],_z[sl[2]],indexing='ij'),-1); v=fn(g)
        ADD.append((sl,v*(1 if abs(lo_[0]+hi_[0])>1e-9 or s==1 else 0)))
def swell(view,at,r,h,turn=0,p=1.0):
    c=lift(view,at)[0]; h=h*1.35 if view=='back' and at[1]>.95 else h      # a thick, old school back
    if not np.isfinite(c).all(): print('nothing at',view,at); return
    ct,st=np.cos(np.radians(turn)),np.sin(np.radians(turn)); i=2 if view=='side' else 0; R=max(r)*1.9
    def fn(g):
        d=g-c; X=d[...,i]*ct+d[...,1]*st; Y=-d[...,i]*st+d[...,1]*ct; D=d[...,2-i]; return h*np.exp(-((X/r[0])**2+(Y/r[1])**2)**p-(D/.055)**4)*np.clip(g[...,0]/.004+.5,0,1)
    stamp(c-R,c+R,fn)
def line(view,pts,deep,wide=.006,ends=(0,0)):      # ends: how much is left at the start and the finish
    P=np.array(pts,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(8,int(t[-1]/.0012)); q=np.linspace(0,t[-1],n); C=np.c_[Pc_(t,P[:,0])(q),Pc_(t,P[:,1])(q)]; Q=lift(view,C); ok=np.isfinite(Q).all(1)
    if ok.sum()<4: print('no line',view,pts[0]); return
    k=q/t[-1]; amp=np.minimum(1,np.minimum(ends[0]+(1-ends[0])*k/.18,ends[1]+(1-ends[1])*(1-k)/.22)); Q=Q[ok]; amp=amp[ok]; i=2 if view!='side' else 0; Q[:,i]=ni.gaussian_filter1d(Q[:,i],4); T=cKDTree(Q)
    def fn(g):
        D,j=T.query(g.reshape(-1,3),distance_upper_bound=wide*2.6,workers=-1); o=np.isfinite(D); v=np.zeros(len(D)); v[o]=-deep*DEEP[view]*np.exp(-(D[o]/wide)**2)*amp[j[o]]; return v.reshape(g.shape[:-1])
    m=wide*2.6; stamp(Q.min(0)-m,Q.max(0)+m,fn)
def lay_():
    for sl,v in ADD: sd[sl]+=v.astype(np.float32)
    ADD.clear(); heights()
heights(); F_,B_,S__='front','back','side'
# ---------- masses first ----------
# back
swell(B_,(.040,1.365),(.034,.045),.0065,-20); swell(B_,(.022,1.255),(.017,.055),.0050,-12); swell(B_,(.060,1.300),(.020,.034),.0030,-20)
swell(B_,(.112,1.325),(.036,.021),.0085,22); swell(B_,(.142,1.282),(.040,.0155),.0090,16)
swell(B_,(.118,1.190),(.050,.060),.0110,30); swell(B_,(.085,1.110),(.036,.045),.0035,35)
swell(B_,(.026,1.030),(.0150,.085),.0115,-4); swell(B_,(0,1.405),(.016,.026),-.0030)
swell(B_,(.070,.845),(.045,.050),.0060,20); swell(B_,(.138,.850),(.020,.042),-.0080,-8)
# front of the trunk
swell(F_,(.100,1.280),(.055,.034),.0050,12); swell(F_,(.070,1.352),(.055,.022),.0030,8); swell(F_,(0,1.392),(.0115,.012),-.0070); swell(F_,(.060,1.428),(.030,.012),-.0060,8)
for y_,h_ in ((1.190,.0050),(1.121,.0055),(1.053,.0050)): swell(F_,(.034,y_),(.0235,.0265),h_,0,1.6)
swell(F_,(.028,.965),(.0210,.050),.0040,8,1.3); swell(F_,(.112,1.000),(.026,.038),.0060,-25)
# a neck to match: thicker, with the two cords from the ears to the notch
sl=tuple(slice(max(0,int((a-l)/vx)),int((b-l)/vx)) for a,b,l in zip((-.13,1.36,-.13),(.13,1.60,.11),lo)); g=np.stack(np.meshgrid(_x[sl[0]],_y[sl[1]],_z[sl[2]],indexing='ij'),-1); a=np.array([0,1.425,-.022]); d_=np.array([0,1.560,-.006])-a; t_=np.clip(((g-a)@d_)/(d_@d_),0,1); q_=g-a-t_[...,None]*d_
sd[sl]=-U(-sd[sl],np.sqrt((q_[...,0]/1.0)**2+(q_[...,1])**2+(q_[...,2]/1.0)**2)-(.0590-.004*t_),.020)
# legs, front
swell(F_,(.150,.660),(.0235,.110),.0065,-7); swell(F_,(.204,.620),(.024,.095),.0095,-3); swell(F_,(.205,.535),(.0150,.045),.0100,4,1.2); swell(F_,(.133,.505),(.0190,.038),.0165,16,1.3); swell(F_,(.062,.760),(.022,.055),.0050,10)
swell(F_,(.159,.428),(.0155,.019),.0065,0,1.5); swell(F_,(.171,.356),(.010,.013),.0040); swell(F_,(.212,.275),(.013,.070),.0050,14)
# legs, back
swell(B_,(.158,.610),(.0215,.095),.0085,12); swell(B_,(.112,.600),(.0225,.095),.0085,10)
swell(B_,(.168,.342),(.0225,.052),.0110,10); swell(B_,(.219,.352),(.0205,.048),.0090,14); swell(B_,(.160,.245),(.010,.045),.0035,14); swell(B_,(.243,.250),(.010,.045),.0035,14)
lay_()
# ---------- then the cuts between them ----------
# back: the diamond of the traps, shoulder blade, lats in slips, the tree in the small of the back
line(B_,((0,1.175),(.040,1.262),(.078,1.335),(.120,1.372)),.0035,.0065); line(B_,((.085,1.350),(.094,1.305),(.100,1.262)),.0040,.0070)
line(B_,((.100,1.296),(.135,1.308),(.172,1.330)),.0040,.0055); line(B_,((.092,1.256),(.130,1.260),(.180,1.288)),.0045,.0065)
for a,d_ in ((((.168,1.238),(.112,1.214),(.052,1.200)),.0022),(((.172,1.200),(.118,1.172),(.064,1.158)),.0030),(((.166,1.164),(.120,1.132),(.075,1.112)),.0018),(((.152,1.126),(.118,1.094),(.086,1.076)),.0024)): line(B_,a,d_,.0085,(.2,0))
line(B_,((.012,1.150),(.034,1.095),(.062,1.048),(.098,1.022),(.130,1.040)),.0045,.0070); line(B_,((.046,1.075),(.050,1.020),(.052,.965)),.0035,.0060)
for y0,y1,d_ in ((1.098,1.062,.0016),(1.052,1.022,.0022),(1.010,.984,.0018)): line(B_,((.007,y0),(.024,(y0+y1)/2-.004),(.046,y1)),d_,.0065)
for a in (((.052,1.352),(.028,1.318),(.006,1.300)),((.060,1.318),(.032,1.280),(.006,1.258)),((.044,1.276),(.024,1.238),(.006,1.214))): line(B_,a,.0014,.0060,(.2,.2))      # the fibers of the traps, fanning to the spine
line(B_,((0,1.400),(0,1.200),(0,.960)),.0030,.0060,(.5,.5)); swell(B_,(.036,.945),(.009,.011),-.0045)
# front: collarbones, the split in the chest, the brick wall, the V, ribs and side muscles
line(F_,((.020,1.394),(.055,1.400),(.100,1.408),(.150,1.424)),-.0055,.0065,(.8,.3)); line(F_,((.012,1.350),(.065,1.366),(.120,1.368),(.160,1.356)),.0028,.0065)
line(F_,((0,1.360),(0,1.290),(0,1.225)),.0030,.0060,(.4,1)); line(F_,((0,1.225),(0,1.120),(0,1.030)),.0050,.0055,(1,1)); line(F_,((0,1.020),(0,.960),(0,.900)),.0028,.0050,(1,.2)); swell(F_,(0,1.024),(.0055,.0075),-.0070)
for (x0,y0),(x1,y1) in (((.004,1.156),(.070,1.160)),((.004,1.087),(.070,1.092)),((.004,1.020),(.066,1.012))): line(F_,((x0,y0),((x0+x1)/2,(y0+y1)/2+.003),(x1,y1)),.0042,.0050,(1,.6))
line(F_,((.066,1.222),(.073,1.150),(.075,1.080),(.072,1.010),(.056,.940),(.036,.890)),.0045,.0065,(.6,.3)); line(F_,((.135,.985),(.108,.950),(.078,.912),(.050,.885)),.0060,.0075,(.4,.5))
line(F_,((.014,1.222),(.050,1.212),(.082,1.180),(.108,1.130)),.0025,.0070)
for a in (((.040,1.222),(.075,1.208)),((.044,1.190),(.082,1.172)),((.044,1.158),(.084,1.136)),((.040,1.124),(.082,1.098))): line(S__,(a[0],((a[0][0]+a[1][0])/2,(a[0][1]+a[1][1])/2+.004),a[1]),.0050,.0060,(.3,.6))
for a in (((-.010,1.215),(.030,1.236)),((-.012,1.180),(.030,1.206)),((-.014,1.146),(.030,1.174)),((-.016,1.112),(.028,1.140))): line(S__,(a[0],((a[0][0]+a[1][0])/2,(a[0][1]+a[1][1])/2-.003),a[1]),.0038,.0055,(.4,.4))
line(S__,((-.030,1.260),(-.024,1.170),(-.030,1.080)),.0045,.0070)
for a in (((-.010,1.085),(.045,1.058)),((-.012,1.055),(.045,1.022))): line(S__,(a[0],((a[0][0]+a[1][0])/2,(a[0][1]+a[1][1])/2+.004),a[1]),.0020,.0055)
line(F_,((.013,1.398),(.034,1.450),(.053,1.520)),-.0060,.0095,(1,.3))
# thighs
line(F_,((.148,.800),(.176,.710),(.184,.610),(.178,.530),(.172,.478)),.0075,.0085); line(F_,((.100,.770),(.113,.690),(.122,.610),(.137,.550),(.154,.480)),.0075,.0080)
line(F_,((.112,.880),(.094,.790),(.083,.690),(.088,.580),(.104,.478),(.120,.410)),.0045,.0065); line(F_,((.120,.462),(.140,.455),(.156,.472)),.0050,.0070); line(F_,((.180,.482),(.194,.482),(.210,.492)),.0040,.0070)
line(F_,((.161,.405),(.166,.380),(.170,.362)),-.0030,.0065,(1,1)); line(F_,((.178,.345),(.196,.250),(.222,.120)),-.0028,.0060); line(F_,((.190,.345),(.205,.260),(.226,.150)),.0030,.0050)
line(B_,((.118,.750),(.134,.620),(.150,.500)),.0070,.0080); line(B_,((.186,.720),(.186,.600),(.190,.480)),.0055,.0070); line(B_,((.080,.740),(.084,.620),(.108,.480)),.0040,.0065)
line(B_,((.182,.500),(.190,.455),(.196,.420)),-.0040,.0055); line(B_,((.124,.500),(.130,.455),(.142,.415)),-.0040,.0055); line(B_,((.020,.770),(.070,.752),(.125,.775)),.0050,.0080)
# calves: two heads over a heart-shaped edge, the cord below
line(B_,((.182,.450),(.190,.370),(.198,.285)),.0070,.0070); line(B_,((.136,.320),(.150,.288),(.172,.272),(.196,.286),(.220,.298),(.246,.325)),.0065,.0065)
line(B_,((.206,.250),(.226,.150),(.240,.080)),-.0030,.0070)
line(S__,((-.050,.400),(-.045,.300),(-.040,.200)),.0045,.0065); line(S__,((-.018,.400),(-.016,.300),(-.020,.180)),.0040,.0055); line(S__,((-.030,.800),(-.028,.650),(-.024,.480)),.0050,.0080); line(S__,((.030,.850),(.022,.700),(.014,.520)),.0025,.0070)
lay_()
