# the face, as plain shapes melted together. Bald, classic and strong, nobody in particular.
# x is out from the middle, y up from between the eyes, z toward you, in meters.
def rod_(a,b,r0,r1,X=None):
    X=X or (x,y,z); a,b=np.array(a),np.array(b); d=b-a; t=np.clip(((X[0]-a[0])*d[0]+(X[1]-a[1])*d[1]+(X[2]-a[2])*d[2])/(d@d),0,1); return np.sqrt((X[0]-a[0]-t*d[0])**2+(X[1]-a[1]-t*d[1])**2+(X[2]-a[2]-t*d[2])**2)-(r0+(r1-r0)*t)
f=ell(0,.034,-.0075,.0725,.0735,.0835)
f=U(f,ell(0,.034,.030,.0575,.046,.0485),.024)                  # forehead
f=U(f,ell(0,-.028,.020,.0575,.0660,.0545),.026)                # face
f=U(f,rod_((.0575,-.0120,-.0100),(.0545,-.0630,-.0050),.0110,.0112),.016)      # back of the jaw, straight down from the ear to its corner
f=U(f,rod_((.0545,-.0630,-.0050),(.0220,-.0925,.0530),.0112,.0118),.009)      # and along it to the chin
f=U(f,ell(0,-.0915,.0600,.0255,.0150,.0190),.012)              # a square chin
f=U(f,ell(.0115,-.0930,.0585,.0150,.0125,.0165),.014)          # with two corners
f=U(f,ell(.0400,-.0470,.0330,.0165,.0270,.0185),.028)          # the cheek itself
f=U(f,ell(.0440,-.0190,.0400,.0205,.0140,.0205),.030)          # cheekbone, high and firm
f=C(f,ell(.0770,-.0500,.0580,.0130,.0190,.0180),.034)          # a hollow under the bone
_fl=-.0760-.46*(z+.005)+.009*np.clip(1-(x/.040)**2,0,1)*np.clip((.046-z)/.02,0,1)
f=C(f,np.maximum(y-_fl,z-.075),.007)                           # flat underneath, from the corner of the jaw to the chin
f=C(f,ell(.0300,.0065,.0950,.0185,.0105,.0215),.010)           # eye socket
f=U(f,U(rod_((.0085,.0175,.0765),(.0300,.0215,.0745),.0070,.0076),rod_((.0300,.0215,.0745),(.0505,.0145,.0550),.0076,.0064),.004),.014)      # a level, heavy brow
xe=x-.0305; ball=np.sqrt(xe**2+(y-.0055)**2+(z-.0625)**2)
f=U(f,ball-.0124,.0015)                                        # eye
ye=y-.0050-.08*xe; w_=np.clip(1-(xe/.0150)**2,0,1); gap=np.maximum(ye-.0042*w_,-.0032*w_-ye)
f=U(f,np.maximum(ball-.0146,-gap),.0022)                       # its lids
f=U(f,rod_((0,.0150,.0760),(0,-.0215,.0935),.0068,.0070),.010)      # nose: a straight bridge
f=U(f,ell(0,-.0120,.0770,.0128,.0230,.0130),.010)
f=U(f,ell(0,-.0265,.0935,.0086,.0074,.0084),.007)
f=U(f,ell(.0108,-.0285,.0830,.0056,.0060,.0092),.006)
f=C(f,ell(.0062,-.0350,.0865,.0034,.0026,.0052),.0015)         # nostril
f=U(f,ell(0,-.0580,.0600,.0300,.0210,.0190),.014)              # mouth
f=C(f,ell(0,-.0440,.0840,.0032,.0070,.0036),.004)
f=U(f,U(rod_((0,-.0542,.0772),(.0070,-.0542,.0768),.0044,.0044),rod_((.0070,-.0542,.0768),(.0235,-.0590,.0685),.0044,.0022),.002),.005)
f=U(f,U(rod_((0,-.0655,.0765),(.0070,-.0655,.0760),.0054,.0054),rod_((.0070,-.0655,.0760),(.0205,-.0625,.0695),.0054,.0026),.002),.005)
f=C(f,rod_((0,-.0597,.0858),(.0215,-.0607,.0725),.0016,.0006),.0060)
f=C(f,ell(0,-.0775,.0855,.0170,.0045,.0070),.010)              # the dip between lip and chin
# The ear, drawn flat first: ue runs back from where it joins the head, ve up it, ne out of it.
_a,_t=.40,.20; dx,dy,dz=x-.0700,y+.004,z+.006; _b=dx*np.sin(_a)-dz*np.cos(_a); ne=dx*np.cos(_a)+dz*np.sin(_a); ue=_b*np.cos(_t)-dy*np.sin(_t); ve=_b*np.sin(_t)+dy*np.cos(_t); EA=(ue,ve,ne)
def chain(P,r,k=.0015):      # a soft line through the points
    P=np.array(P); i=np.arange(len(P)); m=np.linspace(0,len(P)-1,4*len(P)-3); j=np.clip(m.astype(int),0,len(P)-2); t=(m-j)[:,None]; A_=P[np.clip(j-1,0,None)]; B_=P[j]; C_=P[j+1]; D_=P[np.clip(j+2,None,len(P)-1)]
    P=.5*(2*B_+(C_-A_)*t+(2*A_-5*B_+4*C_-D_)*t*t+(3*B_-A_-3*C_+D_)*t**3); o=None
    for p,q in zip(P,P[1:]): s_=rod_(p,q,r,r,EA); o=s_ if o is None else np.minimum(o,s_)
    return o
ear=eg(ue-.0135,ve-.002,ne+.0005,.0165,.0275,.0042)
ear=U(ear,eg(ue-.0085,ve+.0240,ne-.0005,.0080,.0080,.0040),.006)                     # lobe
ear=C(ear,eg(ue-.0105,ve+.0020,ne-.0050,.0080,.0120,.0075),.0025)                    # the bowl
ear=U(ear,chain(((.0060,-.0010,.0010),(.0020,.0100,.0025),(.0050,.0215,.0035),(.0135,.0280,.0040),(.0235,.0240,.0042),(.0290,.0125,.0040),(.0285,-.0010,.0034),(.0230,-.0130,.0026),(.0160,-.0215,.0016)),.0026),.0022)   # the rolled rim
ear=U(ear,chain(((.0120,.0170,.0022),(.0195,.0100,.0032),(.0212,-.0010,.0034),(.0165,-.0120,.0028)),.0021),.0030)      # the ridge inside it
ear=U(ear,eg(ue-.0010,ve+.0050,ne-.0020,.0036,.0060,.0036),.0030)                     # the little flap in front
f=U(f,ear,.006)
# Hair would go here, as its own shape melted on with U(). He is bald for now; hairstyles come later.
hair=np.full_like(f,1.)
