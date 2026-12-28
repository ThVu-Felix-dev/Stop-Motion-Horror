"""One eye, drawn point by point, at any size. Local units: the iris is centred at (0,0), the corners are near x=-1 and x=1."""
import numpy as np,cv2,math
f32=np.float32; sm=lambda x,a,b:(lambda v:v*v*(3-2*v))(np.clip((x-a)/(b-a),0,1)); mix=lambda a,b,u:a+(b-a)*u
_r=np.random.default_rng(12)
def wrapblur(a,**k): b=np.hstack([a[:,-200:],a,a[:,:200]]); return cv2.GaussianBlur(b,(0,0),**k)[:,200:-200]
FIB=wrapblur(_r.random((64,1440)).astype(f32),sigmaX=1.1,sigmaY=9); FIB=(FIB-FIB.min())/(FIB.max()-FIB.min())
FI2=wrapblur(_r.random((64,1440)).astype(f32),sigmaX=5,sigmaY=14); FI2=(FI2-FI2.min())/(FI2.max()-FI2.min())
GR=cv2.GaussianBlur(_r.random((1024,1024)).astype(f32),(0,0),1.2); GR=(GR-GR.mean())/GR.std()
def corner(x): return .035-.045*x
def upper(x,op): a=.60*np.clip(1-np.abs(np.clip(x,-1,1)+.0)**2.3,0,None)**.86*(1+.10*x*0); return corner(x)-a*op+(.27*np.clip(1-x*x,0,None))*(1-op)          # y of the upper lid (up is negative)
def lower(x): return corner(x)+.37*np.clip(1-np.abs(np.clip(x,-1,1))**2.2,0,None)**.95
R=.505
def look(u,v,px,op=1.,tear=0.,t=0.,gaze=(0.,0.),pupil=.40,glow=0.,flip=1,world=None,seed=0):
    """u,v: local coordinates of every pixel; px: size of one pixel in local units. Returns colour (B,G,R) and alpha of the opening."""
    x=u*flip; yu,yl=upper(x,op),lower(x); aa=max(px,.0015)*1.3; inside=sm(v-yu,-aa,aa)*sm(yl-v,-aa,aa)*(np.abs(x)<1.0)
    gx,gy=u-gaze[0],v-gaze[1]; r=np.sqrt(gx*gx+gy*gy); th=np.arctan2(gy,gx); q=np.clip(r/R,0,3)
    # the white: never white. Shadow of the lid, roundness, small veins, wet pink corner
    sh=.30+.70*sm(v-yu,.0,.34); rd=1-.42*sm(np.abs(x),.45,1.02); g=cv2.remap(GR,((u*300+400+seed*90)%1023).astype(f32),((v*300+400)%1023).astype(f32),cv2.INTER_LINEAR)
    w=np.dstack([.90*sh*rd,.905*sh*rd,.92*sh*rd]).astype(f32)*(1+.018*g[...,None]); vein=np.exp(-(np.abs(np.sin(v*17+np.sin(x*9+seed)*1.4+x*5))/.045)**1.2)*sm(np.abs(x),.62,.98)*.20; w*=1-vein[...,None]*f32((1.,.95,.35)); cor=np.exp(-(((x+.96)/.11)**2+((v-.06)/.09)**2)); w=mix(w,f32((.56,.58,.80))*sh[...,None],cor[...,None]*.8)
    # iris: fibres of ink over amber, dark ring, soft light from below where the light leaves again
    ti=((th/(2*np.pi)+.5)*1440)%1439; ri=np.clip(q,0,1)*63; f1=cv2.remap(FIB,ti.astype(f32),ri.astype(f32),cv2.INTER_LINEAR); f2=cv2.remap(FI2,ti.astype(f32),ri.astype(f32),cv2.INTER_LINEAR)
    pr=pupil*(1+.03*math.sin(t*2.3)); body=sm(q,pr,pr+.16)*(1-sm(q,.78,1.0)*.80); lum=(.10+.62*f1*f1*1.6+.24*f2)*body; low=np.exp(-(((gx+.06)/.34)**2+((gy-.25)/.20)**2)); lum=lum*(.62+1.05*low)+.05
    col=np.dstack([lum*(.34+.10*f2),lum*(.62+.10*f2),lum*1.02]); line=sm(np.abs(np.sin(th*46+f2*9)),.0,.16); col*=(.62+.38*line)[...,None]; col*=(1-sm(q,pr+.05,pr-.02))[...,None]; col*=(1-.92*sm(q,.90,1.0))[...,None]
    if world is not None: wc,k=world; m=(1-sm(q,.80,.99))*k; col=mix(col,wc*(1.05-.35*q*q)[...,None],m[...,None]); col+=(np.exp(-((q-.90)/.09)**2)*k*(.35+.65*f1))[...,None]*f32((.75,.62,.42))*.9
    col+=glow*np.exp(-(q/.55)**2)[...,None]*f32((1.0,.85,.55)); ir=1-sm(r,R-aa*1.2,R+aa*1.2); sh2=.42+.58*sm(v-yu,.02,.30); c=mix(w,col*sh2[...,None] if world is None else mix(col*sh2[...,None],col,np.full_like(sh2,world[1])[...,None]),ir[...,None])
    # the window behind the one who is looking, bent on the wet surface
    k=1. if world is None else 1-world[1]*(.75+.25*min(1.,.0022/px)); bx,by=(gx+.17)/.135,(gy+.205)/.155; bx=bx+by*.10; pane=sm(1-np.abs(bx),0,.10)*sm(1-np.abs(by),0,.10)*sm(np.abs(bx),.05,.11)*sm(np.abs(by+.05),.05,.10); c=mix(c,f32((1.02,1.02,1.0)),(pane*.96*k*inside)[...,None]); s2=np.exp(-(((gx-.20)/.055)**2+((gy-.19)/.040)**2)**2); c=mix(c,f32((1.,1.,.98)),(s2*.80*k)[...,None])
    arc=np.exp(-((q-.80)/.05)**2)*sm(np.sin(th-.6),.55,.95); c+=(arc*.22)[...,None]
    # the tear: a lens of water standing on the lower lid, always just about to fall
    if tear>0:
        wob=.012*np.sin(x*9-t*3.1)+.007*np.sin(x*21+t*4.7); h=tear*(.030+.155*np.exp(-((x-.34)/.36)**2)+.06*np.exp(-((x+.42)/.30)**2))*(1+wob*6)*np.clip(1-np.abs(x)**6,0,1); d=(yl-v)/np.maximum(h,1e-4); m=sm(d,-.05,.02)*(1-sm(d,.93,1.05))
        body=c*(1.06+.10*np.sin(d*3))[...,None]+.045; rim=np.exp(-((d-.97)/.10)**2); br=np.exp(-((d-.16)/.15)**2); c=mix(c,body,(m*.9)[...,None]); c+=((br*.40+rim*.55)*m*tear*(.65+.35*np.sin(x*5+t*1.6)))[...,None]
        c*=1-(np.exp(-((d-1.10)/.09)**2)*.35*tear)[...,None]
        for sx,sr in((.34,.042),(.50,.020),(.16,.016),(-.42,.024)): yy=lower(np.array(sx))-.055*tear*(2.0 if sx==.34 else 1.); sp=np.exp(-(((x-sx-.012*math.sin(t*1.9+sx*9))/sr)**2+((v-yy)/(sr*.85))**2)**1.5); c=mix(c,f32((1.06,1.05,1.03)),(sp*min(1,tear*1.3))[...,None])
    ed=np.exp(-((v-yu)/.045)**2)*.75; c*=(1-ed*(v>yu-.02))[...,None]
    return np.clip(c,0,1.6),inside
def lashes(im,cx,cy,s,op=1.,flip=1,t=0.,wet=0.,seed=0,ink=(14,12,12),rot=0.):
    """Drawn after the ball: the two lids, the fold, and every lash by itself, tapering."""
    sh=5; K=1<<sh; c_,s_=math.cos(rot),math.sin(rot)
    def P(p): p=np.asarray(p,float); X,Y=p[...,0]*flip*s,p[...,1]*s; return np.stack([(cx+X*c_-Y*s_)*K,(cy+X*s_+Y*c_)*K],-1).round().astype(np.int32)
    X=np.linspace(-1.05,1.05,90); U=np.stack([X,upper(np.clip(X,-1.02,1.02),op)],1); L=np.stack([X,lower(np.clip(X,-1.0,1.0))],1); X2=X[4:-4]
    w=(.006+.050*np.clip(1-((X-.25)/1.2)**2,0,1))*np.clip((1.06-np.abs(X))*9,0,1); top=U-np.stack([0*X,w],1); cv2.fillPoly(im,[P(np.vstack([U+np.stack([0*X,.010+0*X],1),top[::-1]]))],ink,cv2.LINE_AA,sh)
    w=(.003+.012*sm(X,-.2,.9))*np.clip((1.05-np.abs(X))*9,0,1); cv2.fillPoly(im,[P(np.vstack([L,(L+np.stack([0*X,w],1))[::-1]]))],tuple(int(i+52) for i in ink),cv2.LINE_AA,sh)
    for off,wd,a in((.20,.013,30),(.27,.006,95)): f=np.stack([X2,upper(np.clip(X2,-1.02,1.02),max(op,.55))-off*(1-.55*np.abs(X2)**3)-.02],1)[8:-3]; z=np.sin(np.linspace(0,np.pi,len(f)))*wd; cv2.fillPoly(im,[P(np.vstack([f,(f-np.stack([0*z,z],1))[::-1]]))],tuple(int(i+a) for i in ink),cv2.LINE_AA,sh)
    r=np.random.default_rng(seed+3)
    def lash(x0,y0,ang,ln,cv,wd,col): q=np.linspace(0,1,9); a=ang+cv*q; dx=np.cumsum(np.cos(a))*ln/9; dy=np.cumsum(np.sin(a))*ln/9; p=np.stack([x0+dx-dx[0],y0+dy-dy[0]],1); n=np.stack([-np.sin(a),np.cos(a)],1)*(wd*(1-q)**.8)[:,None]; cv2.fillPoly(im,[P(np.vstack([p+n,(p-n)[::-1]]))],col,cv2.LINE_AA,sh)
    for i in range(46): x=-.86+1.86*i/45+r.uniform(-.018,.018); y=float(upper(np.array(x),op))-.02; k=(x+1)/2; clump=.09*math.sin(i*1.9)*(.4+wet); ang=mix(math.radians(-122),math.radians(-28),k**1.15)+clump; ang=mix(-ang*.5+.5,ang,op) if op<1 else ang; lash(x,y,ang,(.12+.30*k**1.2)*r.uniform(.78,1.12),mix(-.75,-.85,k)+.05*math.sin(t*1.3+i),.0100+.006*k,ink)
    for i in range(26): x=-.62+1.48*i/25+r.uniform(-.02,.02); y=float(lower(np.array(x)))+.012; k=(x+1)/2; lash(x,y,mix(math.radians(112),math.radians(48),k)+.12*math.sin(i*2.1)*(1+wet),(.045+.095*k)*r.uniform(.7,1.2),.35,.0052,tuple(int(v+22) for v in ink))
    return im
if __name__=='__main__':
    W,H=1600,1000; gy,gx=np.mgrid[0:H,0:W].astype(f32); s=640.; O=[]
    for op,te in((1,.0),(1,1.),(.62,.9),(.08,.9)):
        c,a=look((gx-800)/s,(gy-520)/s,1/s,op=op,tear=te,t=1.); im=np.full((H,W,3),232,f32); im=im*(1-a[...,None])+c*255*a[...,None]; im=np.clip(im,0,255).astype(np.uint8); O.append(cv2.resize(lashes(im,800,520,s,op=op,wet=te),(1000,625),interpolation=cv2.INTER_AREA))
    cv2.imwrite('/tmp/e.jpg',np.vstack([np.hstack(O[:2]),np.hstack(O[2:])]))
