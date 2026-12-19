"""adds a sculpted head, trunks and crease shading: python head.py pose"""
import sys,json,numpy as np,time
from scipy import ndimage as ni
from scipy.spatial import cKDTree
from skimage import measure
pose=sys.argv[1]; t0=time.time()
J=json.load(open('poses.json'));P=J['out'][pose]; B=np.load(pose+'.npz'); S=np.load(pose+'.npz.vol.npz')
sd=S['sd'].astype(np.float32); lo=S['lo']; vx=float(S['vx'])
M=np.array(P['mats']).reshape(-1,2,4)[P['names'].index('head')]
q,d=M; Rm=lambda v:v+2*np.cross(q[:3],np.cross(q[:3],v)+q[3]*v)
tr=2*(q[3]*d[:3]-d[3]*q[:3]+np.cross(q[:3],d[:3]))
Rmat=np.stack([Rm(e) for e in np.eye(3)],1)
# grid around the head, in the head's own standing space
c=Rm(np.array([0,1.606,-.01]))+tr
i0=np.maximum(((c-.19-lo)/vx).astype(int),0); i1=np.minimum(((c+.19-lo)/vx).astype(int),sd.shape)
g=np.stack(np.meshgrid(*[np.arange(a,b) for a,b in zip(i0,i1)],indexing='ij'),-1)*vx+lo
h=((g-tr)@Rmat-[0,1.53,-.01])/1.07+[0,1.53,-.01]      # inverse turn
x=np.abs(h[...,0]); sx=h[...,0]; y=h[...,1]-1.606; z=h[...,2]+.01
def ell(cx,cy,cz,a,b,c_,tilt=0):
    X=x-cx;Y=y-cy;Z=z-cz; ct,s=np.cos(tilt),np.sin(tilt); Y,Z=Y*ct-Z*s,Y*s+Z*ct
    k=np.sqrt((X/a)**2+(Y/b)**2+(Z/c_)**2); k2=np.sqrt((X/a**2)**2+(Y/b**2)**2+(Z/c_**2)**2)+1e-9; return k*(k-1)/k2
def U(a,b,k): hh=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-hh)+a*hh-k*hh*(1-hh)
def C(a,b,k): return -U(-a,b,k)     # a minus b
f=ell(0,.034,-.012,.073,.074,.092)
f=U(f,ell(0,.03,.03,.058,.045,.048),.02)                 # forehead
f=U(f,ell(0,-.035,.03,.056,.06,.048),.03)                # face
f=U(f,ell(.038,-.062,.010,.021,.024,.045,.35),.02)       # jaw corner
f=U(f,ell(0,-.085,.048,.034,.016,.024),.026)           # square chin
f=U(f,ell(.045,-.010,.046,.018,.011,.022),.018)          # cheekbone
f=U(f,ell(.026,.030,.072,.028,.009,.013,.1),.012)        # heavy brow
f=C(f,ell(.028,.010,.092,.017,.0095,.018),.010)          # eye socket
f=U(f,ell(.028,.0085,.0695,.013,.0075,.010),.003)        # eye
f=C(f,ell(.028,.0065,.082,.013,.0012,.006),.0015)        # lid line
f=U(f,ell(0,.004,.083,.0075,.028,.013,-.30),.008)        # nose
f=U(f,ell(0,-.018,.0945,.0105,.0085,.012),.007)
f=U(f,ell(.009,-.021,.085,.006,.0055,.008),.008)
f=U(f,ell(0,-.05,.066,.028,.018,.016),.012)              # mouth mound
f=U(f,ell(0,-.0465,.0805,.020,.0042,.007),.005)
f=U(f,ell(0,-.0575,.0795,.016,.0052,.007),.005)
f=C(f,ell(0,-.0520,.091,.022,.0014,.012),.005)
f=C(f,ell(0,-.0715,.085,.016,.004,.007),.010)            # dip above the chin
f=C(f,ell(.056,-.045,.054,.007,.016,.008),.02)            # a little cheek
f=U(f,ell(.074,.002,-.012,.009,.030,.017,.25),.006)      # ear
f=C(f,ell(.084,.004,-.006,.005,.018,.009,.25),.005)
# short hair, swept back and to the side; the hairline sits high with a bare temple
hair=ell(0,.046,-.020,.077,.080,.094)
hair=U(hair,ell(0,.092,.030,.050,.022,.048,-.25),.02)
lineY=lambda x,z:.078-.026*np.clip((x-.034)/.02,0,1)*np.clip((z-.01)/.03,0,1)-np.clip((.040-z)/.05,0,1)*.075-np.clip((-.02-z)/.06,0,1)*.045
flow=sx*150+z*55; comb=.0022*np.sin(flow+3*np.sin(y*38+z*30))+.0013*np.sin(flow*2.3+y*90)
hair=np.maximum(hair+comb,(lineY(x,z)-y)*.6); f=U(f,hair,.0035)
ish=f<.004
sub=tuple(slice(a,b) for a,b in zip(i0,i1))
body=-sd[sub]
# take the egg away above the neck, then blend the new head on
egg=ell(0,0,0,.08,.12,.11); away=np.where((y>-.075)&(egg<.02),.03,-1)
body=np.maximum(body,np.where(away>0,away,body))
new=U(body,f,.012); sd[sub]=-new
keep=sd[sub].copy(); sd=ni.gaussian_filter(sd,1.15); sd[sub]=np.where(ish|(np.abs(y)<.11)&(y>-.08),ni.gaussian_filter(keep,.6),sd[sub])
V,F,N,_=measure.marching_cubes(sd,0)
big=ni.gaussian_filter(sd,3.2); cav=ni.map_coordinates(big,V.T,order=1)
wide=ni.gaussian_filter(sd,9); cav2=ni.map_coordinates(wide,V.T,order=1)
Vw=V*vx+lo; D0,I=cKDTree(B['V']).query(Vw,workers=-1)
hh=((Vw-tr)@Rmat-[0,1.53,-.01])/1.07+[0,1.53,-.01]; onhead=np.linalg.norm((hh-[0,1.62,-.01])/[.1,.135,.13],axis=1)<1
hy=hh[:,1]-1.606; hz=hh[:,2]+.01; line=.078-.026*np.clip((np.abs(hh[:,0])-.034)/.02,0,1)*np.clip((hz-.01)/.03,0,1)-np.clip((.040-hz)/.05,0,1)*.075-np.clip((-.02-hz)/.06,0,1)*.045
ear=((np.abs(hh[:,0])-.074)/.012)**2+((hy-.002)/.033)**2+((hz+.012)/.021)**2
ishair=onhead&(hy>line+.002)&(ear>1)
ao=B['ao'][I]; ao=np.where(onhead,1,ao)
part=np.where(onhead,0,B['part'][I]); piece=np.where(onhead,999,B['piece'][I])
import scipy.sparse as sp
def smooth(F,n,val,it):
    e=np.vstack([F[:,:2],F[:,1:],F[:,[2,0]]]); A=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)).tocsr(); A=A+A.T; A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    for _ in range(it): val=.3*val+.7*(A@val)
    return val
ao=smooth(F,len(V),ao,7)
cav=smooth(F,len(V),cav,8)
# press the gaps between muscles in a touch deeper
Nn=N/np.linalg.norm(N,axis=1,keepdims=True); gm=np.stack([ni.map_coordinates(a,V.T,order=1) for a in np.gradient(sd)],1); gm/=np.linalg.norm(gm,axis=1,keepdims=True)
Vw=Vw+gm*(np.clip(.85-ao,0,.5)*.006)[:,None]
np.savez(pose+'.fig.npz',V=Vw,F=F,cav=cav/vx,cav2=cav2/vx,ao=ao,part=part,piece=piece,hair=ishair,fib=B['fib'][I],flex=B['flex'][I]*~onhead,face=P['face'])
# trunks: a smooth shell over the hips
soft=np.maximum(ni.gaussian_filter(sd,4)+.0035,ni.gaussian_filter(sd,1.2)+.0045); V2,F2,_,_=measure.marching_cubes(soft,0); V2=V2*vx+lo
_,I2=cKDTree(B['V']).query(V2,workers=-1); r=B['rest'][I2]; pn=B['part'][I2]
r=smooth(F2,len(V2),r,40)
ax=np.abs(r[:,0]); t=np.clip(ax/.17,0,1); fr=np.clip((r[:,2]+.03)/.05,0,1)
low=fr*(.800+.145*t**1.15)+(1-fr)*(.805+.095*t**1.5); top=.985-.018*np.clip((r[:,2]+.02)/.1,0,1)
cut=np.minimum(r[:,1]-low,top-r[:,1]); keepv=(cut>-.02)&(ax<.245)
Ft=F2[keepv[F2].all(1)]
# biggest piece only
from scipy.sparse.csgraph import connected_components
e=np.vstack([Ft[:,:2],Ft[:,1:]]); _,lb=connected_components(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(V2),)*2),directed=False)
L=np.bincount(lb[Ft[:,0]]).argmax(); Ft=Ft[lb[Ft[:,0]]==L]
u,inv=np.unique(Ft,return_inverse=True); np.savez(pose+'.trunks.npz',V=V2[u],F=inv.reshape(-1,3),band=(top-r[:,1])[u],cut=cut[u])
print(pose,len(V),len(u),f'{time.time()-t0:.0f}s')
