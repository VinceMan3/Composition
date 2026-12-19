"""python dim.py bulb.png out.png: the lights-down room: the same warm bulbs turned low, the corners left dark"""
import sys,numpy as np
from PIL import Image
from scipy import ndimage as ni
a=(np.asarray(Image.open(sys.argv[1]).convert('RGB'))/255.)**2.2
L=a@[.2126,.7152,.0722]; H,W=L.shape
pool=ni.gaussian_filter(L,W*.07); pool/=np.percentile(pool,99.5)      # where the bulbs' light already falls
gain=(.20+.30*np.clip(pool,0,1)**.6)
glow=np.clip((L-.75)/.25,0,1)[...,None]                               # the bulbs themselves still burn
b=a*gain[...,None]*[1.0,.93,.82]; b=b*(1-glow*.8)+a*[1,.86,.62]*glow*.8
Image.fromarray((np.clip(b,0,1)**(1/2.2)*255+.5).astype('uint8')).save(sys.argv[2])
