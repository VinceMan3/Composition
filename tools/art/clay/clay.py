"""posed figure -> one clay skin. python clay.py pose out.npz [voxel]"""
import sys,json,numpy as np,time
from scipy import ndimage as ni
from scipy.spatial import cKDTree
from skimage import measure
t0=time.time()
import os
R=os.environ.get('SRC','C:/Users/vince/OneDrive/Documents/Code/Composition/model/')+'figure.bin'      # the first model of him, see README
pose,out=sys.argv[1:3]; vx=float(sys.argv[3]) if len(sys.argv)>3 else .003
J=json.load(open('poses.json')); P=J['out'][pose]
b=open(R,'rb').read(); n,m=np.frombuffer(b,np.uint32,2,4); off=12
def take(dt,c):
    global off; a=np.frombuffer(b,dt,c,off); off+=a.nbytes; return a
pos=take(np.float32,n*3).reshape(-1,3).astype(float); idx=take(np.uint32,m).reshape(-1,3); piece=take(np.uint16,n)
nrm=take(np.int8,n*4).reshape(-1,4)/127; fib=take(np.int8,n*4).reshape(-1,4)/127; part=take(np.uint8,n); aoa=take(np.uint8,n)/255; aob=take(np.uint8,n)/255
jn=take(np.uint8,n*4).reshape(-1,4); w=take(np.uint8,n*4).reshape(-1,4)/255; fx=take(np.int8,n*4).reshape(-1,4).astype(float); fxn=take(np.int8,n*4).reshape(-1,4)/127; va=take(np.int8,n*4).reshape(-1,4).astype(float)
M=np.array(P['mats']).reshape(-1,2,4); fl=np.array(P['flex'])[part]
p=pos+fx[:,:3]*(J['fs']*fl)[:,None]+va[:,:3]*J['vs']*P['vac']
def carry(r,d,p):
    q=r[:,:3];W=r[:,3:]; return p+2*np.cross(q,np.cross(q,p)+W*p)+2*(W*d[:,:3]-d[:,3:]*q+np.cross(q,d[:,:3]))
r=0;d=0;st=0;r0=M[jn[:,0],0]
for k in range(4):
    rk=M[jn[:,k],0];dk=M[jn[:,k],1]; s=np.where((r0*rk).sum(1)<0,-1,1)[:,None]*w[:,k:k+1]
    r=r+rk*s; d=d+dk*s; st=st+carry(rk,dk,p)*w[:,k:k+1]
L=np.linalg.norm(r,axis=1,keepdims=True); r=r/L; d=d/L
taut=(fx[:,3]/127)[:,None].clip(0,1); p2=carry(r,d,p)*(1-taut)+st*taut
def turn(v): q=r[:,:3]; return v+2*np.cross(q,np.cross(q,v)+r[:,3:]*v)
F=turn(fib[:,:3]); N=turn(nrm[:,:3])
headp=J['headinfo']['piece']
print(n,m//3,pose,'bounds',p2.min(0),p2.max(0),f'{time.time()-t0:.0f}s')
# sample the surface densely into voxels
lo=p2.min(0)-.04; hi=p2.max(0)+.04; dims=np.ceil((hi-lo)/vx).astype(int)
occ=np.zeros(dims,bool)
T=p2[idx]; e=np.maximum.reduce([np.linalg.norm(T[:,a]-T[:,b_],axis=1) for a,b_ in((0,1),(1,2),(2,0))]); k=np.ceil(e/(vx*.8)).astype(int).clip(1,40)
for kk in np.unique(k):
    tt=T[k==kk]
    for i in range(kk+1):
        for j in range(kk+1-i):
            u=i/kk;v=j/kk; q=((tt[:,0]*(1-u-v)+tt[:,1]*u+tt[:,2]*v-lo)/vx).astype(int); occ[q[:,0],q[:,1],q[:,2]]=True
# close the gaps between strands, fill, and come back in
hy=[P['names'].index(k) for k in ('hand.l','hand.r')]; G=np.full(dims,.0075,np.float32)
for k in hy:      # hands keep their fingers: close them far less
    c=np.array(P['tail'][k])*.6+np.array(P['head'][k])*.4
    d=np.sqrt(sum((np.arange(dims[a]).reshape([-1 if b==a else 1 for b in range(3)])*vx+lo[a]-c[a])**2 for a in range(3)))
    G=np.minimum(G,.0030+.0045*np.clip((d-.065)/.03,0,1)).astype(np.float32)
g=G; big=ni.distance_transform_edt(~occ,sampling=vx).astype(np.float32)<g
for ax in range(3):
    big=np.stack([ni.binary_fill_holes(s) for s in np.moveaxis(big,ax,0)]) if ax==0 else big
big=ni.binary_fill_holes(big)
ins=ni.distance_transform_edt(big,sampling=vx).astype(np.float32); ins-=ni.distance_transform_edt(~big,sampling=vx).astype(np.float32)
sd=ins-g     # >0 inside the clay
# real surface stays where it bulges out: near open skin, trust the original a bit
sd=ni.gaussian_filter(sd,.9)
np.savez(out+'.vol.npz',sd=sd.astype(np.float16),lo=lo,vx=vx)
V,Fc,_,_=measure.marching_cubes(sd,0); V=V*vx+lo
lab,_=ni.label(sd>0); 
tr=cKDTree(p2); D,I=tr.query(V,k=4,workers=-1)
W=1/(D+1e-4); W/=W.sum(1,keepdims=True)
fsm=(F[I]*W[...,None]*np.sign((F[I]*F[I[:,:1]]).sum(2))[...,None]).sum(1)
np.savez(out,V=V,F=Fc,part=part[I[:,0]],piece=piece[I[:,0]],ao=(aoa[I]*W).sum(1),aob=(aob[I]*W).sum(1),rest=(pos[I]*W[...,None]).sum(1),fib=fsm,flex=(fl[I]*W).sum(1),ishead=(piece[I[:,0]]==headp),headpts=p2[piece==headp],head=P['head'],tail=P['tail'],names=P['names'],face=P['face'])
print('skin',len(V),len(Fc),f'{time.time()-t0:.0f}s')
