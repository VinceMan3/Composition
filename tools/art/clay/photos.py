"""Old studio photographs for the gym wall, all of him: python photos.py  (makes pic-ph-*.png, hung by scene.py)"""
import subprocess,sys,os,json,numpy as np
from PIL import Image,ImageFilter
R=os.environ.get('REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'))
# name: pose, zoom, panY, wide/tall
L={'side-chest':('side-chest',1.75,.32),'lat-spread':('front-lat-spread',1.0,0),'triceps':('side-triceps',1.75,.32),'back':('back-double-biceps',1.6,.36),'vacuum':('vacuum',1.0,0),
   'thighs':('abs-and-thighs',1.0,0),'archer':('archer',1.0,0),'victory':('victory',1.0,0),'atlas':('atlas',1.0,0),'kneel':('kneeling-classic',1.0,0),'biceps':('front-double-biceps',1.6,.36),'mantis':('mantis',1.0,0),
   'earned':('arnold-back-double-biceps',1.6,.36)}      # the last one goes in the frame that has to be earned
COL=json.dumps(dict(clay='#8a8a8a',deep='#5d5d5d',hair='#151515',trunks='#111111',line='#303030',red='#888888',key='#ffffff',keyPower='2.3',fill='#ffffff',fillPower='.35',rim='#ffffff',rimPower='3',sky='#ffffff',ground='#333333',skyPower='.22'))
subprocess.run([sys.executable,'shot.py',R+'/model/figure.bin','sheet.png','450x600',*[f'{p}:f:{z}:0:{y}' for p,z,y in L.values()]],env={**os.environ,'BG':'#01fe01','COL':COL,'COLS':'4'},check=True)
S=Image.open('sheet.png'); w,h=S.width//4,S.height//4; rng=np.random.default_rng(3)
for i,k in enumerate(L):
    a=np.asarray(S.crop((i%4*w,i//4*h,i%4*w+w,i//4*h+h))).astype(float)/255
    key=np.clip((a[...,1]-np.maximum(a[...,0],a[...,2]))*1.15,0,1); g=a[...,[0,2]].mean(-1)/np.maximum(1-key*.98,.06)*(1-key)
    y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j]; bg=.40*np.exp(-((x+.25)**2/.55+(y+.15)**2/.9))+.05
    cloud=np.asarray(Image.fromarray((rng.random((9,7))*255).astype('uint8')).resize((w,h),3)).astype(float)/255; bg*=.75+.5*cloud
    v=g*(1-key)+bg*key; v=v+.35*(v-np.asarray(Image.fromarray((np.clip(v,0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(14))).astype(float)/255)
    v=np.clip((v-.03)*1.18,0,1)**1.02*(1-.35*np.clip(np.hypot(x,y)-.6,0,1)); v+=rng.normal(size=v.shape)*.022
    v=np.clip(v,0,1)*.82; b=int(w*.045); m=np.full((h+2*b,w+2*b),.80); m[b:-b,b:-b]=v
    Image.fromarray((np.clip(m[...,None]*[1.0,.955,.87],0,1)*255).astype('uint8')).resize((600,int(600*(h+2*b)/(w+2*b)))).save(f'pic-ph-{k}.png')
I=[Image.open(f'pic-ph-{k}.png').resize((250,330)) for k in L]; o=Image.new('RGB',(1500,660))
for i,m in enumerate(I): o.paste(m,(i%6*250,i//6*330))
o.save('look.png')
