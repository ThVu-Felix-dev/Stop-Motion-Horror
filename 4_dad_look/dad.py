"""DAD, LOOK. 53.3 seconds. A room, a doorway, and what is inside one eye.   python film2.py t1,t2 | --render A B out.mp4"""
import sys,os
import world as wd; from world import *; import eye as EY, film as F1
B=BAR; N=1280; LG={}
def hi(n,x,box,ref):
    """The same figure four times sharper, sitting exactly where the small one sat."""
    if not os.path.exists(f'img/{x}.png'): SP[n]=SP[ref]; return
    k=key4(x); (ox,oy),(rx,ry,rw,rh)=box; a=(rx-ox)*4; b=(ry-oy)*4; H_,W_=rh*4,rw*4; o=np.zeros((H_,W_,4),f32); y0,x0=max(0,-b),max(0,-a); sy_,sx_=max(0,b),max(0,a); hh=min(H_-y0,k.shape[0]-sy_); ww=min(W_-x0,k.shape[1]-sx_); o[y0:y0+hh,x0:x0+ww]=k[sy_:sy_+hh,sx_:sx_+ww]; LG[n]=o; i=o.copy(); i[...,:3]*=i[...,3:]/255; p=SP[ref]; SP[n]=dict(i=i,r=4.,h0=p['h0'],w0=p['w0'],ax=p['ax'],k=p['k'])
hi('DAD','x_dad0',((88,294),(94,300,602,1061)),'dad_0'); hi('G1','x_g61',((822,145),(830,153,452,1221)),'g6_1'); hi('G2','x_g62',((1490,232),(1498,240,359,1133)),'g6_2'); hi('G3','x_g63',((2048,225),(2056,233,502,1135)),'g6_3')
# her eyes are taken out of the picture and given back alive
EYES=[((1646.7-1498)/1.,(377.6-240)/1.),((1709.2-1498)/1.,(377.6-240)/1.)]; EW=17.6
if SP['G2']['r']==4.:
    i=SP['G2']['i']; m=np.zeros(i.shape[:2],np.uint8)
    for x,y in EYES: cv2.ellipse(m,(int(x*4),int(y*4-6)),(92,56),0,0,360,255,-1)
    s=i[...,:3].copy(); sk=cv2.inpaint(cv2.resize(s,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA).round().clip(0,255).astype(np.uint8),(cv2.resize(m,None,fx=.25,fy=.25)>0).astype(np.uint8)*255,7,cv2.INPAINT_TELEA); sk=cv2.resize(cv2.GaussianBlur(sk,(0,0),3),(i.shape[1],i.shape[0]),interpolation=cv2.INTER_CUBIC).astype(f32); m=cv2.GaussianBlur(m,(0,0),7).astype(f32)[...,None]/255; i[...,:3]=s*(1-m)+sk*m
SP['G2S']=dict(SP['G2'],i=cv2.GaussianBlur(SP['G2']['i'],(0,0),1.5))
def big(n,L,s): return L if s*SP[n]['k']/1.>1.25*.5*Q and SP[L]['r']==4. else n
def seam(t): return t-13.3333
# ---------- 2. he says it
def dadface(t):
    """The lips move. Nothing else does, except the thumb."""
    w=F1.dadwarp(t); m=0.
    for a,b,k in((3.95,4.62,.55),(4.86,5.02,.8),(5.04,5.16,.55),(5.18,5.42,.95),(5.44,5.62,.6)): m=max(m,k*E(t,a,a+.07)*(1-E(t,b-.08,b)))
    m*=.86+.14*sin(t*31); st={}
    def g(u,v): st['u'],st['v']=u,v; du,dv=w(u,v); j=(1-sm(np.abs(u-.0035),.030,.075))*sm(v,.735,.765)*(1-sm(v,.7995,.8015)); return du,dv-.0125*m*j
    def paint(u,v,o):
        u,v=st['u'],st['v']
        if m>.02: e=((u-.0035)/.0165)**2+((v-(.8000-.0055*m))/(.0072*m+.0006))**2; a=(1-sm(e,.72,1.05))[...,None]*o[...,3:]/255; tg=sm(-(v-(.8000-.0085*m)),-.002,.002)[...,None]; c=f32((30,24,34))*(1-tg*.6)+f32((78,74,120))*tg*.6; o[...,:3]=o[...,:3]*(1-a)+c*a
        for cx in(-.0268,.0322):                                    # the whole world, scrolling by in his glasses
            x,y=(u-cx)/.0178,(v-.8485)/.0172; r=x*x+y*y; a=(1-sm(r,.80,.96)); z=(y*1.6-x*.2+t*.55)%1.; bar=((z<.40)&(np.abs(x)<.62)).astype(f32)*.55+((z>.5)&(z<.58)&(x>-.62)&(x<.3)).astype(f32)*.8+((z>.68)&(z<.76)&(x>-.62)&(x<.05)).astype(f32)*.8; q=(a*(.15+.42*bar)*(.75+.25*sin(t*9)))[...,None]*o[...,3:]/255; o[...,:3]=o[...,:3]*(1-q)+f32((255,226,170))*q
        return np.ones(u.shape,f32)
    return g,paint
def room(t,c,old=0,girl=True,note_=0.,dof=0.,glowk=1.,lampk=1.):
    X,Y=box(c); f=interior(c,X.astype(f32),Y.astype(f32))
    if dof>.4: s=cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA); f=cv2.resize(cv2.GaussianBlur(s,(0,0),dof*Q),(W,H))
    lp=scr(746,752,1.,c); lx,ly=lp[0]/S,lp[1]/S; px,py,ps=ground(566,1332,c); k=ps/S; phx,phy=px/S,(py-470*ps)/S; fk=.93+.07*sin(t*23)*sin(t*7.1); f=shadow(f,px,py-14*ps,215*ps,38*ps,.62)
    if old: f=draw(f,'dad_2',px,py,ps,warp=dadwarp(t),tint=(.72,.74,.76))
    else: w,pa=dadface(t); n=big('dad_0','DAD',ps/S*2); f=draw(f,n,px,py,ps,warp=w,cut=pa if n=='DAD' else None,tint=(.74,.76,.78))
    if girl: f=girl(f,t,c)
    near=E(c[2],.15,.42); f=light(f,np.array((.33,.34,.36))*(1-.25*near),[(lx,ly,330*(1+near),420*(1+near),(.42*lampk,.68*lampk,.88*lampk)),(phx,phy-55*k,105*k,165*k,tuple(np.array((1.55,1.08,.52))*(.58+.10*near)*glowk*fk)),((215-CX)*k+CX,960,230*k,430*k,(.34,.42,.47))]); return motes(f,t,40,1,.30)
CAM=[(3.1,F1.cam(3.1)),(4.55,(.0775,-.014,.452)),(6.45,(.0775,-.011,.470)),(7.75,(-.106,.026,.352)),(9.35,(-.108,.034,.372)),(10.4,(-.150,.040,.40))]
def rcam(t): return tuple(spline(t,[(a,p[i]) for a,p in CAM]) for i in range(3))
def girl_room(f,t,c):
    x,y,s=ground(215,1362,c); f=shadow(f,x,y-6*s,85*s,17*s); L=s/S>1.3; a=E(t,8.04,8.15); d=E(t,7.7,8.7); w=girlwarp(t,1-.7*d); turn=E(t,9.35,9.7)
    b_=1-E(t,8.05,8.17)
    if b_>0: f=draw(f,'G1' if L else 'g6_1',x,y+34*s*(1-b_),s,warp=w,sy=1-.04*a,al=b_)
    if a>0 and turn<1: f=draw(f,'G2' if L else 'g6_2',x,y+3*s*d,s*(1.+.0),warp=w,al=a); f=eyes_on(f,x,y+3*s*d,s,t,w,.86-.10*d,0.,al=a) if L else f
    if turn>0: f=draw(f,'G3' if L else 'g6_3',x-60*s*E(t,9.5,10.4),y,s,warp=w,al=turn)
    return f
def one_eye(q0,cx,cy,e,i,fl_,t,op,tear,wc,gaze,glow,al,N=1):
    if N>1:
        h,w=q0.shape[:2]; b=cv2.resize(q0,(w*N,h*N),interpolation=cv2.INTER_CUBIC); o=one_eye(b.copy(),cx*N,cy*N,e*N,i,fl_,t,op,tear,None,gaze,glow,1.); return q0+cv2.resize(o-b,(w,h),interpolation=cv2.INTER_AREA)*al
    h,w=q0.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(f32); f=q0
    # inner corner towards the nose, the brow side a little lower: that is what sad looks like
    rot=-.10*fl_; uu=(xx-cx)/e; vv=(yy-cy)/e; c_,s_=cos(rot),sin(rot); a_=uu*c_+vv*s_; b_=-uu*s_+vv*c_; c,ins=EY.look(a_,b_,1/e,op=op,tear=tear,t=t,gaze=gaze,flip=fl_,world=wc,glow=glow,seed=i,pupil=.40+.05*tear)
    sh=np.exp(-((a_/1.25)**2+((b_+.06)/.78)**2)**1.5)*.16+np.exp(-((a_/1.0)**2+((b_-.46)/.15)**2))*.10; q=f; base=q.copy(); q=q*(1-sh)[...,None]
    if e>70: n=EY.GR[(np.abs(vv*210).astype(int)+37)%1024,(np.abs(uu*210).astype(int)+91)%1024]; hh=np.abs(np.sin((a_*.75+b_)*58+n*.5)); q*=(1-(1-sm(hh,.05,.34))*.24*np.exp(-((a_/1.35)**2+((b_+.10)/.80)**2)**3)*sm(np.abs(b_+.05)+np.abs(a_)*.3,.45,.62))[...,None]
    L_=255*np.ones(3,f32)*f32((.93,.955,.985)); q=q*(1-ins[...,None])+c*L_*ins[...,None]; k=np.clip(q,0,255).astype(np.uint8); g=np.maximum(q-255,0); k=EY.lashes(k,cx,cy,e,op=op,flip=fl_,t=t,wet=tear,seed=i,rot=rot); return base*(1-al)+(fl(k)+g)*al
def eyes_on(f,x,y,s,t,w,op,tear,world=None,al=1.,gaze=(0,0),glow=0.,only=None):
    """Put the living eyes where the drawn ones were. s: screen pixels per base pixel."""
    p=SP['G2']; z=p['k']*s
    for i,(ex,ey) in enumerate(EYES):
        u=(ex-p['ax'])/p['h0']; v=1-ey/p['h0']; du,dv=w(np.float32([[u]]),np.float32([[v]])) if w else (0,0); cx=x+(u+float(np.ravel(du)[0] if w else 0))*p['h0']*z; cy=y-(v+float(np.ravel(dv)[0] if w else 0))*p['h0']*z; e=EW*z; fl_=-1 if i==0 else 1; r=int(e*1.75)+4; x0,x1,y0,y1=max(0,int(cx)-r),min(W,int(cx)+r),max(0,int(cy)-r),min(H,int(cy)+r)
        if x1<=x0 or y1<=y0: continue
        N=4 if e<34 else 3 if e<60 else 1                                  # while she is far away the lashes are finer than a pixel
        f[y0:y1,x0:x1]=one_eye(f[y0:y1,x0:x1],cx-x0,cy-y0,e,i,fl_,t,op,tear,None if world is None else (world[0][y0:y1,x0:x1],world[1]),gaze,glow,al,N)
    return f
# ---------- 4..6. the doorway, and into her eye
DOOR=cv2.imread('img/door.png',-1); DG=(1262-760)/F
def plane(Z,c): return CX+((bx-CX)*(Z-c[2])+F*c[0])/1.*1.,760+((by-760)*(Z-c[2])+F*c[1])
def dscr(x,y,Z,c): k=1/(Z-c[2]); return (CX+((x-CX)*Z*0+(x-CX)-F*c[0])*k)*S,(760+((y-760)-F*c[1])*k)*S,k*S          # x,y measured on the door plane Z=1
def doorview(t,c,old,gone=0.,girlz=None):
    """c is in door units: the door stands at distance 1, the room picture at 2.3."""
    m=.62*1.; rm=ROOMPIC(t,old); X=CX+((bx-CX)*(2.3-c[2])+F*c[0]*1.)/2.3; Y=760+((by-760)*(2.3-c[2])+F*c[1])/2.3; u,v=(X-159)/m,(Y-342)/m; vv=np.where(v<1,2-v,np.where(v>1510,3020-v,v)); f=cv2.remap(rm,(np.clip(u,1,848)*S).astype(f32),(vv*S).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if u.min()<2 or u.max()>848:                                       # the room goes on: the rest of the clock, the rest of the shelves
        sd=np.maximum(sm(-u,-3,1),sm(u,846,850)); e=fl(cv2.remap(SIDES,(u+170).astype(f32),vv.astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)); f=over(f,e*f32((.30,.36,.40)),sd)
    f=f*(1-.5*sm(v,1500,1700))[...,None]
    return f
_rp={}
def sides():
    w=cv2.imread('img/rail.png'); o=np.zeros((1512,1190,3),np.uint8); o[:,170:1020]=cv2.imread('img/room.png')
    y,x=np.mgrid[0:1512,0:1190].astype(f32); x-=170; r=cv2.remap(w,(2356+(x-850)/.637).astype(f32),(344+(y-510)/.637).astype(f32),cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE); l=cv2.remap(w,(276+x/.643).astype(f32),(323+(y-498)/.643).astype(f32),cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE); o[:,1020:]=r[:,1020:]; o[:,:170]=l[:,:170]; return o
SIDES=sides()
def ROOMPIC(t,old):
    k=(round(t*24),old)
    if _rp.get('k')!=k: _rp['k']=k; _rp['v']=room(t,(0.,0.,0.0),old=old,girl=None,glowk=1.5,lampk=.75)*.92
    return _rp['v']
def doorlayer(f,c):
    X=CX+((bx-CX)*(1-c[2])+F*c[0]); Y=760+((by-760)*(1-c[2])+F*c[1]); d=cv2.remap(DOOR,(X*2).astype(f32),(Y*2).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); a=fl(d[...,3:])/255; return f*(1-a)+fl(d[...,:3])*a*.92
KM=[(10.0,.0),(12.6,.06),(14.6,1.24),(16.2,2.54),(17.4,2.88),(18.5,3.81),(19.55,4.12),(20.0,4.71),(20.62,7.66)]     # natural logarithm of how much closer we are
def stepwarp(t,ph,k):
    """She walks towards us: one foot leaves the floor, the knee gives, the body goes over the other foot."""
    g=girlwarp(t,.6); a,b=max(0.,sin(ph))**.8*k,max(0.,-sin(ph))**.8*k; dip=.006*(1-abs(sin(ph)))*k
    def h(u,v):
        du,dv=g(u,v); leg=1-sm(v,.0,.30); up=1-sm(v,.16,.34); L=1-sm(u,-.012,.012); lift=(a*L+b*(1-L))*up*.040; body=sm(v,.10,.34)
        return du+(.010*sin(ph)*k)*body-.006*(a*L-b*(1-L))*leg,dv+lift-dip*body
    return h
def doorshot(t):
    g=min(1.,max(0.,(t-9.9)/2.75)); g=g+.08*sin(g*TAU*2)/TAU; g=g if t<12.65 else 1.; Zg=1.17-.29*g; m=math.exp(spline(t,KM)); Z0=.88
    gx_=333+37*g; s0=492*.88/(1133*SP['g6_2']['k'])
    def place(oz,ox,oy): k=1/(Zg-oz); return (CX+((gx_-CX)*1.-F*ox)*k*1.)*S,(760+F*(DG-oy)*k)*S,s0*k*S
    # where the camera has to be so that the eyes come to the middle of the picture
    oz=Z0*(1-1/m); p=SP['g6_2']; hx=lambda i:((EYES[i][0]-p['ax'])*p['k']*s0,(EYES[i][1]-p['h0'])*p['k']*s0); a,b=hx(0),hx(1); q=E(t,17.5,18.6); ex=(a[0]+b[0])/2*(1-q)+a[0]*q; ey=a[1]; aim=E(t,12.6,15.4); fy=960/S/1.*(1-.0); ta=.47+.02*q
    # full aim: eye at the centre; no aim: camera straight ahead
    k=1/(Z0-oz); oxA=((gx_-CX)+ex)/F; oyA=(F*DG+ey-(1512*ta-760)/k)/F; ox=oxA*aim+.0*(1-aim); oy=oyA*aim; c=(ox,oy,oz)
    f=doorview(t,c,0); bl=E(m,1.4,5.)
    walk=1-E(t,12.35,12.7); ph=(t-9.9)*TAU*.95
    x,y,s=place(oz,ox,oy); bob=0.; rt=.014*sin(ph)*walk; w=stepwarp(t,ph,walk) if m<60 else None; L='G2'; dv_=E(m,1.25,2.1)
    TN=np.array((.90,.885,.87))*(1-.10*bl)*((.68+.32*E(t,11.5,13.3)) if Zg<=1. else 1.05)
    def person(f):
        f=shadow(shadow(f,x,y-7*s,66*s,13*s,.62),x,y-3*s,40*s,6*s,.45) if m<4 else f; return draw(f,'G2S' if s*SP['G2']['k']>9 else 'G2',x,y-bob,s,warp=w,rot=rt,tint=TN)
    def soft(f): s_=cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(s_,(0,0),max(.3,9*bl*Q)),(W,H))
    old=lambda f:draw(f,'g6_2',x,y-bob,s,warp=w,rot=rt,tint=TN)
    if Zg>1.: f=person(f); f=old(f); f=doorlayer(f,c)
    else:
        f=doorlayer(f,c); f=soft(f) if bl>.02 else f; hd=[(x/S,(y-420*s)/S)]
    amb=np.array((.62,.60,.60))*(1-.25*bl); f=light(f,amb,[(425,1300,300,260,(.10,.22,.34)),(470,800,300,380,(.16,.12,.06))])
    if Zg<=1.: 
        f0=f.copy() if dv_<1 else None; f=person(f)
        tr=E(t,14.8,17.9); wk=E(t,18.35,19.3); wv=None
        if t>18.3:
            r0=EW*SP['G2']['k']*s*EY.R*.96; wx,wy=x+(EYES[0][0]-p['ax'])*p['k']*s,y-(p['h0']-EYES[0][1])*p['k']*s; wv=(insidelens(t,wx,wy,r0)/255,wk)
        op=.80+.14*E(t,16.4,18.2)-.86*bump(t,16.05,.17)-.20*bump(t,17.55,.10); f=eyes_on(f,x,y-bob,s,t,w,op,tr,world=wv,glow=.0)
        if dv_<1: g_=person(f0.copy()); g_=old(g_); f=over(g_,f,f32([dv_]))
        if m<40: f=light(f,(1.,1.,1.),[]) if 0 else f*np.where(np.ones((1,1,1))>0,1.,1.)
        side=(1-.40*sm((x-gx)/np.maximum(230*s,1),-.15,.75))*(1-.22*bl*sm(np.hypot((gx-W*.5)/W,(gy-H*.46)/W),.42,.95)); rp=E(t,11.5,13.4); f=f*(1+(side*(1-.10*bl)-1)*rp)[...,None]*f32(1+(np.array((1.,.985,.96))-1)*rp)
    return f,(x,y,s,wx if t>18.3 else None,wy if t>18.3 else None)
def insidelens(t,cx,cy,r):
    """The world, curled up inside the iris. When the iris is as large as the screen it is simply the world."""
    wf=inside(t); R0=math.hypot(W,H)*.52; k=max(1.,R0/r); u,v=(gx-cx)/r,(gy-cy)/r; q=np.sqrt(u*u+v*v); far_=E(k,1.,1.7); bend=1+far_*.55*q*q; X=W/2*(1-0)+ (gx-cx)*bend*(k if k<2.2 else 2.2+ (k-2.2)*0)*1.; Y=H/2+(gy-cy)*bend*min(k,2.2)
    if k>2.2: sc=R0*.42/r; X=W/2+(gx-cx)*bend*sc; Y=H/2+(gy-cy)*bend*sc
    s=max(1.,abs(k)); src=wf if s<2 else cv2.GaussianBlur(cv2.resize(wf,None,fx=1/min(s,6),fy=1/min(s,6),interpolation=cv2.INTER_AREA),(0,0),.4); z=src.shape[1]/W; return cv2.remap(src,(X*z).astype(f32),(Y*z).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
# ---------- 7..12. inside
A1,A2=TAU/3,2*TAU/3
YAW=[(18.0,.10),(20.0,.02),(23.2,.06),(25.6,.30),(26.55,1.05),(27.3,A1-.34),(30.2,A1+.02),(32.3,A1+.28),(33.2,A2-1.05),(34.0,A2-.42),(36.4,A2+.10),(37.5,A2+.75),(38.6,A2+3.1),(39.6,A2+7.6),(40.6,A2+13.2),(41.5,A2+16.)]
FOV=[(18.,.46),(19.2,.50),(20.2,.74),(21.4,.90),(24.5,.66),(26.6,.58),(27.6,1.05),(30.6,.62),(32.9,.58),(34.2,.86),(36.6,.62),(39.,.54),(41.5,.50)]
PIT=[(18.,.10),(20.5,.05),(23.,.10),(25.6,.02),(27.2,-.02),(30.,.12),(33.,.05),(36.,.12),(39.,.06),(41.5,.0)]
def view(t):
    y=spline(t,YAW); dy=(spline(t+.05,YAW)-spline(t-.05,YAW))/.1; return View(y,spline(t,PIT)+.02*sin(t*.9),max(-.5,min(.5,-.085*dy))+.05*sin(t*.7),spline(t,FOV))
SPK=Sparks(520,3); SP2=Sparks(260,9,r=(.35,.9),w=(.3,1.2),sz=(.8,2.4))
def sparkcol(a):
    c=np.zeros((len(a),3)); k=np.arange(len(a))%3; p=[((200,250,140),(255,230,200),(120,255,230)),((90,190,255),(150,230,255),(60,120,255)),((255,170,220),(230,140,255),(190,220,255))]
    for j,z in enumerate((0,A1,A2)): w=np.exp(-((((a-z+pi)%TAU)-pi)/.8)**4)[:,None]; c+=w*np.array(p[j])[k]
    return np.clip(c+30,0,255)
DOL=[(q*.16+(.05 if q%2 else 0),2.3+.12*(q%3),q*.41,.95+.14*((q*7)%3)) for q in range(9)]
def dolphins(f,V,t,t0=20.3):
    for i,(da,per,ph,z) in enumerate(DOL):
        u=((t-t0)/per+ph)%1.; n=math.floor((t-t0)/per+ph)
        if t<t0-.4: continue
        a0=-.92+.21*((i*4+n*3)%9)+.0; a=a0+.62*(1-u) if i%3 else a0+.62*(1-u)*1.1; hh=.26+.03*(i%3)-(.62+.16*(i%4)/3)*4*u*(1-u); d=-(.62+.16*(i%4)/3)*4*(1-2*u)/.62; an=math.atan2(-d,1.)
        if u<.03 or u>.97: continue
        P=[]; 
        for q in range(16): v=max(0,u-.26*(1-q/15)); P.append(cyl(a0+.62*(1-v)*(1.1 if i%3==0 else 1),.26+.03*(i%3)-(.62+.16*(i%4)/3)*4*v*(1-v)))
        f=ribbon(f,V,np.array(P),9*z,(235,220,110),.55); r=an*.92; bn=.10*sin(u*TAU*1.6); f=sprite(f,V,'D',a,hh,.150*z,rot=-r if 0 else r,warp=lambda u_,v_:(0*u_,bn*(u_+.1)**2*np.sign(u_+.1)*1.),glow=(60,48,18),al=E(u,.03,.10)*(1-E(u,.90,.97)))
        for sd,ut in((0,u),):                                    # where it left the water, and where it goes back
            for uu in(u,1-u):
                if uu<.20:
                    r=np.random.default_rng(i*97+n+(0 if uu==u else 5)); b=a0+.62*(1.1 if i%3==0 else 1)*(1 if uu==u else 0); k=26; an_=r.uniform(-1.,1.,k); sp=r.uniform(.5,1.5,k); tt=uu*per if uu==u else (.0); 
                    if uu==u: Pq=cyl(b+an_*.24*tt*sp*2,.27-sp*.85*tt+1.5*tt*tt); x,y,z_=V.proj(Pq); x2,y2,_=V.proj(cyl(b+an_*.24*(tt-.03)*sp*2,.27-sp*.85*(tt-.03)+1.5*(tt-.03)**2)); f=streaks(f,(x,y),(x2,y2),z_,np.full(k,3.2),np.tile([255,250,220],(k,1))*(1-uu/.2),.9)
    return f
def whale_(f,V,t):
    u=(t-18.); a=1.10-.285*u; h=.02-.30*sin(min(1.5,u/5.4)*pi*.62)+.03*sin(t*1.1); sz=.80+.062*u; P=np.array([cyl(1.10-.285*(u-2.6*(1-q/23))+.10*sin(q*.8+t*2),h+.05*math.cos(q*.8+t*2)) for q in range(24)]); 
    for k in(0,1): f=ribbon(f,V,P+np.array([0,.03-.09*k,0]),5,((230,235,120),(255,170,190))[k],.5)
    return sprite(f,V,'W',a,h,sz,rot=.05*sin(t*.8)-.05,warp=F1.swim(t,1.15),glow=(46,40,14),al=1-E(t,27.,27.5))
def beams(f,V,t,k):
    """Lamps up in the dark, all turning."""
    l=np.zeros((H//4,W//4,3),f32); yy,xx=gy[::4,::4],gx[::4,::4]
    for i in range(9):
        a=A1-1.15+.29*i; x,y,z=V.proj(cyl(a,-1.02))
        if z<.1: continue
        an=.62*sin(t*(.9+.13*i)+i*1.9)+V.r; dx,dy=xx-x,yy-y; r=dx*sin(an)+dy*cos(an); s=dx*cos(an)-dy*sin(an); w=22*Q+np.maximum(r,0)*.10; b=np.exp(-(s/w)**2)*sm(r,-10,60)*np.exp(-np.maximum(r,0)/(1500*Q)); l+=(b*k)[...,None]*f32(((60,150,255),(200,90,255),(90,220,255),(255,170,80))[i%4])*.30
    d=(xx-W*(.50+.016*sin(t*1.3+2)))/(W*(.035+.13*np.clip(yy/(H*.80),0,1.1))); q_=np.clip(yy/(H*.80),0,1.2); b=np.exp(-np.abs(d)**3)*(1-sm(yy,H*.70,H*.90))*(.75+.25*(1-q_)); l+=(b*k)[...,None]*f32((150,215,255))*.42; l=150*(1-np.exp(-l/150)); dd=((xx-W*.5)/(W*.19))**2+((yy-H*.812)/(H*.034))**2; l+=(np.exp(-dd)*k)[...,None]*f32((150,215,255))*.55
    return f+cv2.resize(l,(W,H))
CF2=[(rng.uniform(-1.3,1.3),rng.uniform(-1.5,1.),rng.uniform(.16,.36),rng.uniform(0,6.3),rng.uniform(3,9),rng.uniform(.010,.022),rng.uniform(.5,1.7),int(rng.integers(0,5))) for _ in range(330)]
def paperrain(f,V,t):
    for a,h0,v,p,w,s,r,c in CF2:
        h=((h0+v*(t-26)+1.5)%2.6)-1.5; x,y,z=V.proj(cyl(A1+a+.05*sin(t*1.6+p),h/1.,1.))
        if z<.15 or x<-40 or x>W+40 or y<-40 or y>H+40: continue
        z_=V.f*s*r; an=t*w*.6+p+V.r; b=abs(cos(t*w+p)); u=np.array([cos(an),sin(an)])*z_; q=np.array([-sin(an),cos(an)])*z_*.6*(.12+b); o=np.array([x,y]); P=np.array([o+u+q,o+u-q,o-u-q,o-u+q])*16; col=[(60,200,255),(110,226,255),(240,240,255),(90,110,255),(230,170,255)][c]; cv2.fillConvexPoly(f,P.astype(np.int32),tuple(float(k*(.55+.6*b)) for k in col),cv2.LINE_AA,4)
    return f
# the train
def rail(s):
    s=np.asarray(s,float); r=np.where(s>-.1,1.02+.62*np.maximum(s+.1,0)**1.25,1.02-.16*np.minimum(-s-.1,1.)); h=np.where(s>0,.15+.07*s-.05*np.sin(s*2.4),.15-.42*np.maximum(-s,0)**1.6); return cyl(A2+s,h,1.)*r[...,None]
def quad(f,V,P,tex,sh=1.,cull=True):
    x,y,z=V.proj(np.array(P))
    if z.min()<.14: return f
    q=np.stack([x,y],1).astype(f32); x0,y0=np.maximum(q.min(0)-2,0).astype(int); x1,y1=np.minimum(q.max(0)+2,(W,H)).astype(int)
    if x1-x0<2 or y1-y0<2: return f
    h,w=tex.shape[:2]; k=min(1.,max(.08,1.4*max(np.linalg.norm(q[1]-q[0]),np.linalg.norm(q[2]-q[3]))/w))
    if k<.75: tex=cv2.resize(tex,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); h,w=tex.shape[:2]
    M=cv2.getPerspectiveTransform(f32([(0,0),(w,0),(w,h),(0,h)]),q-f32((x0,y0))); c=cv2.warpPerspective(fl(tex),M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillConvexPoly(m,np.int32((q-f32((x0,y0)))*16),255,cv2.LINE_AA,4); m=fl(m)[...,None]/255; r=f[y0:y1,x0:x1]; f[y0:y1,x0:x1]=r*(1-m)+c*sh*m; return f
ROOF=np.full((40,200,3),(74,40,58),np.uint8); ROOF[:8]=(150,96,120); ROOF[::10]=(40,20,34)
def train2(f,V,t):
    hd=1.35-.60*(t-33.4) if t<35.4 else 1.35-.60*2.-.70*(t-35.4)-.14*(t-35.4)**2; ss=np.linspace(-1.5,2.6,150); fa=1-E(t,38.0,38.5)
    for k in(-1,1): P=np.array([rail(s)+np.array([0,.036,0])+k*.085*cyl(A2+s,0) for s in ss]); f=ribbon(f,V,P,4.2,(255,200,226),.32*fa,tail=False)
    l=np.zeros((H//2,W//2,3),np.uint8); tie=[rail(s)+np.array([0,.040,0]) for s in np.linspace(-1.5,2.6,210)]; A=np.array([p*(1-.12) for p in tie]); Z=np.array([p*(1+.12) for p in tie]); xa,ya,za=V.proj(A); xb,yb,zb=V.proj(Z)
    for i in range(len(tie)):
        if min(za[i],zb[i])>.2 and -200<xa[i]<W+200 and -200<ya[i]<H+200: cv2.line(l,(int(xa[i]*8),int(ya[i]*8)),(int(xb[i]*8),int(yb[i]*8)),(190,110,160),max(1,int(5/za[i]*Q)),cv2.LINE_AA,4)
    f=f+cv2.resize(fl(l),(W,H))*.8*fa; L=.66; hgt=.36; hw=.10; cars=[]
    for i in range(6): s0=hd+.05+i*(L+.03); cars.append((s0,s0+L))
    for s0,s1 in sorted(cars,key=lambda c:-c[0]):
        a,b=rail(s0),rail(s1); up=np.array([0,-hgt,0]); ra,rb=cyl(A2+s0,0),cyl(A2+s1,0); ia,ib=a-ra*hw,b-rb*hw; oa,ob=a+ra*hw,b+rb*hw; f=quad(f,V,[oa+up*1.08,ob+up*1.08,ib+up,ia+up],ROOF); f=quad(f,V,[ia+up,ib+up,ib,ia],CARC,1.05)
        for q in(.18,.82): p=ia+(ib-ia)*q+np.array([0,.010,0]); x,y,z=V.proj(p); 
        x,y,z=V.proj((ia+ib)/2+up*.55)
        if z>.15: f=lampglow(f,float(x),float(y),V.f*.13/z,.30*(1-E(t,38,38.4)),(70,150,255))
    p=rail(hd); az=A2+hd; x,y,z=V.proj(p-cyl(az,0)*hw*1.0)
    if z>.15 and -.5*W<x<1.5*W:
        P=[]; 
        r_=float(np.hypot(p[0],p[2])); sz=.548/r_; h_=float(p[1])/r_-.200/r_; f=sprite(f,V,'T',az-.004,h_,sz,glow=(18,30,60),al=1.)
        x,y,z=V.proj(cyl(az-.004,h_-.192/r_)); f=lampglow(f,float(x),float(y),V.f*.10/r_,1.7*(1-E(t,36.7,37.3)),(130,205,255)); sm_=[]
        for q in range(16): b=(t*1.9+q/16)%1.; pp=rail(hd+b*1.1)+np.array([0,-.42-.34*b,0]); xx_,yy_,zz=V.proj(pp); f=lampglow(f,float(xx_),float(yy_),V.f*(.05+.16*b)/max(zz,.2),.36*(1-b)*(zz>.2),(210,160,200)) if zz>.2 else f
    return f,hd
GOLDY=(60,190,255)
def herself(f,V,t,hd=None):
    """She stays in front of us, and everything else turns."""
    def one(f,n,x,y,s,rot,al,flip=1,w=None):
        s*=S; hh=SP[n]['h0']*SP[n]['k']*s; m=draw_small(n,x*W/8,y*H/8,s/8,rot,flip,w); g=cv2.GaussianBlur(m,(0,0),4*Q)*1.3+cv2.GaussianBlur(m,(0,0),16*Q)*2.6; f=f*(1-.30*np.clip(cv2.resize(cv2.GaussianBlur(m,(0,0),26*Q)*5,(W,H)),0,1)*al)[...,None]+cv2.resize(g,(W,H))[...,None]*f32((40,120,165))*al*.72; return draw(f,n,x*W,y*H,s,rot=rot,al=al,flip=flip,warp=w)
    def drift(k): return .016*sin(t*1.3+k),.012*sin(t*1.7+k)
    fw=lambda q:(lambda u,v:(.020*sin(t*3.1+q)*(v-.4)**2*2+.014*np.sin(v*9-t*6)*np.exp(-((v-.30)/.12)**2),.010*np.sin(u*11+t*5.5)*np.exp(-((v-.33)/.12)**2)))
    trail=lambda x,y,r,k:None
    if 20.2<t<27.2:
        a=E(t,20.55,21.1); d=drift(0); q=E(t,21.0,23.6); lift=E(t,20.6,24.); out=E(t,26.35,27.0); x=.30+.16*q+d[0]+.0; y=.99-.10*lift+d[1]; b=E(t,22.45,22.8); y+=-.28+.30*(1-E(t,22.4,23.4))
        f=trailing(f,t,x,y-.08,0) if b>0 else f
        if b>0: f=one(f,'g6_0',x-.02+.05*sin(t*.8),y-.03,.25-.07*E(t,23.4,26),-.34+.10*sin(t*1.2),b*(1-out),1,fw(1))
        if t<23.: f=arm(f,t)
    if 26.4<t<33.8:
        a=E(t,26.5,27.1); out=E(t,33.0,33.6); d=drift(2); x=.50+d[0]; y=.80+d[1]*.6-.02*sin(pi*(t-27)*.6); ro=.22*sin((t-27)*1.88); f=trailing(f,t,x,y-.09,1)
        for (q0,q1,n,fp) in((26.,28.45,'g12_1',1),(28.45,29.9,'g12_1',-1),(29.9,31.3,'girl_1',1),(31.3,34.,'g12_1',1)):
            w=E(t,q0-.06,q0+.12)*(1-E(t,q1-.02,q1+.12)) if q0>26 else 1-E(t,q1-.02,q1+.12)
            if w>0: j=bump(t,q0,.3)+bump(t,q1,.3); f=one(f,n,x,y-.014*j,.265,ro,w*a*(1-out),fp,fw(2))
    if 33.2<t<37.6:
        a=E(t,33.25,33.8); out=E(t,36.95,37.35); g=E(t,35.15,35.4); d=drift(4); x=.40+d[0]; y=.80+d[1]*.6-.07*E(t,33.4,36.4); f=trailing(f,t,x,y-.09,2); sc=.235-.045*E(t,34,36.6)
        for n,w in(('g20_0',1-E(t,35.30,35.48)),('girl_3',E(t,35.24,35.40))):
            if w>0: f=one(f,n,x,y-.012*bump(t,35.35,.3),sc,.10*sin(t*1.1)-.05,a*(1-out)*w,1,F1.wavewarp(t) if n=='girl_3' else fw(3))
    if t>=37.0:
        a=E(t,37.0,37.8); d=drift(5); sc=.27-.15*E(t,38.6,40.6); y=.70-.08*E(t,38.8,40.6); f=trailing(f,t,.5+d[0],y-.08,2); f=one(f,'girl_1',.5+d[0],y+d[1],sc,.35*sin((t-37)*1.5),a,1,fw(5))
    return f
def trailing(f,t,x,y,k):
    """The yellow of her dress, still in the air behind her."""
    l=np.zeros((H//2,W//2,3),np.uint8); c=((70,205,255),(90,190,255),(150,190,255))[k]
    for j in range(5):
        P=[(x+(.02+.30*q)*cos(q*5.2+t*2.1+j*1.26)*(.55+.45*q)*.75,y+.07*sin(q*4.4+t*1.8+j*1.7)*q*2+.24*q*q) for q in np.linspace(0,1,34)]
        for a in range(33): z=(1-a/33)**1.4; cv2.line(l,(int(P[a][0]*W*8),int(P[a][1]*H*8)),(int(P[a+1][0]*W*8),int(P[a+1][1]*H*8)),tuple(float(v*z) for v in c),max(1,int(3.2*z*Q)),cv2.LINE_AA,4)
    l=fl(l); g=cv2.GaussianBlur(cv2.resize(l,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),4*Q)*2.2; return f+cv2.resize(l,(W,H))*.55+cv2.resize(g,(W,H))*.8
def arm(f,t):
    if 'ARM' not in SP: return f
    a=E(t,20.75,21.6); b=E(t,22.25,22.9)
    if a*(1-b)<=0: return f
    s=3.6*S*(1+.04*sin(t*1.3)); x=W*(.64+.02*sin(t*1.7)); y=H*(1.46-.27*a-.04*E(t,21.6,22.3)+.42*b); f=draw(f,'ARM',x,y,s,rot=-.52+.05*sin(t*2.)+.06*a,tint=(.94,.95,.95)); hx,hy=W*.415,H*.565
    for i in range(14): q=(t*.8+i/14)%1.; an=i*2.4; f=lampglow(f,x-W*.17+cos(an)*W*.17*q,y-H*.55+sin(an)*H*.07*q-H*.05*q,(3+5*(1-q))*S,1.1*(1-q)*a*(1-b),(180,240,255))
    return f
def inside(t):
    V=view(t); fl_=.8*bump(t,20.25,.35); f=backdrop(V,t,fl_); y=V.y%TAU; near=lambda z:abs(((y-z+pi)%TAU)-pi)<1.75
    if near(0.) : f=whale_(f,V,t) if t<30 or t>37 else f; f=dolphins(f,V,t)
    if near(A1): f=beams(f,V,t,E(t,26.4,27.4)); f=paperrain(f,V,t)
    hd=None
    if near(A2): f,hd=train2(f,V,t) if 33.2<t<38.2 else (f,None)
    V0=view(t-1/52); k=t+0.; 
    for q,kk in((SPK,.85),(SP2,1.)): p=q.pos(t,t*1.3); x,y_,z=V.proj(p); xo,yo,_=V0.proj(q.pos(t-1/52,(t-1/52)*1.3)); lim=np.hypot(x-xo,y_-yo)<W*1.2; f=streaks(f,(np.where(lim,x,-999),y_),(np.where(lim,xo,-999),yo),z,q.z*1.05,sparkcol(np.arctan2(p[:,0],p[:,2])),kk)
    dy=(spline(t+.02,YAW)-spline(t-.02,YAW))/.04; px=int(abs(dy)*V.f/24*.42)
    if px>6: px=min(px,int(W*.55)); g=cv2.resize(f,(W//2,H//2),interpolation=cv2.INTER_AREA); M=cv2.getRotationMatrix2D((W/4,H/4),math.degrees(V.r),1); g=cv2.warpAffine(g,M,(W//2,H//2),borderMode=cv2.BORDER_REFLECT); g=cv2.blur(g,(px//2|1,1)); g=cv2.warpAffine(g,M,(W//2,H//2),flags=cv2.WARP_INVERSE_MAP|cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); w=E(px,6,26); f=over(f,cv2.resize(g,(W,H)),f32([w]))
    f=herself(f,V,t,hd); wh=.52*bump(t,40.02,.55)
    if wh>0: d=np.hypot(gx-W/2,gy-H*.55)/W; f=f+(np.exp(-(d/(.12+1.1*wh))**2)*wh*330)[...,None]*f32((.86,.96,1.))
    return f
def shine(f,t):
    """The light in the ring is its own: deep blacks, colours that burn."""
    s=cv2.resize(np.clip(f,0,420),(W//4,H//4),interpolation=cv2.INTER_AREA); b=np.maximum(s-150,0); f=f*1.04-5+cv2.resize(cv2.GaussianBlur(b,(0,0),8*Q)*.40+cv2.GaussianBlur(b,(0,0),34*Q)*.46,(W,H)); l=f.mean(2,keepdims=True); f=l+(f-l)*1.14; f=f*(.30+.70*VIG); f=np.where(f>190,190+65*(1-np.exp(-(f-190)/65)),f); g=np.random.default_rng(int(t*24)).normal(0,2.2,(H//2,W//2)).astype(f32); return np.clip(f+cv2.resize(g,(W,H))[...,None],0,255).astype(np.uint8)
def slab(f,t,a,b):
    """The dark edge of a door goes past the lens."""
    u=(t-a)/(b-a)
    if not 0<u<1: return f
    x=W*(1.5-2.6*u); m=sm(gx,x-W*.10,x)*(1-sm(gx,x+W*1.0,x+W*1.12)); return (f*(1-m[...,None])+10*m[...,None]).astype(np.uint8)
def shot(t):
    t=t%(16*B)
    if t<3.1: return F1.shot(t)
    if t<10.02:
        c=rcam(t); f=room(t,c,0,girl_room,dof=5.*E(c[2],.16,.44)); f=finish(f,t); f=words(f,'Dad, look!',.33,.225,172,GOLD,t,1.05,3.62)
        if t>4.0: f=words(f,'Mm...',.27,.175,150,CREAM,t,4.0,6.95,9); f=words(f,'in a minute',.56,.255,184,CREAM,t,4.85,6.95,14)
        return slab(f,t,9.6,10.42)
    if t<20.62:
        f,(x,y,s,wx,wy)=doorshot(t)
        if t>19.6: k=E(t,19.75,20.55); a=finish(f,t); b=shine(f,t); f=np.clip(a*(1-k)+b*k,0,255).astype(np.uint8)
        else: f=finish(f,t)
        return shake(slab(f,t,9.6,10.42),t,.5*bump(t,20.05,.35))
    if t<40.45: return shake(shine(inside(t),t),t,.8*max(0,1-(t-20.62)/.5)*E(t,20.6,20.62)+.12*E(t,38.6,39.6))
    if t<43.5: return leave(t)
    return last(t)
def leave(t):
    """Out again: the light shrinks to a point in her eye, the eye closes, and the doorway is empty."""
    if t<42.05:
        u=E(t,40.45,41.25); m=math.exp(7.2-3.35*u); e=9.0*m*Q/ (1.) ; s=m*S*.44; p=SP['G2']; w=None; k=p['k']*s; cx,cy=W*.5,H*.49; x=cx-(EYES[0][0]-p['ax'])*k; y=cy+(p['h0']-EYES[0][1])*k; f=np.full((H,W,3),10,f32); f=draw(f,'G2S' if k>9 else 'G2',x,y,s); r0=EW*k*EY.R*.96; wf=insidelens(t,cx,cy,r0)/255; dr=E(t,40.7,41.45); lw=wf.mean(2,keepdims=True); wf=lw+(wf-lw)*(1-.55*dr); op=.94*(1-E(t,41.34,41.56)); wk=1.; f=eyes_on(f,x,y,s,t,None,op,1.,world=(wf,wk)); side=(.86-.36*sm((x-gx)/np.maximum(230*s,1),-.15,.75))*(1-.30*sm(np.hypot((gx-W*.5)/W,(gy-H*.46)/W),.42,.95)); f=f*side[...,None]
        q=E(t,41.44,41.98)                                              # and now it falls
        if q>0: tx,ty=cx-EW*k*.34*1.,cy+EW*k*(.42+2.3*q*q); r=EW*k*.165*E(t,41.44,41.58)+.01; d=np.sqrt(((gx-tx)/r)**2+((gy-ty)/(r*(1.25+.5*q)))**2); a=1-sm(d,.85,1.); e_=((gx-tx)/r*.5+(gy-ty)/r)/1.6; cw=np.dstack([np.interp(e_,(-1,-.3,.3,1),c) for c in((255,235,190,255),(250,170,70,150),(170,50,120,255))]).astype(f32); lk=np.exp(-(np.maximum(d-1,0)*1.1)**2)*(1-a); f=f*(1-a[...,None]*.94)+cw*a[...,None]*1.12+(lk*.22)[...,None]*f32((255,170,90))+(a*8+np.exp(-((gx-tx+r*.3)/(r*.25))**2-((gy-ty+r*.4)/(r*.3))**2)*200)[...,None]; tr=np.exp(-((gx-tx)/(r*.55))**2)*sm(gy,cy+EW*k*.38,cy+EW*k*.44)*(1-sm(gy,ty-r,ty)); f=f*(1-.10*tr[...,None])+tr[...,None]*16
        k_=E(t,40.5,40.95); f=np.clip(finish(f,t)*k_+shine(f,t)*(1-k_),0,255).astype(np.uint8); return (f*(1-E(t,41.76,42.05))).astype(np.uint8)
    # the doorway without her
    u=t-42.05; g=min(1.,E(t,42.12,43.42)); oz=.02+.875*g**1.15; c=(-.0052*g,.111*g,oz); f=doorview(t,c,1); f=doorlayer(f,c); f=light(f,np.array((.62,.60,.60))*(1-g)+1.05*g,[(425,1300,300,260,np.array((.10,.22,.34))*(1-g)),(470,800,300,380,np.array((.16,.12,.06))*(1-g))]); r=np.random.default_rng(31)
    for j in range(26):                                               # the last of the colours, going out one by one
        a=r.uniform(0,6.3); q=u*r.uniform(.28,.6); k=E(u,0,.1)*(1-E(u,.25+.9*r.random(),.95+.75*r.random()+.2)); x=W*(.44+.13*r.normal()+.05*sin(u*3+a)); y=H*(.82-.30*q-.10*r.random()); col=((70,205,255),(230,220,90),(235,120,215))[j%3]
        if k>0: f=lampglow(f,x,y,r.uniform(2.2,5.5)*S,1.2*k,col)
    f=finish(f,t)*E(t,42.05,42.25); return np.clip(f,0,255).astype(np.uint8) if t<43.3 else over(fl(f),fl(last(t)),f32([E(t,43.3,43.5)])).astype(np.uint8)
def last(t):
    F1.QUIET=True; r=F1.shot(max(30.02,seam(t))); F1.QUIET=False; return r
def picture(i): return shot((i%N)/FPS)
if __name__=='__main__': F1.picture=picture; F1.shot_=F1.shot; import runpy
def main():
    import subprocess,time
    if sys.argv[1]=='--render':
        a,b=int(sys.argv[2]),int(sys.argv[3]); o=sys.argv[4]; p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','20' if Q<1 else '15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','12288',o+'.tmp.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(cv2.cvtColor(picture(i),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename(o+'.tmp.mp4',o)
    else:
        T=[float(x) for x in sys.argv[1].split(',')]; t0=time.time(); P=[shot(x) for x in T]; print((time.time()-t0)/len(T),'s a frame'); n=int(os.environ.get('COLS',6)); h=int(os.environ.get('HT',760)); P=[cv2.resize(p,(h*9//16,h),interpolation=cv2.INTER_AREA) for p in P]; [cv2.putText(p,f'{x:.2f}',(6,h-8),0,.5,(90,90,255),1,cv2.LINE_AA) for p,x in zip(P,T)]
        while len(P)%n: P.append(P[0]*0)
        cv2.imwrite('/tmp/fs.jpg',np.vstack([np.hstack(P[i:i+n]) for i in range(0,len(P),n)]),[1,90])
if __name__=='__main__': main()
