"""A quick look at face.py on its own, front, three quarters and side: python facelook.py out.png"""
import sys,numpy as np
from scipy import ndimage as ni
from PIL import Image
def U(a,b,k): hh=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-hh)+a*hh-k*hh*(1-hh)
def C(a,b,k): return -U(-a,b,k)
def eg(X,Y,Z,a,b,c):
    k=np.sqrt((X/a)**2+(Y/b)**2+(Z/c)**2); k2=np.sqrt((X/a**2)**2+(Y/b**2)**2+(Z/c**2)**2)+1e-9; return k*(k-1)/k2
src=open('face.py').read()
def at(P):
    L=dict(np=np,U=U,C=C,eg=eg,x=np.abs(P[...,0]),sx=P[...,0],y=P[...,1],z=P[...,2])
    def ell(cx,cy,cz,a,b,c_,tilt=0):
        X=L['x']-cx;Y=L['y']-cy;Z=L['z']-cz; ct,s=np.cos(tilt),np.sin(tilt); return eg(X,Y*ct-Z*s,Y*s+Z*ct,a,b,c_)
    L['ell']=ell; exec(src,L); f=L['f']; t=np.clip((P[...,1]+.17)/.12,0,1); neck=np.sqrt((P[...,0]/.056)**2+((P[...,2]+.012+.02*(1-t))/.058)**2)-1; return U(f,np.maximum(neck*.05,P[...,1]+.075+.035*np.clip(P[...,2]/.05,0,1)),.016)
out=[]; VIEWS=[int(v) for v in sys.argv[2:]] or (0,35,90)
for yaw in VIEWS:
    a=np.radians(yaw); n=240; u=np.linspace(-.115,.115,n); v=np.linspace(.125,-.135,int(n*.26/.23)); X,Y=np.meshgrid(u,v); D=np.array([-np.sin(a),0,-np.cos(a)]); Rt=np.array([np.cos(a),0,-np.sin(a)])
    P=X[...,None]*Rt+Y[...,None]*[0,1,0]-D*.17; t=np.zeros(X.shape); d=at(P)
    for _ in range(22): t+=np.clip(d*.8,-.01,.02); d=at(P+t[...,None]*D)
    ok=(d<.0012)&(t<.33); Q=P+t[...,None]*D; e=6e-4; G=np.stack([at(Q+e*k)-at(Q-e*k) for k in np.eye(3)],-1); G/=np.linalg.norm(G,axis=-1,keepdims=True)+1e-9
    B=np.stack([G@Rt,G[...,1],-(G@D)],-1); K=np.array([-.55,.62,.56])/1.0; K/=np.linalg.norm(K); dd=np.where(ok,-t,np.nan); w=ok*1.; dn=np.nan_to_num(dd); cav=np.clip((dn-ni.gaussian_filter(dn*w,8)/np.maximum(ni.gaussian_filter(w,8),1e-3))*60,-.45,.2)
    s=(.10+.80*np.clip(B@K,0,1)+.20*np.clip(B@np.array([.8,.1,.59]),0,1))*(1+cav); out.append(np.where(ok,np.clip(s,0,1),.3))
Image.fromarray((np.hstack(out)*255).astype('uint8')).save(sys.argv[1])
