"""Round 3 sculpting, between clay.py and the render: python sculpt.py pose
Fuller arms, a clean armpit, the head, trunks, cuts between the muscles, and grain that follows the real fibers."""
import sys,json,numpy as np,time
from scipy import ndimage as ni
from scipy.spatial import cKDTree
import scipy.sparse as sp
from skimage import measure
import os; GR_=float(os.environ.get('GRAIN','.35')); CUT=float(os.environ.get('CUT','1')); pose=sys.argv[1]; t0=time.time(); say=lambda *a:print(*a,f'{time.time()-t0:.0f}s',flush=True)
J=json.load(open('poses.json'));P=J['out'][pose]; B=np.load(pose+'.npz'); S=np.load(pose+'.npz.vol.npz'); PN=J['parts']
sd=S['sd'].astype(np.float32); lo=S['lo']; vx=float(S['vx'])
bone=lambda n:(np.array(P['head'][P['names'].index(n)]),np.array(P['tail'][P['names'].index(n)]))
def U(a,b,k): hh=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-hh)+a*hh-k*hh*(1-hh)
def C(a,b,k): return -U(-a,b,k)
def eg(X,Y,Z,a,b,c):
    k=np.sqrt((X/a)**2+(Y/b)**2+(Z/c)**2); k2=np.sqrt((X/a**2)**2+(Y/b**2)**2+(Z/c**2)**2)+1e-9; return k*(k-1)/k2
def sub(c,r):
    i0=np.maximum(((c-r-lo)/vx).astype(int),0); i1=np.minimum(((c+r-lo)/vx).astype(int),sd.shape)
    return tuple(slice(a,b) for a,b in zip(i0,i1)),np.stack(np.meshgrid(*[np.arange(a,b) for a,b in zip(i0,i1)],indexing='ij'),-1)*vx+lo
# ---- arms: whole bellies laid over the thin ones
if os.environ.get('ONLY')=='trunk': sd=np.load('pre.npz')['sd']; exec(open('body.py').read()); say('body'); exec(open('quick.py').read()); sys.exit()
exec(open('arms.py').read())
for s in (-1,1):      # a loose nub under the outer chest
    sl,g=sub(np.array([.103*s,1.205,.09]),.07); k=np.exp(-(((g-[.103*s,1.205,.09])/[.034,.026,.06])**2).sum(-1)**2); sd[sl]=sd[sl]*(1-k)+(ni.gaussian_filter(sd[sl],7)-.002)*k
say('arms')
for s in (-1,1):      # the slope from neck to shoulder, filled and smooth
    sl,g=sub(np.array([.07*s,1.47,-.04]),.13); Rr=g-[.072*s,1.468,-.048]; f=-sd[sl]; k=np.exp(-((Rr/[.075,.055,.06])**2).sum(-1)**2); f=f*(1-k)+(ni.gaussian_filter(f,8)+.0095)*k     # f is negative inside, so this takes the top down
    ct,st=np.cos(-.42*s),np.sin(-.42*s); X=Rr[...,0]*ct+Rr[...,1]*st; Y=-Rr[...,0]*st+Rr[...,1]*ct; sd[sl]=-U(f,eg(X,Y+.013,Rr[...,2]+.008,.088,.024,.033),.022); sd[sl]=sd[sl]*(1-k)+ni.gaussian_filter(sd[sl],3.5)*k
if pose=='tribute':      # fill behind the collarbone under the raised arm
    a,b=bone('neck')[0]+[0,-.015,-.015],bone('upperarm.l')[0]; sl,g=sub((a+b)/2,.19); d_=b-a; t_=np.clip(((g-a)@d_)/(d_@d_),0,1); sd[sl]=-U(-sd[sl],np.linalg.norm(g-a-t_[...,None]*d_,axis=-1)-.046,.03)
# ---- feet: a padded heel, a full outer edge and ball, five toes, and a flat sole on the floor
for s in 'lr':
    for bn,shapes in (('foot.',(((.083,.0305,-.034),(.024,.0240,.030)),((.104,.0185,-.010),(.126,.0180,.058),.0115,.0115),((.078,.0195,.070),(.126,.0175,.060),.0125,.0105))),
                      ('toes.',tuple(((x0,.0200,.084),(x1,.0068+r1,z1),r0,r1) for x0,x1,z1,r0,r1 in ((.079,.0785,.1275,.0125,.0112),(.0965,.0985,.1270,.0090,.0082),(.1085,.1120,.1215,.0086,.0077),(.1200,.1245,.1145,.0082,.0073),(.1305,.1355,.1060,.0080,.0070))))):
        qf,df=np.array(P['mats']).reshape(-1,2,4)[P['names'].index(bn+s)]; T=lambda v:(lambda v:v+2*np.cross(qf[:3],np.cross(qf[:3],v)+qf[3]*v)+2*(qf[3]*df[:3]-df[3]*qf[:3]+np.cross(qf[:3],df[:3])))(np.array(v)*[1 if s=='l' else -1,1,1])
        sl,g=sub(T((.10,.02,.05 if bn=='foot.' else .10)),.13); f=-sd[sl]
        for sh in shapes:
            if len(sh)==2: c_=T(sh[0]); L_=np.stack([T(np.array(sh[0])+e_)-c_ for e_ in np.eye(3)*[1 if s=='l' else 1,1,1]]); X=(g-c_)@L_.T; f=U(f,eg(*np.moveaxis(X,-1,0),*sh[1]),.008)
            else: a,b=T(sh[0]),T(sh[1]); d_=b-a; t_=np.clip(((g-a)@d_)/(d_@d_),0,1); f=U(f,np.linalg.norm(g-a-t_[...,None]*d_,axis=-1)-(sh[2]+(sh[3]-sh[2])*t_),.0022 if bn=='toes.' else .008)
        sd[sl]=-np.maximum(f,.0070-g[...,1])
# ---- a touch of body fat: the trunk softens first, the limbs hardly at all
hipb,chestb=bone('pelvis')[0],bone('neck')[0]; g1=ni.gaussian_filter(sd,2.0); Yg=np.arange(sd.shape[1])*vx+lo[1]; up_=np.clip((Yg-.93)/.06,0,1)*np.clip((chestb[1]-.10-Yg)/.10,0,1)
Xg=np.abs(np.arange(sd.shape[0])*vx+lo[0]-hipb[0]); inn=np.clip((.22-Xg)/.04,0,1); wt=.18+.50*up_[None,:,None]*inn[:,None,None]; sd=sd*(1-wt)+(g1+.0011)*wt; del g1,wt
q0,d0=np.array(P['mats']).reshape(-1,2,4)[P['names'].index('pelvis')]; c_=np.array([0,.815,-.005]); c_=c_+2*np.cross(q0[:3],np.cross(q0[:3],c_)+q0[3]*c_)+2*(q0[3]*d0[:3]-d0[3]*q0[:3]+np.cross(q0[:3],d0[:3]))
sl,g=sub(c_,.11); k=np.exp(-(np.linalg.norm((g-c_)/[.045,.042,.070],axis=-1))**4); sd[sl]=sd[sl]*(1-k)+(ni.gaussian_filter(sd[sl],7)+.004)*k     # no hollow where the legs meet
if os.environ.get('ONLY'): np.savez('pre.npz',sd=sd)
exec(open('body.py').read()); say('body')      # every muscle of the trunk and legs, by name
if os.environ.get('ONLY')=='body': exec(open('quick.py').read()); sys.exit()
# ---- head (as in round 2, on the finer grid)
M=np.array(P['mats']).reshape(-1,2,4)[P['names'].index('head')]
q,d=M; Rm=lambda v:v+2*np.cross(q[:3],np.cross(q[:3],v)+q[3]*v)
tr=2*(q[3]*d[:3]-d[3]*q[:3]+np.cross(q[:3],d[:3])); Rmat=np.stack([Rm(e) for e in np.eye(3)],1)
sl,g=sub(Rm(np.array([0,1.606,-.01]))+tr,.19)
h=((g-tr)@Rmat-[0,1.53,-.01])/1.07+[0,1.53,-.01]
x=np.abs(h[...,0]); sx=h[...,0]; y=h[...,1]-1.606; z=h[...,2]+.01
def ell(cx,cy,cz,a,b,c_,tilt=0):
    X=x-cx;Y=y-cy;Z=z-cz; ct,s=np.cos(tilt),np.sin(tilt); Y,Z=Y*ct-Z*s,Y*s+Z*ct; return eg(X,Y,Z,a,b,c_)
exec(open('face.py').read())
ish=f<.004; body=-sd[sl]
# a slim throat under the jaw, so the chin and the line of the jaw stand clear: the front of the neck is cut back
# on a slant from the notch up to the jaw, rounded at the sides, and the two cords from behind the ears to the notch are put back on it
zt=.012+.45*np.clip(-.112-y,0,None)+6.0*x**2; low=np.clip((y+.235)/.03,0,1); throat=(zt-z)*low+(1-low)*.05; body=C(body,throat,.010)
cords=np.minimum(*[np.sqrt((sx-s_*(.054-.042*tq))**2+(y-(-.072-.135*tq))**2+(z-(-.002+.054*tq))**2)-(.0115-.0025*tq) for s_ in (-1,1) for tq in [np.clip(((sx*s_-.054)*-.042+(y+.072)*-.135+(z+.002)*.054)/(.042**2+.135**2+.054**2),0,1)]])
body=U(body,cords,.012)
egg=ell(0,0,0,.08,.12,.11); body=-U(-body,-np.minimum((y+.075+.035*np.clip(z/.05,0,1))*.8,.02-egg).clip(-.06,.03),.018)      # make room for the head, easing out of the neck with no step
na=bone('neck')[0]+[0,0,-.004]; nb=Rm(np.array([0,1.590,-.034]))+tr; dn=nb-na; tn=np.clip(((g-na)@dn)/(dn@dn),0,1); nape=np.linalg.norm(g-na-tn[...,None]*dn,axis=-1)-.047; nape=C(nape,throat,.010)
sd[sl]=-U(U(body,f,.016),nape,.030); kn=np.exp(-((y+.070)/.034)**4)*np.clip((.004-z)/.03,0,1); sd[sl]=sd[sl]*(1-kn)+ni.gaussian_filter(sd[sl],6)*kn; ish=ish&(kn<.5); keep=sd[sl].copy(); sd=ni.gaussian_filter(sd,.8); sd[sl]=np.where(ish|(np.abs(y)<.12)&(y>-.08-.035*(z>.03)),ni.gaussian_filter(keep,.5),sd[sl]); say('head')
lb_,_=ni.label(sd>0); big_=np.bincount(lb_.ravel()); big_[0]=0; sd[(lb_>0)&(lb_!=big_.argmax())]=-.004; del lb_
V,F,N,_=measure.marching_cubes(sd,0); F=F.astype(np.int64)
# one finer mesh: every triangle in four
e=np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); key=e[:,0]*len(V)+e[:,1]; uq,inv=np.unique(key,return_inverse=True); m=inv.reshape(3,-1)+len(V)
V=np.vstack([V,(V[uq//len(V)]+V[uq%len(V)])/2]); a,b,c=F.T; F=np.vstack([np.c_[a,m[0],m[2]],np.c_[m[0],b,m[1]],np.c_[m[2],m[1],c],np.c_[m[0],m[1],m[2]]]); n=len(V)
for _ in range(2):    # settle the new points on the true surface
    v=ni.map_coordinates(sd,V.T,order=1); G=np.stack([ni.map_coordinates(q_,V.T,order=1) for q_ in np.gradient(sd)],1) if _==0 else G
    V=V-(v/np.maximum((G**2).sum(1),1e-9))[:,None].clip(-1,1)*G
Nn=-G/np.linalg.norm(G,axis=1,keepdims=True); Vw=V*vx+lo
# the head gets a finer mesh still, settled on the exact shapes rather than the blocks
def headf(h):
    L_=dict(globals()); L_.update(x=np.abs(h[:,0]),sx=h[:,0],y=h[:,1]-1.606,z=h[:,2]+.01)
    def ell(cx,cy,cz,a,b,c_,tilt=0):
        X=L_['x']-cx;Y=L_['y']-cy;Z=L_['z']-cz; ct,s=np.cos(tilt),np.sin(tilt); Y,Z=Y*ct-Z*s,Y*s+Z*ct; return eg(X,Y,Z,a,b,c_)
    L_['ell']=ell; exec(open('face.py').read(),L_); return L_['f'].astype(np.float64)
toH=lambda p:((p-tr)@Rmat-[0,1.53,-.01])/1.07+[0,1.53,-.01]
H=toH(Vw); inh=(np.linalg.norm((H-[0,1.62,-.01])/[.11,.15,.14],axis=1)<1)&(H[:,1]>1.606-.085-.030*np.clip((H[:,2]+.01)/.04,0,1))
hf=inh[F].all(1); Fh=F[hf]; e=np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); ek=e[:,0]*n+e[:,1]; hk=np.unique(np.sort(np.vstack([Fh[:,[0,1]],Fh[:,[1,2]],Fh[:,[2,0]]]),1)@[n,1]); pos_=np.searchsorted(hk,ek).clip(0,len(hk)-1); mk=np.where(hk[pos_]==ek,pos_+n,-1).reshape(3,-1).T
Vw=np.vstack([Vw,(Vw[hk//n]+Vw[hk%n])/2]); Nn=np.vstack([Nn,(Nn[hk//n]+Nn[hk%n])/2]); cnt=(mk>=0).sum(1); out=[F[cnt==0]]
for i in range(3):      # triangles on the border split by how many sides were cut
    a,b,c,ma=F[:,i],F[:,(i+1)%3],F[:,(i+2)%3],mk[:,i]; mb,mc=mk[:,(i+1)%3],mk[:,(i+2)%3]
    q1=(cnt==1)&(ma>=0); out+=[np.c_[a,ma,c][q1],np.c_[ma,b,c][q1]]
    q2=(cnt==2)&(mc<0); out+=[np.c_[ma,b,mb][q2],np.c_[a,ma,mb][q2],np.c_[a,mb,c][q2]]
q3=cnt==3; a,b,c=F[q3].T; ma,mb,mc=mk[q3].T; out+=[np.c_[a,ma,mc],np.c_[ma,b,mb],np.c_[mc,mb,c],np.c_[ma,mb,mc]]; F=np.vstack(out); n=len(Vw)
H=toH(Vw); hi=np.where((np.linalg.norm((H-[0,1.62,-.01])/[.11,.15,.14],axis=1)<1)&(H[:,1]>1.606-.085-.030*np.clip((H[:,2]+.01)/.04,0,1)))[0]; h=H[hi]
for _ in range(4):
    v=headf(h); gr=np.stack([(headf(h+d_)-headf(h-d_))/8e-4 for d_ in np.eye(3)*4e-4],1); ln=np.linalg.norm(gr,axis=1,keepdims=True)+1e-6
    if _==0:      # only the face and the ears need the exact shape; everywhere else it eases away, so no seam shows on the jaw or the nape
        fx,fy,fz=np.abs(h[:,0]),h[:,1]-1.606,h[:,2]+.01; st_=lambda a:(lambda t:t*t*(3-2*t))(np.clip(a,0,1))
        face_=st_((fz-.012)/.030)*st_((fy+.084)/.026); ears_=st_((fx-.066)/.005)*st_((.046-np.abs(fy+.002))/.012)*st_((.052-np.abs(fz+.012))/.012); wh=np.maximum(face_,ears_)*np.clip((.008-np.abs(v))/.005,0,1)
    h=h-((v/ln[:,0]).clip(-.002,.002)*wh)[:,None]*gr/ln
Vw[hi]=(((h-[0,1.53,-.01])*1.07+[0,1.53,-.01])@Rmat.T)+tr; V=(Vw-lo)/vx
say('mesh',n,len(F))
e=np.vstack([F[:,:2],F[:,1:],F[:,[2,0]]]); A=sp.coo_matrix((np.ones(len(e),np.float32),(e[:,0],e[:,1])),shape=(n,n)).tocsr(); A=A+A.T; A.data[:]=1; A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1)).astype(np.float32)@A
def smooth(v,it,k=.7):
    v=v.astype(np.float32)
    for _ in range(it): v=(1-k)*v+k*(A@v)
    return v
_,I=cKDTree(B['V']).query(Vw,workers=-1)
hh=((Vw-tr)@Rmat-[0,1.53,-.01])/1.07+[0,1.53,-.01]; onhead=np.linalg.norm((hh-[0,1.62,-.01])/[.1,.135,.13],axis=1)<1
hy=hh[:,1]-1.606; hz=hh[:,2]+.01; line=.078-.026*np.clip((np.abs(hh[:,0])-.034)/.02,0,1)*np.clip((hz-.01)/.03,0,1)-np.clip((.040-hz)/.05,0,1)*.075-np.clip((-.02-hz)/.06,0,1)*.045
ear=((np.abs(hh[:,0])-.078)/.013)**2+((hy-.012)/.031)**2+((hz+.010)/.021)**2; ishair=onhead&(hy>line+.002)&(ear>1)
hf_=np.where(onhead)[0]; L_=dict(globals()); L_.update(x=np.abs(hh[hf_,0]),sx=hh[hf_,0],y=hh[hf_,1]-1.606,z=hh[hf_,2]+.01)
def _el(cx,cy,cz,a,b,c_,tilt=0):
    X=L_['x']-cx;Y=L_['y']-cy;Z=L_['z']-cz; ct,s=np.cos(tilt),np.sin(tilt); return eg(X,Y*ct-Z*s,Y*s+Z*ct,a,b,c_)
L_['ell']=_el; exec(open('face.py').read(),L_); on_=np.zeros(n,bool); BALD=L_['hair'].min()>.5; on_[hf_]=(L_['hair']<.0009)&(ear[hf_]>1); ishair=on_|(ishair&(hz<-.02)&(hy>line+.004)&(not BALD))      # hair is colored as far as its own shape goes
part=np.where(onhead,255,B['part'][I]).astype(int); piece=np.where(onhead,999,B['piece'][I]); rest=smooth(B['rest'][I],6)
# ---- which muscle, with the ragged borders ironed out
grp=dict(); GR=[('chest-upper',),('chest-middle','chest-lower'),('front-delts',),('side-delts',),('rear-delts',),('biceps-long',),('biceps-short',),('brachialis',),('triceps-long',),('triceps-lateral',),('triceps-medial',),('brachioradialis',),('wrist-flexors',),('wrist-extensors',),('traps-upper','traps-middle','traps-lower','rhomboids'),('lats','teres-major','teres-minor'),('infraspinatus',),('abs',),('external-oblique',),('serratus',),('rectus-femoris',),('vastus-lateralis',),('vastus-medialis',),('sartorius',),('tfl','glute-med'),('adductor-longus','adductor-magnus','gracilis','pectineus'),('gastroc-medial',),('gastroc-lateral',),('soleus',),('tibialis-anterior',)]
lab=np.zeros(n,int)
for i,gr in enumerate(GR):
    for p_ in gr: lab[part==PN.index(p_)+1]=i+1
nm={g_[0]:i+1 for i,g_ in enumerate(GR)}; best=np.full(n,.0045); laid=np.zeros(n,bool); lfib=np.zeros((n,3),np.float32)
for nm_,fn_,way in PA:      # what was laid on wins wherever it shows
    v_=fn_(Vw); k=(v_<best)&~onhead; best[k]=v_[k]; laid|=k; lfib[k]=way
    if nm_!='front-delts': lab[k]=nm[nm_]
    else: laid&=~k
side=np.sign(Vw[:,0]); one=np.zeros((n,len(GR)+1),np.float32); one[np.arange(n),lab]=1; one=smooth(one,45); lab=one.argmax(1)
onhand=np.zeros(n,bool)
for W_,ax_,_ in PALMS: t_=(Vw-W_)@ax_; onhand|=(t_>-.004)&(t_<.24)&(np.linalg.norm(Vw-W_-t_[:,None]*ax_,axis=1)<.085)&~onhead
lab[onhand]=0
ed=e[lab[e[:,0]]!=lab[e[:,1]]]; mid=(Vw[ed[:,0]]+Vw[ed[:,1]])/2; kp=(lab[ed]>0).all(1); mid=mid[kp]; pair=np.sort(lab[ed[kp]],1)
dep=np.ones(len(mid)); nm={g_[0]:i+1 for i,g_ in enumerate(GR)}
def cut(a,b,v): dep[(pair==sorted((nm[a],nm[b]))).all(1)]=v
cut('abs','external-oblique',.35); cut('serratus','external-oblique',.5); cut('serratus','lats',.6); cut('chest-upper','chest-middle',.45); cut('abs','chest-middle',.6); cut('side-delts','front-delts',.75); cut('biceps-long','biceps-short',.6)
dep[pair.min(1)>=21]=.55; dep[mid[:,1]<.62]*=.6
D,k=cKDTree(mid).query(Vw,workers=-1,distance_upper_bound=.03); ok=np.isfinite(D); k=np.where(ok,k,0); D=np.where(ok,D,1); groove=smooth(np.exp(-(D/.0038)**2)*dep[k]*ok,3); pillow=smooth((1-np.exp(-(D/.013)**2))*(lab>0),6)
say('cuts')
# ---- grain: follow the fibers both ways and average a fixed speckle along the way
fb=B['fib'][I].astype(np.float32)
def fan(names,to,w=1):
    global fb
    for s in (-1,1):
        k=(side==s)&np.isin(part,[PN.index(a)+1 for a in names]); v=np.array([to[0]*s,*to[1:]])-Vw[k]; fb[k]=v/np.linalg.norm(v,axis=1,keepdims=True)
S0=bone('upperarm.r')[0]*[-np.sign(bone('upperarm.r')[0][0]),1,1]; S0=np.abs(S0)*[1,1,np.sign(S0[2])]
fan(('chest-upper','chest-middle','chest-lower'),S0+[.07,.015,.02])
fb[laid]=lfib[laid]
fb-= (fb*Nn).sum(1,keepdims=True)*Nn; fb/=np.linalg.norm(fb,axis=1,keepdims=True)+1e-9
# smooth the directions as undirected lines
Q=np.stack([fb[:,i]*fb[:,j] for i,j in ((0,0),(1,1),(2,2),(0,1),(0,2),(1,2))],1); Q=smooth(Q,70)
MM=np.empty((n,3,3),np.float32)
for c_,(i,j) in enumerate(((0,0),(1,1),(2,2),(0,1),(0,2),(1,2))): MM[:,i,j]=MM[:,j,i]=Q[:,c_]
w=fb.copy()
for _ in range(12): w=np.einsum('nij,nj->ni',MM,w); w/=np.linalg.norm(w,axis=1,keepdims=True)+1e-12
fb=w; del MM,Q
cs=.004; dm=np.ceil((Vw.max(0)-Vw.min(0)+.06)/cs).astype(int); l2=Vw.min(0)-.03; fld=np.zeros((*dm,3),np.float32); ii=((Vw-l2)/cs).astype(int); fld[ii[:,0],ii[:,1],ii[:,2]]=fb
idx=ni.distance_transform_edt(~(np.abs(fld).sum(-1)>0),return_distances=False,return_indices=True); fld=fld[idx[0],idx[1],idx[2]]; del idx
rng=np.random.default_rng(5); tiles=[ni.gaussian_filter(rng.normal(size=(96,96,96)).astype(np.float32),1,mode='wrap') for _ in range(3)]; tiles=[t/t.std() for t in tiles]
def noise(t,p,lam): return ni.map_coordinates(t,(p/lam*2.2%96).T.astype(np.float32),order=1,mode='grid-wrap')
scales=((.0105,.0095,9),(.0052,.006,8),(.0026,.0036,7)); out=[]
for t,(lam,h_,K) in zip(tiles,scales):
    if GR_==0: out.append(np.zeros(n)); continue
    acc=noise(t,Vw,lam)
    for s in (-1,1):
        p_=Vw.copy(); d_=fb*s
        for _ in range(K):
            p_=p_+d_*h_; j=((p_-l2)/cs).astype(int).clip(0,dm-1); nd=fld[j[:,0],j[:,1],j[:,2]]; sg=np.sign((nd*d_).sum(1,keepdims=True)); sg[sg==0]=1; d_=nd*sg
            acc+=noise(t,p_,lam)
    acc/=np.sqrt(2*K+1); out.append(acc/acc[lab>0].std())
say('grain')
GA={'chest-middle':.90,'chest-upper':.90,'front-delts':1.,'side-delts':1.,'rear-delts':1.,'biceps-long':.85,'biceps-short':.85,'triceps-long':1.1,'triceps-lateral':1.1,'triceps-medial':1.,'brachialis':.9,'brachioradialis':1.05,'wrist-flexors':1.05,'wrist-extensors':1.05,'abs':.16,'external-oblique':.42,'serratus':.38,'lats':1.,'traps-upper':.9,'infraspinatus':1.,'rectus-femoris':1.1,'vastus-lateralis':1.1,'vastus-medialis':1.1,'sartorius':.8,'adductor-longus':.9,'tfl':.8,'gastroc-medial':1,'gastroc-lateral':1,'soleus':.8,'tibialis-anterior':.9}
amp=np.full(n,.55,np.float32)
for k_,v_ in GA.items(): amp[lab==nm[k_]]=v_
amp[onhead]=0; amp[part==255]=0; nonm=np.isin(piece,[i for i,q_ in enumerate(J['pieces']) if q_['part'] is None and q_['name']!='Trunk']); amp[nonm&~laid&(lab==0)]=.1; amp[lab==0]=np.minimum(amp[lab==0],.22); amp[onhand]=0; groove[onhand]=0
amp=smooth(amp,14)*(1-.7*groove)
# sharp valleys, round tops: strands pressed together
strand=lambda a:1-np.exp(-np.clip(a+1.1,0,None)**1.0*1.1)-.62
gA,gB,gC=[smooth(strand(a),1,.5) for a in out]; grain=.0026*gA+.0014*gB+.0006*gC
ao=smooth(np.where(onhead|laid,1,B['ao'][I]),20)
V2=Vw+Nn*(.86*GR_*amp*grain-CUT*(.0030*groove-.0022*pillow)*(~onhead))[:,None]
valley=np.clip(-(gA*.25+gB*.5+gC*.3)-.02,0,.5)*1.6*amp*GR_
wide=ni.gaussian_filter(sd,3.2); cav=smooth(ni.map_coordinates(wide,V.T,order=1),6)
np.savez(pose+'.fig.npz',V=V2,F=F,cav=cav/vx,ao=ao,part=part,piece=piece,hair=ishair,fib=fb,groove=groove,valley=valley,lab=lab,rh=rest[:,1],face=P['face']); say('figure')
# ---- trunks: cut along clean lines drawn on the hips themselves
SH=pose.startswith('boxer'); q,d=np.array(P['mats']).reshape(-1,2,4)[P['names'].index('pelvis')]; Rm=lambda v:v+2*np.cross(q[:3],np.cross(q[:3],v)+q[3]*v)
tp=2*(q[3]*d[:3]-d[3]*q[:3]+np.cross(q[:3],d[:3])); Rp=np.stack([Rm(e_) for e_ in np.eye(3)],1); cen=Rp@np.array([0,.82 if SH else .90,0])+tp
sl,g=sub(cen,.36 if SH else .26); z0=np.array([s_.start for s_ in sl]); h=(g-tp)@Rp; body=sd[sl]
if not SH:
    soft=ni.gaussian_filter(np.maximum(ni.gaussian_filter(body,13)+.0060,ni.gaussian_filter(body,6)+.0052),2.5)   # cloth pulled smooth over the muscle
    # a natural, modest front
    k=(np.abs(h[...,0])<.004)&(np.abs(h[...,1]-.865)<.004)&(soft>0); zf=h[...,2][k].max(); soft=-U(-soft,eg(h[...,0],h[...,1]-.866,h[...,2]-(zf-.005),.032,.050,.029),.040); soft=ni.gaussian_filter(soft,3)
    # posing trunks: cut high on the hip, a dip at the front, and folds that fan out from where the cloth is pulled
    ax_=np.abs(h[...,0]); fr_=(lambda t:t*t*(3-2*t))(np.clip((h[...,2]+.06)/.12,0,1))
    for cy,k_,fq,am in ((.822,fr_,17,.0017),(.812,1-fr_,13,.0015)):
        th=np.arctan2(h[...,1]-cy,ax_+.004); r_=np.hypot(h[...,1]-cy,ax_); soft=soft+k_*am*np.sin(th*fq+2.2*np.sin(r_*38)+1.3*np.sign(h[...,0])*np.sin(r_*21))*np.exp(-((r_-.085)/.050)**2)*np.clip((soft+.02)/.01,0,1)
    soft=soft+.0009*np.sin((h[...,1]-.012*np.cos(h[...,0]*30))*520+4*np.sin(h[...,0]*26))*np.exp(-((ax_-.135)/.030)**2)      # and gathered where it is narrow, at the hip
    low=lambda r:(lambda ax,fr:fr*(.794+.147*np.clip(ax/.150,0,1.25)**1.05)+(1-fr)*(.797+.143*np.clip(ax/.150,0,1.25)**1.35))(np.sqrt(r[...,0]**2+.012**2),(lambda t:t*t*(3-2*t))(np.clip((r[...,2]+.06)/.12,0,1)))
    top=lambda r:(lambda fr,ax:fr*(.944+.030*np.clip(ax/.15,0,1.2)**1.3)+(1-fr)*(.962+.012*np.clip(ax/.15,0,1.2)))((lambda t:t*t*(3-2*t))(np.clip((r[...,2]+.06)/.12,0,1)),np.abs(r[...,0])); cutf=lambda r,p:np.minimum(r[...,1]-low(r),top(r)-r[...,1])
else:
    top=lambda r:1.030-.012*np.clip((r[...,2]+.02)/.1,0,1); legs=[(bone('thigh.'+k),bone('shin.'+k)[0]) for k in 'lr']
    drop=np.clip((top(h)-h[...,1])/.12,0,1); soft=ni.gaussian_filter(body,5)+.005+.010*drop
    def along(p):
        T=[]
        for (a,_),b_ in legs: d_=b_-a; t=((p-a)@d_)/(d_@d_); T.append((t,np.linalg.norm(p-a-t[...,None]*d_,axis=-1),p-a-t[...,None]*d_))
        return T
    for (t,rr,v),sg in zip(along(g),(1,-1)):
        tt=np.clip(t,0,.8); a_=np.arctan2(v[...,2],v[...,0]); fold=np.clip(t/.55,0,1)**1.3*(.0055*np.sin(6*a_+2.1*sg+3*tt)+.0035*np.sin(11*a_+sg))
        soft=-U(-soft,np.maximum(rr-(.090+.040*tt+fold),np.maximum(-t-.02,t-.80)*.4),.022)
    soft=ni.gaussian_filter(soft,1.2)
    def cutf(r,p):
        T=along(p); n_=T[0][1]<T[1][1]; t=np.where(n_,T[0][0],T[1][0]); return np.minimum((.60-t)*.41,top(r)-r[...,1])
V3,F3,_,_=measure.marching_cubes(soft,0); G3=np.stack([ni.map_coordinates(a,V3.T,order=1) for a in np.gradient(soft)],1); N3=-G3/(np.linalg.norm(G3,axis=1,keepdims=True)+1e-9); P3=(V3+z0)*vx+lo
c3=cutf((P3-tp)@Rp,P3)
# slide the points just outside the line onto it, so the edge is as clean as the line
e=np.vstack([F3[:,:2],F3[:,1:],F3[:,[2,0]]]); e=np.vstack([e,e[:,::-1]]); x_=(c3[e[:,0]]<=0)&(c3[e[:,1]]>0); a,b=e[x_].T; t=(c3[a]/(c3[a]-c3[b]))[:,None]; new=P3[a]*(1-t)+P3[b]*t
acc=np.zeros_like(P3); cnt=np.zeros(len(P3)); np.add.at(acc,a,new); np.add.at(cnt,a,1); mv=cnt>0; P3[mv]=acc[mv]/cnt[mv][:,None]
okv=(c3>0)|mv; Ft=F3[okv[F3].all(1)&(c3[F3]>0).any(1)]
from scipy.sparse.csgraph import connected_components
ee=np.vstack([Ft[:,:2],Ft[:,1:]]); _,lb=connected_components(sp.coo_matrix((np.ones(len(ee)),(ee[:,0],ee[:,1])),shape=(len(P3),)*2),directed=False)
L=np.bincount(lb[Ft[:,0]]).argmax(); Ft=Ft[lb[Ft[:,0]]==L]; u,inv=np.unique(Ft,return_inverse=True); cu=np.maximum(c3[u],0)
P3=P3[u]+N3[u]*(.0011*np.exp(-((cu-.0035)/.0022)**2)-.0030*np.exp(-cu/.0009))[:,None]       # a sewn hem that tucks in at the edge
r=((P3-tp)@Rp); np.savez(pose+'.trunks.npz',V=P3,F=inv.reshape(-1,3),band=(top(r)-r[:,1])*(1 if not SH else .55),cut=cu+1e-3,rest=r); say('done',len(u))
