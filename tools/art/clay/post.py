import sys,numpy as np
from PIL import Image
from scipy import ndimage as ni
import bpy
def rd(p):
    i=bpy.data.images.load(p); i.colorspace_settings.name='Non-Color'; w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); return a.reshape(h,w,4)[::-1,:,:3]
import os
style,n,out=sys.argv[1:4]; C=rd(os.path.abspath(n+'-c.png')); A=rd(os.path.abspath(n+'-a.png')); N=rd(os.path.abspath(n+'-n.png')); H,W,_=A.shape; k=W/2160
down=lambda a:a.reshape(H//2,2,W//2,2,*a.shape[2:]).mean((1,3))
def jump(a,t):
    e=np.zeros(a.shape,bool)
    for ax in (0,1): d=np.abs(np.diff(a,axis=ax))>t; s=[slice(None)]*2; s[ax]=slice(0,-1); e[tuple(s)]|=d; s[ax]=slice(1,None); e[tuple(s)]|=d
    return e
fig=N[...,2]>.5; cloth=0
depth=A[...,2]*12; obj=jump(A[...,0],.002); dep=jump(depth,.05);
def keep(m,n):      # drop stray dashes: an edge has to run a while to be drawn
    l,_=ni.label(m,np.ones((3,3))); c=np.bincount(l.ravel()); c[0]=0; return c[l]>n
inner=keep(dep&fig,int(260*k)); nor=(jump(N[...,0],.16)|jump(N[...,1],.16))&~ni.binary_dilation(fig,iterations=2)
figd=ni.binary_dilation(fig,iterations=3)&~ni.binary_erosion(fig,iterations=3)
thick=lambda m,r:ni.gaussian_filter((ni.distance_transform_edt(~m)<=max(r*k,.5)).astype(np.float32),.6)
jig=ni.gaussian_filter(np.random.default_rng(1).normal(size=(H,W)),14*k); jig/=np.abs(jig).max()      # a hand's uneven pressure
def lines(prop,outl,inn,cr0,cr1):
    far=np.clip(1.25-(depth-4)/5.5,.25,1); L=thick((obj|dep|nor)&~figd,prop)*far
    o=thick(figd&(obj|dep),outl); i=thick(inner,inn); c=ni.gaussian_filter(A[...,1],1.2*k)*fig; c=np.clip((c+jig*.12-cr0)/(cr1-cr0),0,1)
    return L,np.maximum(o,np.maximum(i,c))
lum=lambda c:(c*[.3,.59,.11]).sum(-1)
def ink(c,m,col,a=1): m=np.clip(m*a,0,1)[...,None]; return c*(1-m)+np.array(col)*m
def glow(c,t,s,a): b=np.clip(c-t,0,None); return c+a*sum(ni.gaussian_filter(b,(x*W/2000,x*W/2000,0)) for x in s)
def dots(v,size,ang):
    y,x=np.mgrid[:v.shape[0],:v.shape[1]]; s=size*W/2160; X=(x*np.cos(ang)+y*np.sin(ang))/s; Y=(-x*np.sin(ang)+y*np.cos(ang))/s
    d=np.hypot(X-np.round(X),Y-np.round(Y)); return np.clip((np.sqrt(np.clip(v,0,1))*.72-d)*s/1.2+.5,0,1)
F=down(fig.astype(np.float32))
C=np.clip(C+.55*(C-ni.gaussian_filter(C,(1.1,1.1,0))),0,None); up=C
rng=np.random.default_rng(2); gr=lambda a:rng.normal(size=C.shape[:2])[...,None]*a
yy,xx=np.mgrid[-1:1:C.shape[0]*1j,-1:1:C.shape[1]*1j]; vig=lambda a:(1-a*np.clip(np.hypot(xx*.8,yy*.75)-.45,0,1)**1.5)[...,None]
if style=='bulb':
    P,f=lines(1.2,2.6,1.7,.42,.95); o=ink(C,down(P),(.02,.008,.01),.45); o=ink(o,down(f),(.17,.010,.018),.8); o=glow(o,.8,(12,50),.5)*vig(.5)+gr(.006)
elif style=='day':
    P,f=lines(1.0,2.6,1.7,.42,.95); o=ink(C,down(P),(.12,.17,.24),.30); o=ink(o,down(f),(.17,.010,.018),.8); o=glow(o,.92,(12,50),.25)*vig(.16)+gr(.004)
elif style=='comic':
    kk=W/2160; s=ni.gaussian_filter(C,(3*kk,3*kk,0)); L=lum(s); e=np.array([.0,.05,.14,.27,.44,.66]); v=np.array([.015,.085,.20,.36,.55,.80]); ix=np.digitize(L,e)-1; ix=ix.clip(0,5); wd=.012
    tgt=v[ix]; nx=np.append(e,9)[ix+1]; a=np.clip((L-nx+wd)/wd,0,1); tgt=tgt*(1-a)+v[np.minimum(ix+1,5)]*a
    q=s*(tgt/np.maximum(L,.012))[...,None]; q=np.clip(q,0,1.1); g=lum(q)[...,None]; q=np.clip(g+(q-g)*1.05,0,1); q=.56*q+.44*C*1.12
    Fm=F[...,None]; soft=ni.gaussian_filter(C,(.8,.8,0)); g0=lum(soft)[...,None]; soft=np.clip(g0+(soft-g0)*1.1,0,1); q=q*Fm+(.22*q+.78*soft)*(1-Fm)
    sh=np.clip((.44-L)/.30,0,1)*np.clip(L/.05,0,1); q=ink(q,dots(sh*.5,8.5,.6),(.055,.008,.018),.42*(.1+.9*F))
    hi=(L>.74)*F; q=ink(q,ni.gaussian_filter(hi.astype(float),.8),(1,.90,.74),.32)
    P,f=lines(2.4,6,3.2,.34,.7); q=ink(q,down(P),(.018,.006,.012),.95); o=ink(q,down(f),(.10,.004,.014),.96); o=glow(o,.9,(14,),.35)*vig(.35)+gr(.01)
elif style=='dim':
    g=lum(C)[...,None]; b=g*np.array([.99,.98,1.05])*.85; bg=C*.5+b*.5; o=bg*(1-F[...,None])+C*F[...,None]; o=o*np.array([1,.97,1.02])+np.array([.010,.008,.015])
    P,f=lines(1.5,2.8,2.0,.34,.85); o=ink(o,down(P),(.17,.018,.03),.5); o=ink(o,down(f),(.27,.016,.028),.88); o=glow(o,.75,(14,60),.55)*vig(.55)+gr(.007)
else:
    P,f=lines(0,1.6,1.2,.6,1.1); o=ink(C,down(f),(.20,.03,.025),.5); o=glow(o,.8,(14,60),.5)*vig(.5)+gr(.011)
Image.fromarray((np.clip(o,0,1)*255+.5).astype(np.uint8)).save(out)
