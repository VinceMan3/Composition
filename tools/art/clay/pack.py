"""the light model -> one small zipped file: python pack.py live.npz figure.bin
Numbers of one kind sit together and are stored as steps from the one before, which zips far smaller."""
import sys,gzip,struct,numpy as np
a=np.load(sys.argv[1]); P,T=a['P'].astype(np.float64),a['T'].astype(np.int64); n,m=len(P),T.size
lo=P.min(0); step=float((P.max(0)-lo).max()/65530); q=np.round((P-lo)/step).astype(np.int64)
pl=[]; put=lambda x:pl.append(np.asarray(x).astype(np.int64).astype(np.uint8).tobytes())
for c in range(3): d=np.diff(q[:,c],prepend=0)&65535; put(d&255); put(d>>8)
flat=T.ravel(); top=np.maximum.accumulate(np.r_[-1,flat])[:-1]+1; back=top-flat; assert back.min()>=0 and ((back==0).sum()==n)
put(back&255); put(back>>8&255); put(back>>16)
i8=lambda v,k=127:np.clip(np.round(v*k),-127,127)&255
def w3(v,k=127,s=1): [put(np.int64(np.clip(np.round(v[:,c]*k/s)*s,-127,127))&255) for c in range(3)]
w3(a['N'],127,2); w3(a['NF'],127,2); w3(a['fib'],127,8)
put(a['part']); put(a['mat']); put(np.round(np.clip(a['ao'],0,1)*127)*2); put(np.round(np.clip(a['groove'],0,1)*255/4)*4 if False else np.clip(np.round(np.clip(a['groove'],0,1)*63)*4,0,255))
w=a['w'].copy(); w[:,1:]=np.round(w[:,1:]/4)*4; w[:,0]=255-w[:,1:].sum(1); jn=a['jn'].copy(); jn[w==0]=0
for c in range(4): put(jn[:,c])
for c in range(4): put(w[:,c])
f=a['flex'].copy(); f[:,3]=np.clip(f[:,3],0,127)
for c in range(4): put(np.int64(np.clip(np.round(f[:,c]),-127,127))&255)
for c in range(3): put(np.int64(np.clip(np.round(a['vac'][:,c]),-127,127))&255)
put(a['side']); put(np.round(np.clip(a['sure'],0,1)*63)*4)      # the muscle next door, and how far from the border
put(np.where(a['veinm']>0,np.round(a['vein']*31)*4+128,128)); put(np.round(np.clip(a['veinm'],0,1)*63)*4)      # how far off the nearest vein, to one side or the other, and how big it is
body=struct.pack('<III4f',0x35504d43,n,m,*lo,step)+b''.join(pl); z=gzip.compress(body,9,mtime=0); open(sys.argv[2],'wb').write(z); print(n,m//3,len(body)//1024,'KB ->',len(z)//1024,'KB')
