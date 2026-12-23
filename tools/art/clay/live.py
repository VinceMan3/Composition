"""rest sculpt -> the light model the app draws: python live.py outdir [triangles]
One skin, thinned down, borrowing the bones, the squeeze and the muscle numbers of the first model."""
import sys,json,time,numpy as np,scipy.sparse as sp,fast_simplification as fs
from scipy.spatial import cKDTree
R='C:/Users/vince/OneDrive/Documents/Code/Composition/'
out=sys.argv[1]; NT=int(sys.argv[2]) if len(sys.argv)>2 else 230000; t0=time.time(); say=lambda *a:print(*a,f'{time.time()-t0:.0f}s',flush=True)
import os; SRC=os.environ.get('SRC','C:/Users/vince/OneDrive/Documents/Code/Composition/model/')
I=json.load(open(SRC+'figure.json')); b=open(SRC+'figure.bin','rb').read(); n0,m0=np.frombuffer(b,np.uint32,2,4); off=12
def take(dt,c):
    global off; a=np.frombuffer(b,dt,c,off); off+=a.nbytes; return a
pos=take(np.float32,n0*3).reshape(-1,3).astype(float); idx0=take(np.uint32,m0).reshape(-1,3); piece0=take(np.uint16,n0)
nrm0=take(np.int8,n0*4).reshape(-1,4)/127; fib0=take(np.int8,n0*4).reshape(-1,4)/127; part0=take(np.uint8,n0); aoa=take(np.uint8,n0)/255; aob=take(np.uint8,n0)/255
jn0=take(np.uint8,n0*4).reshape(-1,4); w0=take(np.uint8,n0*4).reshape(-1,4)/255; fx0=take(np.int8,n0*4).reshape(-1,4).astype(float); take(np.int8,n0*4); va0=take(np.int8,n0*4).reshape(-1,4).astype(float)
B=I['bones']; NB=len(B); PN=I['parts']
JP=json.load(open('poses.json'))['out']['rest']; MT=np.array(JP['mats']).reshape(-1,2,4)
def carry(r,d,p):
    q=r[:,:3];W=r[:,3:]; return p+2*np.cross(q,np.cross(q,p)+W*p)+2*(W*d[:,:3]-d[:,3:]*q+np.cross(q,d[:,:3]))
def turn(r,v): q=r[:,:3]; return v+2*np.cross(q,np.cross(q,v)+r[:,3:]*v)
def blend(jn,w):
    r=0;d=0;r0=MT[jn[:,0],0]
    for k in range(4): rk=MT[jn[:,k],0]; sg=np.where((r0*rk).sum(1)<0,-1,1)[:,None]*w[:,k:k+1]; r=r+rk*sg; d=d+MT[jn[:,k],1]*sg
    L=np.linalg.norm(r,axis=1,keepdims=True); return r/L,d/L
def forward(jn,w,taut,p):
    r,d=blend(jn,w); st=sum(carry(MT[jn[:,k],0],MT[jn[:,k],1],p)*w[:,k:k+1] for k in range(4)); t=taut[:,None]; return carry(r,d,p)*(1-t)+st*t,r
def unpose(jn,w,taut,q):      # back to standing: each point's move is a plain matrix, so turn it round
    n=len(q); o,r=forward(jn,w,taut,np.zeros((n,3))); Mx=np.stack([forward(jn,w,taut,np.tile(e,(n,1)))[0]-o for e in np.eye(3)],2); return np.linalg.solve(Mx,(q-o)[...,None])[...,0],r*[-1,-1,-1,1]
rest0=pos; nrm_rest=nrm0; pos,r_=forward(jn0,w0,np.clip(fx0[:,3]/127,0,1),pos); nrm0=np.c_[turn(r_,nrm0[:,:3]),nrm0[:,3]]
f=np.load('rest.fig.npz'); V,F=f['V'].astype(np.float32),f['F'].astype(np.uint32); t=np.load('rest.trunks.npz')
def vn(V,F):
    a,b_,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; fn=np.cross(b_-a,c-a); N=np.stack([np.bincount(F.ravel(),np.repeat(fn[:,k],3),len(V)) for k in range(3)],1); return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)

def out_(V,F):      # make sure every side faces out
    a,b_,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; return F if np.einsum('ij,ij->i',a,np.cross(b_,c)).sum()>0 else F[:,::-1].copy()
F=out_(V,F); Nh=vn(V,F); say('loaded',len(V))
# ---- the cuts between muscles, drawn on a middling mesh: each one a smooth line, however ragged the border was
P,T=fs.simplify(V,F,target_count=1000000,agg=2); _,hi=cKDTree(V).query(P,workers=-1); N=Nh[hi]; n1=len(P)
def graph(T,n):
    e=np.vstack([T[:,:2],T[:,1:],T[:,[2,0]]]); A=sp.coo_matrix((np.ones(len(e),np.float32),(e[:,0],e[:,1])),shape=(n,n)).tocsr(); A=A+A.T; A.data[:]=1; return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1)).astype(np.float32)@A
A1=graph(T,n1)
def sm1(v,it,k=.6):
    v=np.asarray(v,np.float32)
    for _ in range(it): v=(1-k)*v+k*(A1@v)
    return v
JQ=json.load(open('poses.json'))['out']['rest']; hm=JQ['names'].index
def there(n,k=0): return np.array(JQ['head' if k==0 else 'tail'][hm(n)])
hc=there('head',0)+[0,.075,0]; keepit=np.clip((.150-np.linalg.norm((P-hc)/[1,1,1.05],axis=1))/.02,0,1)
for sd_ in 'lr':
    for bn,rr in (('hand.',.0),('foot.',.0)):
        c0=there(bn+sd_); c1=there(('middle3.' if bn=='hand.' else 'toes.')+sd_,1); dr=c1-c0; tt=((P-c0)@dr)/(dr@dr); keepit=np.maximum(keepit,np.clip((tt+.02)/.12,0,1)*(np.linalg.norm(P-c0-np.clip(tt,0,1)[:,None]*dr,axis=1)<.12)*(tt<1.6))
soft_=1-keepit; isab=sm1(f['part'][hi]==PN.index('abs')+1,6); V0=P.copy()
for it in range(int(os.environ.get('SOFT','16'))): P=P+(.6*soft_*np.where(it<9,1,1-.75*isab))[:,None].astype(np.float32)*((A1@P)-P)
lost=((V0-P)*N).sum(1); P=P+N*(sm1(lost,40)*soft_)[:,None].astype(np.float32); N=vn(P,T)
GN=['none','chest-upper','chest-middle','front-delts','side-delts','rear-delts','biceps-long','biceps-short','brachialis','triceps-long','triceps-lateral','triceps-medial','brachioradialis','wrist-flexors','wrist-extensors','traps-upper','lats','infraspinatus','abs','external-oblique','serratus','rectus-femoris','vastus-lateralis','vastus-medialis','sartorius','tfl','adductor-longus','gastroc-medial','gastroc-lateral','soleus','tibialis-anterior']
L1=f['lab'][hi]; from scipy.sparse.csgraph import connected_components as cc
ee=np.vstack([T[:,:2],T[:,1:],T[:,[2,0]]]); ee=ee[L1[ee[:,0]]==L1[ee[:,1]]]; _,isl=cc(sp.coo_matrix((np.ones(len(ee),np.int8),(ee[:,0],ee[:,1])),shape=(n1,n1)),directed=False); tiny=np.bincount(isl)[isl]<np.where(L1==0,900,420)   # crumbs of one muscle lying on another
FL=np.zeros((n1,len(GN)),np.float32); FL[np.arange(n1),L1]=~tiny; FL=sm1(FL,int(os.environ.get('IT','80'))); o2=np.argsort(-FL,1)[:,:2]; la,lb=o2.T; r_i=np.arange(n1); d1=FL[r_i,la]-FL[r_i,lb]
e=np.unique(np.sort(np.vstack([T[:,:2],T[:,1:],T[:,[2,0]]]).astype(np.int64),1),axis=0); ln=np.linalg.norm(P[e[:,0]]-P[e[:,1]],axis=1)+1e-6; gd=np.zeros(n1)
for i,j in ((e[:,0],e[:,1]),(e[:,1],e[:,0])): np.maximum.at(gd,i,np.abs((FL[j,la[i]]-FL[j,lb[i]])-d1[i])/ln)
gd=sm1(gd,4); dist=d1/np.maximum(gd,8.)
DP=np.ones((len(GN),)*2); DP[0]=DP[:,0]=0; leg=[GN.index(x) for x in GN[21:]]; DP[np.ix_(leg,leg)]=.62
def cut(a,b,v): i,j=GN.index(a),GN.index(b); DP[i,j]=DP[j,i]=v
cut('abs','external-oblique',.42); cut('serratus','external-oblique',.5); cut('serratus','lats',.6); cut('chest-upper','chest-middle',.30); cut('abs','chest-middle',.7); cut('side-delts','front-delts',.7); cut('biceps-long','biceps-short',.45); cut('lats','external-oblique',.5); cut('serratus','chest-middle',.6); cut('rectus-femoris','vastus-lateralis',.75); cut('gastroc-medial','gastroc-lateral',.8); cut('wrist-flexors','wrist-extensors',.6); cut('brachioradialis','wrist-extensors',.6); cut('brachioradialis','wrist-flexors',.6); cut('triceps-long','triceps-lateral',.6); cut('triceps-medial','triceps-lateral',.4); cut('triceps-medial','triceps-long',.4)
quiet=sm1((f['part'][hi]==255)|(L1==0),8); dep=DP[la,lb]*np.clip(1-1.6*quiet,0,1)
gv=sm1(np.exp(-(dist/.0034)**2)*dep,2); pil=sm1((1-np.exp(-(dist/.015)**2))*(la>0)*np.clip(1-1.6*quiet,0,1),8)
P=P+N*(.0024*pil-.0031*gv)[:,None].astype(np.float32)
V1,F1,g1_=P.astype(np.float32),T.astype(np.uint32),gv; N1=vn(V1,F1); hi1=hi; say('cuts')
P,T=fs.simplify(V1,F1,target_count=NT,agg=3); say('thinned',len(P),len(T))
# ---- the trunks (trunks.py): which skin they cover. It all stays until the bones are settled, then goes
import trunks as tk; tcut=t['cut']
tp,tt=t['V'].astype(np.float32),t['F'].astype(np.uint32); at_hips=lambda p:(p-t['tp'])@t['Rp']; Nt=vn(tp,tt);
from scipy.ndimage import map_coordinates
deep=map_coordinates(t['fill'],((P-t['org'])/t['vx']).T,order=1,mode='constant',cval=-1.)      # how far inside the filled pelvis: the hollow in the first model
cov=tk.inside(at_hips(P))
_,h1=cKDTree(V1).query(P,workers=-1); N=N1[h1]; groove=gv[h1]; hi=hi1[h1]; hair=f['hair'][hi]; cav=f['cav'][hi]; ao=f['ao'][hi]; lab=f['lab'][hi]; fib=f['fib'][hi]; fpart=f['part'][hi]
onhead=fpart==255; ns=len(P)
JQ=json.load(open('poses.json'))['out']['rest']; qh,dh=np.array(JQ['mats']).reshape(-1,2,4)[JQ['names'].index('head')]; Rh=lambda v:v+2*np.cross(qh[:3],np.cross(qh[:3],v)+qh[3]*v); trh=2*(qh[3]*dh[:3]-dh[3]*qh[:3]+np.cross(qh[:3],dh[:3])); Rm=np.stack([Rh(e_) for e_ in np.eye(3)],1)
h_=((P-trh)@Rm-[0,1.53,-.01])/1.07+[0,1.53,-.01]; x_=np.abs(h_[:,0]); y_=h_[:,1]-1.606; z_=h_[:,2]+.01; fr=onhead&(z_>.045)
browy=np.interp(x_,[.010,.030,.050],[.0200,.0248,.0172]); brow=np.exp(-((y_-browy)/.0036)**4)*np.clip((x_-.010)/.004,0,1)*np.clip((.049-x_)/.010,0,1)
xe_=x_-.0305; ye_=y_-.0050-.08*xe_; w_=np.clip(1-(xe_/.0150)**2,0,1); ball_=np.sqrt(xe_**2+(y_-.0055)**2+(z_-.0625)**2)
eye_=np.exp(-((ye_-.0042*w_)/.0011)**2)*(w_>0); iris=np.clip(1.5-np.hypot(xe_+.0005,y_-.0060)/.0036,0,1)*(ball_<.0138)
lip=np.exp(-((y_+.0597+.0010*(x_/.0275))/.0011)**2)*np.clip((.026-x_)/.004,0,1); inkf=np.where(fr,np.maximum.reduce([brow*.42,eye_*.85,iris*.80,lip*.45]),0)
A=graph(T,ns)
def smooth(v,it,k=.6,A=A):
    v=np.asarray(v,np.float32)
    for _ in range(it): v=(1-k)*v+k*(A@v)
    return v
# ---- bones' hold: from the nearest points of the first model that face the same way, then evened out over the skin
used=np.unique(idx0); o=pos[used]; on=nrm0[used][:,:3]
def near(P,N,K=10):
    D,q=cKDTree(o).query(P,k=K,workers=-1); W=np.exp(-(D/.006)**2)+1e-4/(D+1e-3); W*=np.clip((on[q]*N[:,None]).sum(2)+.35,.02,1)
    return used[q],W/W.sum(1,keepdims=True)
q,W=near(P,N); Wb=np.zeros((ns,NB),np.float32); j=jn0[q]; ww=(w0[q]*W[...,None]).reshape(ns,-1); np.add.at(Wb,(np.repeat(np.arange(ns),ww.shape[1]),j.reshape(ns,-1).ravel()),ww.ravel())
names=[b_['name'] for b_ in B]; hb=names.index('head')
Hd=np.array(B[hb]['head']);
hk=onhead&(P[:,1]>B[hb]['head'][1]+.02); Wb[hk]=0; Wb[hk,hb]=1
fing=np.array([any(s in n_ for s in('index','middle','ring','pinky','thumb','hand','toes')) for n_ in names]); fw=Wb[:,fing].sum(1)
S1=smooth(Wb,6); S2=smooth(S1,34)
mix=np.clip(fw*1.6,0,1)[:,None]; Wb=S2*(1-mix)+smooth(Wb,2)*mix
# the jaw is bone, part of the skull: down to its flat underside it goes with the head and never with the neck
_e=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1)); jaw=_e((h_[:,1]-1.606+.0760+.46*(z_+.005)+.013)/.011)*_e((z_+.030)/.018)*_e((.10-np.abs(h_[:,0]))/.01)*(np.linalg.norm((h_-[0,1.60,.01])/[.10,.16,.13],axis=1)<1)
jaw=smooth(jaw,5)[:,None]; Wb=Wb*(1-jaw); Wb[:,hb]+=jaw[:,0]
taut=smooth((fx0[q][...,3]*W).sum(1),10); taut=np.where(onhead,0,taut)
flex=smooth(np.stack([(fx0[q][...,c]*W).sum(1) for c in range(3)],1),14); vac=smooth(np.stack([(va0[q][...,c]*W).sum(1) for c in range(3)],1),6)
flex[onhead]=0
say('bones')
# ---- which muscle: what was laid on wins, ragged borders ironed out
part=part0[q[:,0]].astype(int); part[onhead]=0
one=np.zeros((ns,47),np.float32); one[np.arange(ns),part]=1
GR=[('chest-upper',),('chest-middle','chest-lower'),('front-delts',),('side-delts',),('rear-delts',),('biceps-long',),('biceps-short',),('brachialis',),('triceps-long',),('triceps-lateral',),('triceps-medial',),('brachioradialis',),('wrist-flexors',),('wrist-extensors',)]
for i,g in enumerate(GR):
    if i in(0,1,2): continue
    k=(lab==i+1)&~np.isin(part,[PN.index(a)+1 for a in g]); one[k]=0; one[k,PN.index(g[0])+1]=1
# the chest is one fan: its upper, middle and lower thirds are told apart by height, a little higher toward the shoulder
CH=[PN.index('chest-'+n)+1 for n in ('upper','middle','lower')]; k=np.isin(part,CH); rise=np.clip(np.abs(P[:,0])-.05,0,.12)*.22; h_=P[:,1]-rise
one[k]=0; one[k,np.where(h_[k]>1.338,CH[0],np.where(h_[k]>1.281,CH[1],CH[2]))]=1
one=smooth(one,7); part=one.argmax(1); calm=smooth(np.clip((one.max(1)-.5)*2.3,0,1),2); part[onhead]=0; calm0=calm; had=np.bincount(part,minlength=47).astype(float); on1=np.zeros_like(one); on1[np.arange(ns),part]=1; on1=smooth(on1,26); bias=np.ones(47)      # iron the borders, each muscle keeping its size
for _ in range(60): now=np.bincount((on1*bias).argmax(1),minlength=47); bias*=np.clip(np.where(had>0,(had+1)/(now+1),1),.5,2)**.35
one=(on1*bias).astype(np.float32); part=one.argmax(1)
from scipy.sparse.csgraph import connected_components as cc
import scipy.sparse as sp
ed=np.vstack([T[:,[0,1]],T[:,[1,2]]]); RF=PN.index('rectus-femoris')+1
for rnd in range(2):                                        # no stray patches: the kneecap is bone, the rest joins what is round it
    e=ed[part[ed[:,0]]==part[ed[:,1]]]; _,lb=cc(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(ns,ns)),False); sz=np.bincount(lb)
    for p in range(1,47):
        k=part==p; big=sz[lb[k]].max(); bad=k&(sz[lb]<(.6 if p==RF else .3)*big)
        if bad.any(): one[bad,p]=0; one[bad,0]=1 if p==RF else one[bad,0]
    part=one.argmax(1)
part[onhead]=0; o2=np.sort(one,1); side=np.argsort(one,1)[:,-2]; sure=(o2[:,-1]-o2[:,-2])/(o2[:,-1]+o2[:,-2]+1e-9); side[onhead]=0; sure[onhead]=1;
flex=flex*calm0[:,None]
keep={p:0 for p in range(1,47)}
for p in keep: keep[p]=int((part==p).sum())
print('fewest points',sorted((v,PN[k-1]) for k,v in keep.items())[:6])
fib-=(fib*N).sum(1,keepdims=True)*N; fib/=np.linalg.norm(fib,axis=1,keepdims=True)+1e-9
# ---- open sky: how shut in each spot is, worked out fresh on the new skin
def sky(P,N,occP,occN,seed=1):
    import numba as nb
    vx=.005; lo=occP.min(0)-.1; dm=np.ceil((occP.max(0)+.1-lo)/vx).astype(int); g=np.zeros(dm,np.bool_); c=((occP-occN*.0065-lo)/vx).astype(int); g[c[:,0],c[:,1],c[:,2]]=True
    rng=np.random.default_rng(seed); d=rng.normal(size=(96,3)); d/=np.linalg.norm(d,axis=1,keepdims=True)
    @nb.njit(parallel=True)
    def go(P,N,g,lo,d):
        o=np.zeros(len(P),np.float32)
        for i in nb.prange(len(P)):
            s=0.;h=0.
            for k in range(len(d)):
                c=N[i,0]*d[k,0]+N[i,1]*d[k,1]+N[i,2]*d[k,2]
                if c<=.08: continue
                s+=c; r=.010; hit=0.
                while r<.22:
                    x=int((P[i,0]+N[i,0]*.005+d[k,0]*r-lo[0])/vx);y=int((P[i,1]+N[i,1]*.005+d[k,1]*r-lo[1])/vx);z=int((P[i,2]+N[i,2]*.005+d[k,2]*r-lo[2])/vx)
                    if x<0 or y<0 or z<0 or x>=g.shape[0] or y>=g.shape[1] or z>=g.shape[2]: break
                    if g[x,y,z]: hit=1.-r/.22; break
                    r+=.005
                h+=c*hit
            o[i]=1.-h/max(s,1e-6)
        return o
    return go(P.astype(np.float64),N.astype(np.float64),g,lo,d)
allP=np.vstack([P,tp]); allN=np.vstack([N,Nt]); al=sky(allP,allN,V1,N1); ao=smooth(al[:ns],2); aot=al[ns:]
say('sky',ao.min(),np.percentile(ao,[5,50,95]))
groove=np.maximum(groove*.85,np.clip(-cav*0,0,1))
# ---- the trunks move with the skin beneath them: its bones, its squeeze, its muscle. Well inside the
# edge they are evened out a little; at the edge they are the skin's own, so the two can never part
# First, the waist: it holds on to his hips, whatever his thighs do (they pulled the skin at the back down with them in a deep squat)
names_=[b_['name'] for b_ in B]; rs=at_hips(P); grip=np.clip(1-(tk.waist(rs)-rs[:,1])/.075,0,1); grip=.92*grip*grip*(3-2*grip)
for s_ in 'lr': b_=names_.index('thigh.'+s_); Wb[:,names_.index('pelvis')]+=Wb[:,b_]*grip; Wb[:,b_]*=1-grip
okp=np.where(deep<.004)[0]; Dk,k3=cKDTree(P[okp]).query(tp-Nt*.0025,k=4,workers=-1); k3=okp[k3]; wk=1/(Dk+.0008); wk/=wk.sum(1,keepdims=True); of=lambda a:(a[k3]*(wk[...,None] if a.ndim>1 else wk)).sum(1); k1=k3[:,0]
qt,Wt=near(tp,Nt)
# these hip muscles show through the cloth when they are picked, or nobody could see them
UNDER=('glute-max','glute-med','tfl','hip-flexors'); a_,b_=np.array([.108,.945]),np.array([.052,.862]); xy=np.c_[np.abs(tp[:,0]),tp[:,1]]; t_=np.clip(((xy-a_)@(b_-a_))/((b_-a_)@(b_-a_)),0,1); psoas=(np.linalg.norm(xy-a_-t_[:,None]*(b_-a_),axis=1)<.023)&(tp[:,2]>.02)
At=graph(tt,len(tp)); pt_=part0[qt[:,0]].astype(int); pt_[psoas]=PN.index('hip-flexors')+1; o_=np.zeros((len(tp),47),np.float32); o_[np.arange(len(tp)),pt_]=1; o_=smooth(o_,14,A=At); pt_=o_.argmax(1); pt_[~np.isin(pt_,[PN.index(x)+1 for x in UNDER])]=0; o_=smooth(o_,16,A=At); pt_=o_.argmax(1); pt_[~np.isin(pt_,[PN.index(x)+1 for x in UNDER])]=0; os_=np.sort(o_,1); tside=np.argsort(o_,1)[:,-2]; tside[~np.isin(tside,[PN.index(x)+1 for x in UNDER])]=0; tsure=(os_[:,-1]-os_[:,-2])/(os_[:,-1]+os_[:,-2]+1e-9); calt=smooth(np.clip((o_.max(1)-.5)*2.3,0,1),4,A=At); inner=np.clip((t['cut']-.004)/.02,0,1)[:,None]; mixin=lambda a,it:(lambda b:b*(1-inner)+smooth(b,it,A=At)*inner)(smooth(a,20,A=At))
top_=np.arange(len(tp))
Wbt=mixin(of(Wb),14); fxt=mixin(of(flex),8); vat=mixin(of(vac),8); tat=mixin(of(taut)[:,None],8)[:,0]
# the skin beside the edge goes exactly as the cloth does, less and less so over the next two centimeters
Ds,ks=cKDTree(tp[top_]).query(P,k=3,distance_upper_bound=.05,workers=-1); hit=np.isfinite(Ds).all(1)&(deep<.004); ks=top_[ks[hit]]; ws=1/(Ds[hit]+.0008); ws/=ws.sum(1,keepdims=True); nearby=np.clip((cov[hit]+.022)/.018,0,1); nearby=nearby*nearby*(3-2*nearby)
def follow(a,b): a=a.astype(np.float32).copy(); f=nearby if a.ndim==1 else nearby[:,None]; a[hit]=a[hit]*(1-f)+(b[ks]*(ws if a.ndim==1 else ws[...,None])).sum(1)*f; return a
Wb,flex,vac,taut=follow(Wb,Wbt),follow(flex,fxt),follow(vac,vat),follow(taut,tat)
cov=np.where(Wb[:,[i for i,x in enumerate(names_) if x.startswith(('hand','forearm','upperarm'))]].sum(1)>.05,-1,cov)      # (a hand hanging at his hip is no part of this)
own=part[k1]; tmat=np.where(pt_>0,200,201); tside=np.where(pt_>0,tside,0); tsure=np.where(pt_>0,tsure,1); pt_=np.where(pt_>0,pt_,own)     # 201: moves with its muscle, but keeps the cloth's color
# ---- veins: drawn as lines round each bone (how far along, and degrees round it: 0 front, 90 outside, -90 inside)
from scipy.interpolate import PchipInterpolator as Pc
tree=cKDTree(P); vd=np.full(ns,1.); vm=np.zeros(ns)
def vein(Q,big,run=(.25,.25)):
    global vd,vm
    ok=np.isfinite(Q).all(1); Q=Q[ok]; Q=np.stack([np.convolve(np.pad(Q[:,i],4,mode='edge'),np.ones(9)/9,'valid') for i in range(3)],1); t=np.linspace(0,1,len(Q)); tg=np.gradient(Q,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-9
    D,j=cKDTree(Q).query(P,distance_upper_bound=.009,workers=-1); k=np.where(np.isfinite(D))[0]; j=j[k]; r=P[k]-Q[j]; r=r-(r*N[k]).sum(1,keepdims=True)*N[k]; d=(np.cross(N[k],tg[j])*r).sum(1)
    amp=big*np.minimum(1,np.minimum(t[j]/run[0]+.15,(1-t[j])/run[1]+.05))*np.clip((.0088-D[k])/.003,0,1); w=np.abs(d)-.004*amp<np.abs(vd[k])-.004*vm[k]; k=k[w]; vd[k]=d[w]; vm[k]=amp[w]
def round_(sd_,bn,to,rows,n=150):      # points on the skin round a bone
    A,B_=there(bn+sd_),there(to+sd_); u=B_-A; u/=np.linalg.norm(u); f_=np.array([0,0,1.])-u[2]*u; f_/=np.linalg.norm(f_); o=np.cross(f_,u); o*=np.sign(o[0])*(1 if sd_=='l' else -1) or 1
    R_=np.array(rows,float); q=np.linspace(0,1,len(R_)); t=np.linspace(0,1,n); a=Pc(q,R_[:,0])(t); th=np.radians(Pc(q,R_[:,1])(t)+3.5*np.sin(t*23+len(rows))+2*np.sin(t*41)); dr=np.cos(th)[:,None]*f_+np.sin(th)[:,None]*o
    rr=np.arange(.012,.10,.0012); X=(A+a[:,None]*u)[:,None]+rr[None,:,None]*dr[:,None]; D,_=tree.query(X.reshape(-1,3),workers=-1); D=D.reshape(n,-1); hit=D<.0042; i=len(rr)-1-np.argmax(hit[:,::-1],1); Q=X[np.arange(n),i]; Q[~hit.any(1)]=np.nan; return Q
for s_ in 'lr':
    g=lambda rows,big,run=(.25,.25),b_=('upperarm.','forearm.'):vein(round_(s_,*b_,rows),big,run); FA=('forearm.','hand.'); TH=('thigh.','shin.'); SH_=('shin.','foot.')
    g(((.285,40),(.235,46),(.180,38),(.125,52),(.070,42),(.015,32)),1.,(.1,.5)); g(((.250,12),(.205,2),(.160,14),(.120,4),(.085,12)),.8); g(((.200,3),(.175,-20),(.130,-14),(.100,-26)),.6); g(((.262,-62),(.215,-80),(.160,-92),(.110,-84)),.6)
    g(((.228,55),(.180,42),(.130,48),(.080,32),(.035,44),(-.008,40)),1.,(.3,.05),FA); g(((.050,40),(.028,14),(.008,-16),(-.012,-40)),.9,(.1,.2),FA); g(((.205,-52),(.150,-62),(.100,-46),(.050,-54),(.005,-46)),.85,(.3,.1),FA)
    g(((.205,-8),(.160,6),(.120,-10),(.075,4),(.035,-6),(.015,8)),.85,(.3,.1),FA); g(((.210,125),(.165,108),(.120,120),(.075,98),(.045,60)),.8,(.3,.2),FA); g(((.150,48),(.125,75),(.095,88),(.065,80)),.6,(.1,.3),FA)
    g(((.385,-48),(.340,-36),(.295,-46),(.250,-26),(.200,-34),(.140,-22),(.080,-30)),.9,(.2,.5),TH); g(((.300,-44),(.270,-14),(.235,-4),(.190,14),(.140,10)),.75,(.1,.4),TH); g(((.370,38),(.325,52),(.280,38),(.230,54),(.170,46)),.75,(.3,.4),TH); g(((.280,38),(.255,16),(.225,20)),.5,(.1,.4),TH)
    g(((.050,-85),(.110,-68),(.170,-84),(.235,-66),(.300,-50),(.340,-40)),.85,(.2,.3),SH_); g(((.080,95),(.130,118),(.185,104),(.235,120)),.6,(.3,.3),SH_)
    m_=1 if s_=='l' else -1; fz=P[:,2]>.02
    for rows,big in ((((.040,.945),(.056,.968),(.048,.992),(.062,1.018)),.6),(((.098,.955),(.104,.982),(.092,1.008)),.5)):
        q=np.linspace(0,1,len(rows)); t=np.linspace(0,1,70); X=np.c_[Pc(q,[r[0]*m_ for r in rows])(t),Pc(q,[r[1] for r in rows])(t)]; k_=np.where(fz)[0]; D,j=cKDTree(P[k_][:,:2]).query(X); Q=P[k_][j].copy(); Q[:,:2]=X; vein(Q,big)
say('veins',int((vm>.1).sum())); VD=np.r_[np.clip(vd/.008,-1,1),np.zeros(len(tp))]; VM=np.r_[vm,np.zeros(len(tp))]
# ---- put it together
P=P-N*(.0026*np.clip((cov-.004)/.010,0,1))[:,None]      # and a hair lower under the cloth, so it never comes through
gone=(deep>.007)&(cov>.028)      # the hollow inside him; the skin itself stays, as it slides out from under the cloth when he bends
T=T[~gone[T].any(1)]; T2=np.vstack([T,tt+ns]).astype(np.uint32); n=ns+len(tp)
Wa=np.vstack([Wb,Wbt]); top=np.argsort(-Wa,1)[:,:4]; tw=np.take_along_axis(Wa,top,1); tw/=tw.sum(1,keepdims=True); wq=np.round(tw*255).astype(int); wq[:,0]+=255-wq.sum(1)
mat=np.r_[np.where(cov>-.0118,101,np.round(100*smooth(hair,3))),tmat]      # 0 skin, 100 hair, 101 skin by the trunks' edge or under them, 200 trunks (201: no muscle shows through)
P2=np.vstack([P,tp]); TA=np.r_[taut,tat]; P2,ri=unpose(top,wq/255,np.clip(np.round(TA),0,127)/127,P2); P2=P2.astype(np.float32); PNN=np.vstack([N,Nt])
FX=np.vstack([np.c_[flex,taut],np.c_[fxt,tat]]); VA=np.vstack([vac,vat]); PT=np.r_[part,pt_]
fl=P2+FX[:,:3]*I['flexScale']; Nf=vn(fl,T2); Nr=vn(P2,T2); NN=turn(ri,PNN); NF=NN+(Nf-Nr); NF/=np.linalg.norm(NF,axis=1,keepdims=True)+1e-9; NF=np.where(np.isfinite(NF),NF,NN)
NN=np.nan_to_num(NN); 
byhem=cov>-.0118; GV=np.r_[np.where(byhem,(cov+.012)/.063,np.maximum(np.where(onhead,0,groove),inkf)*np.clip((-.012-cov)/.02,0,1)),(tcut+.012)/.063]; GV=np.round(np.clip(GV,0,1)*np.where(np.r_[byhem,np.ones(len(tp),bool)],252,63))*np.where(np.r_[byhem,np.ones(len(tp),bool)],1,4)      # by the trunks and on them: how far inside the edge, a quarter of a millimeter a step
AO=np.r_[ao,aot]; FB=turn(ri,np.vstack([fib,np.zeros((len(tp),3))]))
# order the points the way the triangles use them, which packs far smaller
order=np.unique(T2.ravel(),return_index=True); seq=order[0][np.argsort(order[1])]; inv=np.empty(n,int); inv[seq]=np.arange(len(seq))
import hips; done=hips.fill(dict(P=P2[seq],T=inv[T2],N=NN[seq],NF=NF[seq],fib=FB[seq],part=PT[seq],mat=mat[seq],ao=AO[seq],groove=GV[seq],jn=top[seq],w=wq[seq],flex=FX[seq],vac=VA[seq],side=np.r_[side,tside][seq],sure=np.r_[sure,tsure][seq],vein=VD[seq],veinm=VM[seq]),B,PN)      # and the muscle over his hip joints, for when he bends
np.savez(out+'/live.npz',**done); say('saved',len(done['P']),len(done['T']))
