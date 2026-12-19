PALMS=[]; near_=lambda v:np.clip((.050-np.linalg.norm(v,axis=-1))/.012,0,1)
PA=[]   # (muscle, centre, axes, radii, way the fibers run): so paint and grain know what was laid on
for s in 'lr':
    S_,E_=bone('upperarm.'+s); W_=bone('hand.'+s)[0]; u=E_-S_; LA=np.linalg.norm(u); u/=LA
    v=W_-E_; LF=np.linalg.norm(v); uf=v/LF; v=v-v@u*u; v/=np.linalg.norm(v); w=np.cross(u,v); w*=np.sign(w[2])   # w looks to the front of him
    sl,g=sub((S_+E_)/2,.30); R=g-S_; a_,b_,c_=R@u,R@v,R@w; f=-sd[sl]
    el=lambda a0,b0,c0,ra,rb,rc,tilt=0:(lambda X,Y,Z,ct,st:eg(X*ct+Y*st,-X*st+Y*ct,Z,ra,rb,rc))(a_-a0,b_-b0,c_-c0,np.cos(tilt),np.sin(tilt))
    def lay(nm_,a0,b0,c0,ra,rb,rc,tilt=0):
        ct,st=np.cos(tilt),np.sin(tilt); PA.append((nm_,S_+u*a0+v*b0+w*c0,np.stack([u*ct+v*st,-u*st+v*ct,w]),np.array([ra,rb,rc]))); return el(a0,b0,c0,ra,rb,rc,tilt)
    bump=lambda a0,b0,c0,ra,rb,rc:np.exp(-(((a_-a0)/ra)**2+((b_-b0)/rb)**2+((c_-c0)/rc)**2)**2)
    soft=lambda x,k:ni.gaussian_filter(x,k)
    # iron out the thin loose strands of the upper arm, then melt the armpit: the new bellies go on top
    wt=bump(.15,-.005,0,.19,.10,.10); f=f*(1-wt)+soft(f,3)*wt
    # carve the dangling ends away, then fill a smooth hollow
    f=np.maximum(f,-np.maximum(el(.055,-.060,.030,.050,.034,.040),-1e9)*1.0-.0) if 0 else f
    wt=bump(.045,-.035,.015,.075,.060,.075); f=f*(1-wt)+(soft(f,11)-.010)*wt
    # shoulder cap
    f=U(f,lay('front-delts',.020,.016,-.002,.088,0.0535,0.0578,.10),.016)
    # biceps, two heads with the peak past the middle, and the cord that runs from under them into the armpit
    f=U(f,lay('biceps-short',.168,.042,.015,.088,0.0377,0.0265),.008); f=U(f,lay('biceps-long',.172,.046,-.017,.086,0.0361,0.0258),.008)
    f=U(f,lay('biceps-short',.085,-.004,.030,.085,0.0149,0.0157),.010)
    # triceps: the long head sweeps low from the armpit, the other two make the horseshoe
    f=U(f,lay('triceps-long',.120,-.050,.008,.118,0.0411,0.0314,-.04),.010); f=U(f,lay('triceps-medial',.185,-.040,.026,.078,0.0300,0.0212,.06),.007); f=U(f,lay('triceps-lateral',.160,-.042,-.028,.100,0.0376,0.0298),.010)
    sd[sl]=-f
    # forearm: thick just past the elbow, then a clean taper
    n_=-u-(-u@uf)*uf; n_/=np.linalg.norm(n_); sl,g=sub(E_+uf*.1,.18); R=g-E_; a_,b_,c_=R@uf,R@n_,R@w; f=-sd[sl]      # n_ looks back toward the biceps
    u,v,S_=uf,n_,E_; wt=bump(.075,0,0,.11,.07,.07); f=f*(1-wt)+soft(f,1.6)*wt
    f=U(f,lay('wrist-flexors',.085,.014,.010,.088,0.0327,0.0327),.008); f=U(f,lay('brachioradialis',.082,-.018,.012,.095,0.0327,0.0294),.008); f=U(f,lay('wrist-extensors',.085,-.012,-.018,.100,0.0327,0.0305),.010)
    f=U(f,el(-.004,-.004,0,.026,.024,.030),.012)       # a solid elbow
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
