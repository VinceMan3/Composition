"""where do his feet touch? lowest point of the heel, ball and toes of each foot, in mm above the lowest point of him"""
import json,numpy as np,sys
R=r'C:\Users\vince\OneDrive\Documents\Code\Composition\model\figure.bin'
J=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'poses.json')); b=open(R,'rb').read(); n,m=np.frombuffer(b,np.uint32,2,4); off=12
def take(dt,c):
    global off; a=np.frombuffer(b,dt,c,off); off+=a.nbytes; return a
pos=take(np.float32,n*3).reshape(-1,3).astype(float); take(np.uint32,m); piece=take(np.uint16,n); take(np.int8,n*8); part=take(np.uint8,n); take(np.uint8,n*2); jn=take(np.uint8,n*4).reshape(-1,4); w=take(np.uint8,n*4).reshape(-1,4)/255
def car(r,d,p):
    q=r[:,:3];W=r[:,3:]; return p+2*np.cross(q,np.cross(q,p)+W*p)+2*(W*d[:,:3]-d[:,3:]*q+np.cross(q,d[:,:3]))
k=pos[:,1]<.11; p0=pos[k];jk=jn[k];wk=w[k]
for name,P in J['out'].items():
    M=np.array(P['mats']).reshape(-1,2,4); q=sum(car(M[jk[:,i],0],M[jk[:,i],1],p0)*wk[:,i:i+1] for i in range(4))
    o=[]
    for s in (1,-1):
        f=np.sign(p0[:,0])==s; z=p0[:,2]; 
        o.append([q[f&(z<-.06),1].min(),q[f&(z>.02)&(z<.09),1].min(),q[f&(z>.09),1].min()])
    print(f'{name:28s} L heel/ball/toe',*[f'{1000*v:5.0f}' for v in o[0]],'  R',*[f'{1000*v:5.0f}' for v in o[1]])
print('rest z range',p0[:,2].min(),p0[:,2].max())
print('lowest point of the whole figure')
for name,P in J['out'].items():
    M=np.array(P['mats']).reshape(-1,2,4); q=sum(car(M[jn[:,i],0],M[jn[:,i],1],pos)*w[:,i:i+1] for i in range(4)); N=P['names']; i=q[:,1].argmin(); kn=[N.index('shin.'+s) for s in 'lr']+[N.index('thigh.'+s) for s in 'lr']; kk=np.isin(jn[np.arange(n),w.argmax(1)],kn); print(name,'min %.0f mm on'%(1000*q[i,1]),N[jn[i,w[i].argmax()]],' lowest of knees %.0f'%(1000*q[kk,1].min()))
