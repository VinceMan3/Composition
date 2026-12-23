"""The muscle over his hip joints: fill(live) adds one rounded piece inside each hip.

When he folds at the hip (the bottom of a squat, the start of a deadlift) the skin there opens
into a deep hollow, seen from the side. This piece sits just under the skin when he stands, out of
sight, turns half as far as the thigh does, and fills that hollow with a round of muscle."""
import numpy as np
from scipy.spatial import cKDTree
OUT,UP,AHEAD=.020,.028,.016      # its middle, from the hip joint (meters)
UNDER,MOST=.011,.082             # how far under the skin it stays, and the farthest it reaches
def ball(rows=26,cols=40):
    a=np.linspace(0,np.pi,rows)[1:-1]; b=np.arange(cols)/cols*2*np.pi
    D=np.array([[0,1,0]]+[[np.sin(x)*np.cos(y),np.cos(x),np.sin(x)*np.sin(y)] for x in a for y in b]+[[0,-1,0]],float); n=len(D); T=[]
    at=lambda i,j:1+i*cols+j%cols
    for j in range(cols):
        T.append([0,at(0,j+1),at(0,j)]); T.append([n-1,at(rows-3,j),at(rows-3,j+1)])
        for i in range(rows-3): T+=[[at(i,j),at(i,j+1),at(i+1,j)],[at(i,j+1),at(i+1,j+1),at(i+1,j)]]
    return D,np.array(T)
def fill(a,bones,parts):
    a={k:np.asarray(v) for k,v in a.items()}; names=[b['name'] for b in bones]; D,T=ball(); skin=np.where(a['mat']<=101)[0]; tree=cKDTree(a['P'][skin]); pel=names.index('pelvis'); new={k:[v] for k,v in a.items()}; n=len(a['P'])
    for s,m in (('l',1),('r',-1)):
        th=names.index('thigh.'+s); c=np.array(bones[th]['head'])+[OUT*m,UP,AHEAD]; rr=np.arange(.01,MOST,.0015)
        d,_=tree.query((c+rr[:,None,None]*D).reshape(-1,3),workers=-1); near=d.reshape(len(rr),-1)<UNDER; r=np.where(near.any(0),rr[near.argmax(0)],MOST)
        E=np.vstack([T[:,:2],T[:,1:],T[:,[2,0]]]); E=np.vstack([E,E[:,::-1]]); cnt=np.bincount(E[:,0],minlength=len(D))
        for _ in range(12): r=np.minimum(r,np.bincount(E[:,0],r[E[:,1]],len(D))/cnt)
        P=c+r[:,None]*D; F=T.copy(); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
        if (fn*(P[F].mean(1)-c)).sum()<0: F=F[:,::-1]; fn=-fn
        N=np.stack([np.bincount(F.ravel(),np.repeat(fn[:,k],3),len(P)) for k in range(3)],1); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
        g=parts.index('glute-max')+1; k=len(P); fib=np.tile([0,1.,0],(k,1)); fib-=(fib*N).sum(1,keepdims=True)*N; fib/=np.linalg.norm(fib,axis=1,keepdims=True)+1e-9
        jn=np.tile([pel,th,0,0],(k,1)); w=np.tile([128,127,0,0],(k,1))
        add=dict(P=P,N=N,NF=N,fib=fib,part=np.full(k,g),mat=np.full(k,102),ao=np.full(k,.62),groove=np.zeros(k),jn=jn,w=w,flex=np.zeros((k,a['flex'].shape[1])),vac=np.zeros((k,a['vac'].shape[1])),side=np.full(k,g),sure=np.ones(k),vein=np.zeros(k),veinm=np.zeros(k))
        for q,v in add.items(): new[q].append(np.asarray(v).astype(a[q].dtype))
        new['T'].append((F+n).astype(a['T'].dtype)); n+=k
    o={k:np.concatenate(v) for k,v in new.items()}; u,at=np.unique(o['T'].ravel(),return_index=True); seq=u[np.argsort(at)]; inv=np.zeros(n,int); inv[seq]=np.arange(len(seq))      # points in the order the triangles use them, as pack.py wants
    return {k:inv[v].astype(v.dtype) if k=='T' else v[seq] for k,v in o.items()}
