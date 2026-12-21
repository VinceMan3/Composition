PALMS=[]; near_=lambda v:np.clip((.050-np.linalg.norm(v,axis=-1))/.012,0,1)
from scipy.interpolate import PchipInterpolator as Pc
# How much bigger than life each muscle is laid on. Old school arms: a full upper arm, and forearms to match.
BIG={'front-delts':1.03,'triceps-long':1.10,'triceps-lateral':1.11,'triceps-medial':1.10,'biceps-long':1.13,'biceps-short':1.13,'brachialis':1.08}; FORE=1.13
PA=[]   # (muscle, how far a point is from it, way the fibers run): so paint and grain know what was laid on
for s in os.environ.get('ARMS','lr'):
    S_,E_=bone('upperarm.'+s); W_=bone('hand.'+s)[0]; u=E_-S_; LA=np.linalg.norm(u); u/=LA
    v=W_-E_; LF=np.linalg.norm(v); uf=v/LF; v=v-v@u*u; v/=np.linalg.norm(v); w=np.cross(u,v); w*=np.sign(w[2])   # w looks to the front of him
    sl,g=sub((S_+E_)/2,.30); R=g-S_; a_,b_,c_=R@u,R@v,R@w; f=-sd[sl]
    el=lambda a0,b0,c0,ra,rb,rc,tilt=0:(lambda X,Y,Z,ct,st:eg(X*ct+Y*st,-X*st+Y*ct,Z,ra,rb,rc))(a_-a0,b_-b0,c_-c0,np.cos(tilt),np.sin(tilt))
    bump=lambda a0,b0,c0,ra,rb,rc:np.exp(-(((a_-a0)/ra)**2+((b_-b0)/rb)**2+((c_-c0)/rc)**2)**2)
    soft=lambda x,k:ni.gaussian_filter(x,k)
    soft=lambda x,k:ni.gaussian_filter(x,k)
    # iron out the thin loose strands of the upper arm, then melt the armpit: the new muscles go on top
    wt=bump(.15,-.005,0,.19,.10,.10); f=f*(1-wt)+(soft(f,3)+.004)*wt
    wt=bump(.045,-.035,.015,.075,.060,.075); f=f*(1-wt)+(soft(f,9)-.010)*wt
    # Each muscle is a row of slices: along the bone, forward (+) or back, toward his side (+) or away,
    # half its depth front to back, half its width. The slices are what give it a shape: change them here.
    def muscle(nm_,rows,O,F3,fib,g=None):
        K=np.array(rows,float); big=BIG.get(nm_,FORE); K[:,1:3]*=1+(big-1)*.55; K[:,3:]*=big; ks=[Pc(K[:,0],K[:,i]) for i in range(1,5)]; a0,a1=K[0,0],K[-1,0]
        def v_(p):
            d=p-O; a,b,c=(d@k for k in F3); t=np.clip(a,a0,a1); bb,cc,rb,rc=(k(t) for k in ks); X=(b-bb)/rb; Y=(c-cc)/rc; r=np.sqrt(X*X+Y*Y)+1e-9
            q=(r-1)*np.sqrt(((b-bb)**2+(c-cc)**2)/(r*r)+1e-12) if True else 0; return np.sqrt(np.maximum(q,0)**2+(a-t)**2)+np.minimum(q,0)
        PA.append((nm_,v_,fib)); return v_(g_box)
    g_box=g; F_=(u,v,w)
    f=U(f,muscle('front-delts',((-.050,.010,.004,.020,.022),(-.015,.013,.000,.047,.048),(.030,.010,-.006,.0505,.050),(.075,.006,-.016,.043,.036),(.115,.004,-.024,.026,.020),(.150,.003,-.027,.009,.008)),S_,F_,u),.010); f=U(f,el(.020,.012,-.004,.080,.0495,.0520),.012)
    tri=muscle('triceps-long',((-.005,-.026,.006,.012,.012),(.045,-.032,.012,.026,.020),(.100,-.035,.017,.0315,.0235),(.150,-.032,.018,.0285,.0225),(.200,-.026,.014,.017,.015),(.235,-.024,.008,.008,.008)),S_,F_,u)
    tri=U(tri,muscle('triceps-lateral',((.030,-.018,-.018,.010,.010),(.065,-.027,-.023,.024,.018),(.105,-.031,-.025,.0290,.0215),(.150,-.029,-.024,.0245,.0195),(.190,-.025,-.022,.0145,.0125),(.215,-.022,-.018,.006,.006)),S_,F_,u),.0035)
    tri=U(tri,muscle('triceps-medial',((.150,-.014,.026,.007,.007),(.200,-.015,.026,.0155,.0125),(.245,-.013,.022,.0135,.0105),(.280,-.012,.018,.007,.007)),S_,F_,u),.004)
    tri=U(tri,el(.235,-.017,0,.075,.0155,.0195),.006)                       # the flat tendon the two heads end on
    bic=muscle('biceps-long',((.035,.014,-.012,.008,.008),(.080,.022,-.012,.0175,.0145),(.130,.028,-.012,.0245,.0185),(.170,.030,-.012,.0265,.0195),(.210,.026,-.010,.0205,.0165),(.245,.018,-.005,.0115,.011),(.285,.010,.000,.006,.007)),S_,F_,u)
    bic=U(bic,muscle('biceps-short',((.030,.010,.014,.008,.008),(.075,.019,.015,.0165,.0145),(.125,.026,.015,.0235,.0175),(.160,.0275,.015,.0250,.0180),(.200,.024,.013,.0195,.0155),(.240,.017,.008,.0110,.0105),(.280,.010,.003,.006,.006)),S_,F_,u),.0028)
    bra=muscle('brachialis',((.120,.000,-.020,.006,.007),(.165,.003,-.026,.0135,.0110),(.210,.006,-.026,.0170,.0130),(.250,.008,-.020,.0145,.0125),(.290,.008,-.008,.009,.010)),S_,F_,u)
    f=U(f,U(U(tri,bra,.0035),bic,.0035),.007)
    f=U(f,el(.285,-.020,.004,.024,.0125,.0140),.007); f=U(f,el(.280,-.003,.031,.013,.0105,.0095),.008)      # the point of the elbow, and the knob inside it
    sd[sl]=-f
    # the forearm: thick just past the elbow, wide from the front and flat from the side, then a clean taper
    n_=-u-(-u@uf)*uf; n_/=np.linalg.norm(n_); sl,g=sub(E_+uf*.06,.21); R=g-E_; a_,b_,c_=R@uf,R@n_,R@w; f=-sd[sl]; g_box=g; F_=(uf,n_,w)      # n_ looks forward, on the side the elbow bends to
    wt=bump(.075,0,0,.11,.07,.07); f=f*(1-wt)+(soft(f,2.2)+.0015)*wt
    fl_=muscle('wrist-flexors',((-.012,.003,.029,.009,.008),(.025,.010,.028,.0185,.0165),(.060,.012,.024,.0225,.0190),(.095,.012,.018,.0200,.0170),(.140,.010,.010,.0125,.0120),(.185,.008,.006,.0075,.0080),(.225,.007,.004,.0045,.0050)),E_,F_,uf)
    fl_=U(fl_,muscle('wrist-flexors',((-.005,-.012,.024,.008,.008),(.045,-.013,.026,.0180,.0150),(.090,-.011,.021,.0165,.0140),(.150,-.006,.013,.0100,.0095),(.215,-.002,.010,.0050,.0055)),E_,F_,uf),.003)
    ex_=muscle('wrist-extensors',((-.020,-.004,-.026,.008,.008),(.030,-.010,-.027,.0180,.0150),(.070,-.012,-.024,.0200,.0165),(.110,-.011,-.018,.0165,.0145),(.160,-.008,-.012,.0100,.0105),(.220,-.005,-.007,.0055,.0070)),E_,F_,uf)
    ex_=U(ex_,muscle('wrist-extensors',((.005,-.018,-.006,.007,.007),(.060,-.021,-.005,.0145,.0125),(.110,-.018,-.002,.0125,.0110),(.170,-.011,.000,.0070,.0070)),E_,F_,uf),.003)
    br_=muscle('brachioradialis',((-.078,.004,-.021,.007,.006),(-.040,.007,-.027,.0135,.0100),(.005,.011,-.030,.0190,.0140),(.045,.014,-.028,.0205,.0155),(.085,.013,-.022,.0170,.0135),(.125,.010,-.016,.0100,.0095),(.175,.007,-.012,.0050,.0055)),E_,F_,uf)
    f=U(f,U(U(ex_,fl_,.004),br_,.003),.006)
    f=U(f,el(-.004,-.006,.002,.024,.020,.026),.012)       # a solid elbow
    sd[sl]=-f
    # the hand: filled in like a real one, a padded palm, a thumb with some meat on it and round fingers; no bones showing
    HB=[b+k+'.'+s for b in ('index','middle','ring','pinky','thumb') for k in '123']; pts=np.array([bone(b) for b in HB]); K=pts[[0,3,6,9],0]; mid=(W_+K.mean(0))/2
    sl,g=sub((W_+pts.reshape(-1,3).mean(0))/2,.135); f=-sd[sl]
    def rod(p,q,r0,r1): d=q-p; t=np.clip(((g-p)@d)/(d@d),0,1); return np.linalg.norm(g-p-t[...,None]*d,axis=-1)-(r0+(r1-r0)*t)
    ax_=K.mean(0)-W_; LH=np.linalg.norm(ax_); ax_/=LH; across=K[3]-K[0]; across/=np.linalg.norm(across); pn=np.cross(ax_,across); tips=pts[[2,5,8],1].mean(0)
    pn*=np.sign((tips-K.mean(0))@pn) or 1                       # out of the palm
    palm=None
    for j,r_ in enumerate((.0135,.0140,.0135,.0125)):
        q_=rod(W_+across*(j-1.5)*.0105,K[j],.0150,r_); palm=q_ if palm is None else U(palm,q_,.010)
    palm=U(palm,rod(W_+pn*.006+across*.016,K[3]*.55+W_*.45+pn*.008+across*.004,.013,.012),.010)     # heel of the hand, little finger side
    palm=U(palm,rod(pts[12,0]+pn*.003,pts[12,1]+pn*.002,.0165,.0135),.012)                            # base of the thumb
    R_=((.0112,.0103,.0094),(.0115,.0106,.0096),(.0110,.0101,.0092),(.0098,.0090,.0082),(.0135,.0122,.0105)); fin=[]
    for j in range(5):
        a=[rod(*pts[3*j+i],R_[j][i],(R_[j][i+1] if i<2 else R_[j][i]*.86)) for i in range(3)]; q_=U(U(a[0],a[1],.002),a[2],.002)
        for i in (1,2): q_=U(q_,np.linalg.norm(g-pts[3*j+i,0],axis=-1)-R_[j][i]*1.05,.003)          # a knuckle, just a hint
        fin.append(q_)
    hand=palm
    for q_ in fin[:4]: hand=U(hand,q_,.0035)
    hand=U(hand,fin[4],.006); both=np.minimum.reduce([np.abs(fin[0]-fin[1])+np.maximum(fin[0],fin[1]),np.abs(fin[1]-fin[2])+np.maximum(fin[1],fin[2]),np.abs(fin[2]-fin[3])+np.maximum(fin[2],fin[3])])
    along=(g-W_)@ax_; wt=np.clip((along+.004)/.022,0,1); near=np.clip((.030-hand)/.010,0,1)      # only where the hand is, never the cheek beside it
    wrist=np.clip(1-np.abs(along+.012)/.045,0,1)*np.clip((.045-np.linalg.norm(g-W_-along[...,None]*ax_,axis=-1))/.01,0,1); f=f*(1-wrist)+(soft(f,2.2)-.0012)*wrist
    f=f*(1-wt*near)+np.maximum(f+.030,hand+.004)*wt*near; f=U(f,hand,.004)
    b_=np.exp(-((along-.002)/.020)**4)*near_(g-W_-along[...,None]*ax_); f=f*(1-b_)+soft(f,3.2)*b_
    sd[sl]=-f; PALMS.append((W_,ax_,hand.shape))
