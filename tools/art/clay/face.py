# the face, as plain shapes melted together. Simple and strong, nobody in particular.
f=ell(0,.034,-.012,.073,.074,.092)
f=U(f,ell(0,.03,.03,.058,.045,.048),.02)                 # forehead
f=U(f,ell(0,-.035,.03,.052,.06,.048),.03)                # face
f=U(f,ell(.040,-.056,.006,.020,.030,.046,.35),.024)       # jaw corner
f=U(f,ell(0,-.086,.050,.029,.016,.023),.024)             # square chin
f=U(f,ell(.044,-.018,.044,.019,.017,.024),.026)          # cheekbone
f=C(f,ell(.030,.010,.094,.020,.0125,.022),.008)          # eye socket
yb=y-.22*(x-.027)                                        # brows dip toward the nose
f=U(f,eg(x-.027,yb-.0205,z-.0712+9*np.clip(x-.024,0,1)**2,.0250,.0078,.0120),.011)
f=U(f,ell(0,.018,.0690,.0115,.013,.010),.010)              # bridge
ball=np.sqrt((x-.0290)**2+(y-.0075)**2+(z-.0655)**2)
f=U(f,ball-.0122,.0012)                                  # eyeball
ys=y-.0048-.16*(x-.029)                                  # a narrow, level look
f=U(f,np.maximum(ball-.0137,-(np.abs(ys)-(.0027-12*(x-.029)**2).clip(.0002,1))),.0012)
f=C(f,np.maximum(np.hypot(x-.0285,y-.0052)-.0018,.071-z),.0006)
f=U(f,ell(0,-.001,.0772,.0088,.0255,.0120,-.36),.011)        # nose
f=U(f,ell(0,-.0180,.0885,.0102,.0082,.0092),.010)
f=U(f,ell(.0094,-.0215,.0828,.0062,.0058,.0085),.005)
f=C(f,ell(.0058,-.0268,.0862,.0032,.0030,.0050),.0015)   # nostril
f=U(f,ell(0,-.05,.066,.028,.018,.016),.012)              # mouth
f=U(f,ell(.004,-.0468,.0790,.0170,.0038,.0065),.006)
f=U(f,ell(0,-.0575,.0790,.0160,.0048,.0066),.006)
f=C(f,ell(0,-.0520+.0,.0930,.0245,.0022,.0135),.0040)
f=C(f,ell(0,-.0715,.086,.015,.004,.007),.008)            # dip above the chin
f=C(f,ell(.066,-.046,.064,.012,.022,.016),.022)           # a little cheek
xe=x-.0035-.16*(y-.010); ear=eg(xe-.0725,(y-.012)*np.cos(.22)-(z+.010)*np.sin(.22),(y-.012)*np.sin(.22)+(z+.010)*np.cos(.22),.0080,.0265,.0165); f=U(f,ear,.011)     # level with the brow and the tip of the nose, leaning in to the jaw, joined all the way down
f=C(f,eg(xe-.0815,y-.015,z+.005,.0045,.0165,.0088),.004); f=U(f,eg(xe-.0750,y-.007,z-.002,.0050,.0062,.0042),.004)
# short hair, swept back and to the side; the hairline sits high with a bare temple
hair=ell(0,.046,-.020,.077,.080,.094)
hair=U(hair,ell(0,.092,.030,.050,.022,.048,-.25),.02)
lineY=lambda x,z:.078-.026*np.clip((x-.034)/.02,0,1)*np.clip((z-.01)/.03,0,1)-np.clip((.040-z)/.05,0,1)*.075-np.clip((-.02-z)/.06,0,1)*.045
flow=sx*150+z*55; comb=.0022*np.sin(flow+3*np.sin(y*38+z*30))+.0013*np.sin(flow*2.3+y*90)+.0006*np.sin(flow*6.1+y*160+2*np.sin(z*60))
hair=np.maximum(hair+comb,(lineY(x,z)-y)*.6); f=U(f,hair,.0030)
