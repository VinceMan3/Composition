# A fast look at the clay before the slow steps, straight from the blocks:
#   ONLY=body VIEWS=front,back python sculpt.py rest     (writes quick-<view>.png in seconds)
from PIL import Image as _I
def shade(D,ok,k=1):      # a height map -> plaster under a lamp from the upper left
    D=np.where(ok,D,np.nan); gx=np.nan_to_num((np.roll(D,-1,1)-np.roll(D,1,1))/2)*k; gy=np.nan_to_num((np.roll(D,-1,0)-np.roll(D,1,0))/2)*k
    n=np.stack([-gx,gy,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); L=np.array([-.55,.62,.56]); L/=np.linalg.norm(L)
    d=np.nan_to_num(D); w=ok.astype(float); cav=np.clip((d-ni.gaussian_filter(d*w,7)/np.maximum(ni.gaussian_filter(w,7),1e-3))*.10,-.5,.25)      # hollows go darker
    v=(.10+.80*np.clip(n@L,0,1)+.18*np.clip(n@np.array([.8,.1,.59]),0,1))*(1+cav); return np.where(ok,np.clip(v,0,1),.32)
def look(vol,ax,flip):      # vol: axes across, up, toward
    v=vol if not flip else vol[:,:,::-1]; pos=v>0; ok=pos.any(2); i=v.shape[2]-1-np.argmax(pos[:,:,::-1],2); i=np.clip(i,0,v.shape[2]-2)
    X,Y=np.indices(i.shape); a=v[X,Y,i]; b=v[X,Y,i+1]; return (i+a/np.maximum(a-b,1e-6)).T[::-1],ok.T[::-1]
def show(name,D,ok,z=2.0):
    im=_I.fromarray((shade(ni.gaussian_filter(np.where(ok,D,np.nanmin(np.where(ok,D,np.inf))),.5),ok)*255).astype('uint8')); im.resize((int(im.width*z),int(im.height*z)),_I.LANCZOS).save(f'quick-{name}.png')
VW=os.environ.get('VIEWS','front,back,side').split(',')
xs=np.arange(sd.shape[0])*vx+lo[0]; cut_=np.abs(xs)<.36
for vw in VW:
    if vw=='front': D,ok=look(sd[cut_],0,False); show(vw,D,ok)
    if vw=='back': D,ok=look(sd[cut_][::-1],0,True); show(vw,D,ok)
    if vw=='side':      # his left, without the arm
        t=np.moveaxis(sd[(np.abs(xs)<.19)|((np.arange(sd.shape[1])*vx+lo[1]).max()<0)],0,2); t=np.moveaxis(t,[0,1],[1,0])[::-1]; D,ok=look(t,0,False); show(vw,D,ok)
    if vw.startswith('arm'):      # arm-out, arm-front, arm-in, arm-back: his left arm hung straight down
        S_,E_=bone('upperarm.l'); W_=bone('hand.l')[0]; u=W_-S_; u/=np.linalg.norm(u); f_=np.array([0,0,1.])-u[2]*u; f_/=np.linalg.norm(f_); o_=np.cross(f_,u); o_*=np.sign(o_[0]+o_[1])
        A,B_={'out':(-f_,o_),'front':(o_,f_),'in':(f_,-o_),'back':(-o_,-f_)}[vw[4:]]
        a=np.arange(-.10,.10,.0016); b=np.arange(-.72,.09,.0016); c=np.arange(-.12,.12,.0016); g=S_+a[:,None,None,None]*A-b[None,:,None,None]*u*1.0+c[None,None,:,None]*B_
        t=ni.map_coordinates(sd,np.moveaxis((g-lo)/vx,-1,0),order=1,cval=-.02); D,ok=look(t,0,False); show(vw,D,ok,1.6)
say('pictures')
