"""DAD, LOOK. One room, one chair, one camera that never cuts. Pictures in img/, everything that moves is here.
python film.py t1,t2,...   test sheet      python film.py --render A B out.mp4   frames A..B"""
import sys,os,math,subprocess,numpy as np,cv2; cv2.setNumThreads(1)
from ink import say,HAND,GOLD,CREAM
f32=np.float32; FPS=24; BAR=10/3; at=lambda b,q=0.:(b-1)*BAR+q*BAR/4
Q=float(os.environ.get('Q',1)); W,H=int(1080*Q)//2*2,int(1920*Q)//2*2; S=W/850; F=1100.; CX,CY=425.,700.; HF=380/F
E=lambda t,a,b:(lambda v:v*v*(3-2*v))(min(1.,max(0.,(t-a)/(b-a)))); sm=lambda x,a,b:(lambda v:v*v*(3-2*v))(np.clip((x-a)/(b-a),0,1)); sin,cos,pi=math.sin,math.cos,math.pi
bump=lambda t,c,w:max(0.,1-((t-c)/w)**2)**2
def spline(t,K):
    """Goes through every point without ever stopping short: monotone cubic."""
    x=[k[0] for k in K]; y=[k[1] for k in K]; n=len(x); d=[(y[i+1]-y[i])/(x[i+1]-x[i]) for i in range(n-1)]; m=[0.]+[0. if d[i-1]*d[i]<=0 else 2*d[i-1]*d[i]/(d[i-1]+d[i]) for i in range(1,n-1)]+[0.]
    t=min(max(t,x[0]),x[-1]); i=max(0,min(n-2,int(np.searchsorted(x,t,'right'))-1)); h=x[i+1]-x[i]; u=(t-x[i])/h
    return (2*u**3-3*u*u+1)*y[i]+(u**3-2*u*u+u)*h*m[i]+(-2*u**3+3*u*u)*y[i+1]+(u**3-u*u)*h*m[i+1]
def cam(t):
    oz=spline(t,[(0,.075),(3.1,.115),(5.2,.012),(9.,.05),(12.8,.13),(15.2,.012),(19.6,.10),(22.9,.13),(25.6,.02),(29.6,.05),(33.4,.155),(36.4,.13),(40,.075)])
    ox=spline(t,[(0,.010),(3.1,.0),(6.,-.006),(9.,.008),(13,.0),(16.5,-.007),(20,.004),(24,-.006),(29.5,.0),(32.2,.012),(34.6,.010),(37.5,.002),(40,.010)]); oy=spline(t,[(0,0),(5,-.010),(13,0),(32.4,-.012),(36,.0),(40,0)]); return ox,oy,oz
def scr(x,y,Z,c): return ((CX+F*((x-CX)/F*Z-c[0])/(Z-c[2]))*S,(CY+F*((y-CY)/F*Z-c[1])/(Z-c[2]))*S,Z/(Z-c[2])*S)
def ground(x,y,c): return scr(x,y,HF*F/(y-CY),c)
# ---------- pictures
def big(n,k): i=cv2.imread(f'img/{n}.png',-1); i=np.zeros((1512,2688,4 if n=='frame' else 3),np.uint8) if i is None else i; i=cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_LANCZOS4) if k!=1 else i; return i
room=big('room',2); room=np.clip(room*1.35-cv2.GaussianBlur(room,(0,0),2.2)*.35,0,255).astype(np.uint8); hall=big('hall',1); rail=big('rail',1); water=big('water',1); frame=big('frame',1)
gy,gx=np.mgrid[0:H,0:W].astype(f32); bx,by=gx/S,gy/S
rng=np.random.default_rng(5)
def noise(h,w,s,k): r=np.random.default_rng(s); o=0; [o:=o+cv2.resize(r.random((max(2,h//q),max(2,w//q))).astype(f32),(w,h),interpolation=cv2.INTER_CUBIC)*q for q in k]; o=(o-o.min())/(o.max()-o.min()); return np.argsort(np.argsort(o[::4,::4].ravel())).reshape(o[::4,::4].shape).astype(f32)/o[::4,::4].size
INKN=cv2.resize(noise(1512,850,3,(8,20,60,160)),(850,1512))
def poly(P): m=np.zeros((1512*2,1700),np.uint8); [cv2.fillPoly(m,[np.int32(np.array(p)*2)],255,cv2.LINE_AA) for p in P]; return cv2.GaussianBlur(m,(0,0),1.)
CLOCK=[(-5,498),(10,500),(18,524),(45,524),(70,566),(71,582),(54,588),(63,712),(63,720),(46,738),(50,985),(63,1005),(72,1100),(72,1142),(-5,1146)]
SHELF=[(860,495),(836,508),(832,540),(842,556),(796,580),(796,590),(807,602),(803,1118),(855,1145)]
LAMP=[[(705,697),(778,697),(781,740),(806,790),(804,803),(686,803),(688,790),(704,745)],[(735,800),(757,800),(761,850),(755,885),(753,1062),(780,1088),(790,1106),(770,1119),(724,1119),(706,1106),(716,1088),(740,1062),(739,885),(734,850)]]
FURN=poly([CLOCK,SHELF]+LAMP); WALL=poly([[(-5,-5),(855,-5),(855,1080),(831,1080),(18,1080),(-5,1096)]]); BACK=poly([[(19,258),(831,258),(831,1079),(19,1079)]])
def box(c):
    """Where in the room picture does every point of the screen look, once the camera has moved."""
    dx,dy=(bx-CX)/F,(by-CY)/F; ox,oy,oz=c; t=np.full_like(bx,1-oz)
    for a,b,lim in((dy,HF-oy,1),(dy,-(445/F)-oy,-1),(dx,.370-ox,1),(dx,-.370-ox,-1)):
        with np.errstate(divide='ignore',invalid='ignore'): v=np.where(a*lim>1e-6,b/a,9.)
        t=np.minimum(t,v.astype(f32))
    Z=oz+t; return CX+F*(ox+dx*t)/Z,CY+F*(oy+dy*t)/Z
def pick(i,x,y,k=1.,cx=0.,cy=0.,b=cv2.BORDER_REFLECT): return cv2.remap(i,((x+cx)*k).astype(f32),((y+cy)*k).astype(f32),cv2.INTER_LINEAR,borderMode=b)
def far(c,Z): return CX+(bx-CX)*(Z-c[2])/Z+F*c[0]/Z,CY+(by-CY)*(Z-c[2])/Z+F*c[1]/Z
def over(a,b,m): m=(m[...,None] if m.ndim==2 else m); return a+(b-a)*m
fl=lambda i:i.astype(f32)
# ---------- people
SP={}
KH=dict(g6=560/1133,g12=655/1177,g20=835/1178,dad=725/1061)
def load(n,k,gold=True):
    i=cv2.imread(f'img/{n}.png',-1); r=KH[k]*S*1.35 if k in KH else 1.; r=min(1.,r); a=fl(i); a[...,:3]*=a[...,3:]/255; h0,w0=i.shape[:2]
    if gold: m=((fl(i[...,2])-fl(i[...,0]))>90)&(i[...,3]>200); ax=np.where(m)[1].mean()
    else: ax=w0/2
    if r<1: a=cv2.resize(a,None,fx=r,fy=r,interpolation=cv2.INTER_AREA)
    return dict(i=a,r=r,h0=h0,w0=w0,ax=float(ax),k=KH.get(k,1.))
for n,k in(('g6_0','g6'),('g6_1','g6'),('g6_2','g6'),('g6_3','g6'),('g12_0','g12'),('g12_1','g12'),('g12_2','g12'),('g12_3','g12'),('girl_1','g12'),('g20_0','g20'),('g20_1','g20'),('g20_2','g20'),('girl_3','g20')): SP[n]=load(n,k)
for n in('dad_0','dad_1','dad_2','dad_3'): SP[n]=load(n,'dad',False)
SP['g6_1']['k']*=1.13; SP['girl_1']['k']*=1.10; SP['whale']=load('big_0','',False); SP['train']=load('big_1','',False)
def draw(f,n,x,y,s,rot=0.,sx=1.,sy=1.,warp=None,al=1.,flip=1,cut=None,tint=None,soft=0):
    """Feet at x,y on the screen; s: screen pixels for one base pixel."""
    p=SP[n]; h=p['h0']*p['k']*s; w=p['w0']*p['k']*s; R=max(h*sy,w*sx)*.62+h*.06; cxs,cys=x-sin(rot)*h/2*-1,y-h*sy/2
    x0,x1,y0,y1=max(0,int(cxs-R)),min(W,int(cxs+R)+1),max(0,int(cys-R)),min(H,int(cys+R)+1)
    if x1<=x0 or y1<=y0 or al<=.003: return f
    X,Y=gx[y0:y1,x0:x1]-x,y-gy[y0:y1,x0:x1]; c,q=cos(rot),sin(rot); u=(X*c-Y*q)/(h*sx)*flip; v=(X*q+Y*c)/(h*sy)
    if warp: du,dv=warp(u,v); u=u-du; v=v-dv
    r=p['r']; im=p['i']; q_=r/max(p['k']*s,1e-6)
    if q_>1.7:                                            # small on the screen: use a smaller copy, or the pen lines turn to sand
        n=min(4,int(round(math.log2(q_/1.05)))); mp=p.setdefault('mip',{})
        if n not in mp: mp[n]=cv2.resize(im,None,fx=.5**n,fy=.5**n,interpolation=cv2.INTER_AREA)
        im=mp[n]; r=r*im.shape[0]/p['i'].shape[0]
    mx=(p['ax']+u*p['h0'])*r; my=(1-v)*p['h0']*r; o=cv2.remap(im,(mx-.5*(1-r/p['r'])).astype(f32),my.astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    if cut is not None: o=o*cut(u,v,o)[...,None]
    if soft: o=cv2.blur(o,(soft,1))
    if tint is not None: o[...,:3]*=f32(tint)
    a=o[...,3:]/255*al; f[y0:y1,x0:x1]=f[y0:y1,x0:x1]*(1-a)+o[...,:3]*al; return f
def shadow(f,x,y,rx,ry,k=.5):
    x0,x1,y0,y1=max(0,int(x-2*rx)),min(W,int(x+2*rx)),max(0,int(y-2.4*ry)),min(H,int(y+2.4*ry))
    if x1>x0 and y1>y0: d=((gx[y0:y1,x0:x1]-x)/rx)**2+((gy[y0:y1,x0:x1]-y)/ry)**2; f[y0:y1,x0:x1]*=(1-k*np.exp(-d*1.4))[...,None]
    return f
def dadwarp(t,nod=0.):
    br=sin(2*pi*t/3.6); a=.030*sin(2*pi*t/6.7+.6)+nod*.03; th=.0022*max(0,sin(2*pi*t*1.1))**4
    def g(u,v):
        hd=sm(v,.755,.80)*(1-sm(np.abs(u),.075,.115)); ch=sm(v,.40,.55)*(1-sm(v,.80,.86))*(1-sm(np.abs(u),.20,.25)); hn=np.exp(-((u/.05)**2+((v-.625)/.03)**2)); return a*(v-.77)*hd+ch*u*.012*br,-a*u*hd+ch*.0035*br-.005*nod*hd+hn*th
    return g
def dad(f,t,c,k=None):
    x,y,s=ground(566,1332,c); f=shadow(f,x,y-14*s,215*s,38*s,.62); L=[(0,'dad_0'),(at(4)-.1,'dad_1'),(at(7)-.35,'dad_2'),(31.45,'dad_3'),(33.45,'dad_2')]
    for i,(q,n) in enumerate(L):
        a=1. if i==0 else E(t,q,q+.30)
        if i+1<len(L) and t>L[i+1][0]+.45: continue
        if a>0: f=draw(f,n,x+(.5*s if n=='dad_3' else 0),y,s,warp=dadwarp(t,.8*bump(t,2.6,.5)+.8*bump(t,12.6,.5)),al=a,tint=(.72,.74,.76))
    return f
def girlwarp(t,sk=1.,wv=0.):
    a,b,c=.007*sin(2.1*t),.010*sk*sin(4.3*t),.004*sin(1.7*t+1)
    def g(u,v): kn=np.exp(-((v-.33)/.09)**2); hr=sm(v,.78,.9); return a*v*v+b*kn*(.4+np.abs(u)*3)+c*hr*(v-.78)*5,.003*sin(2*pi*t/2.9)*sm(v,.4,.6)*(1-sm(v,.8,.9))+0*u
    return g
def wavewarp(t):
    g=girlwarp(t); an=.16*sin(2*pi*1.6*t)
    def h(u,v): du,dv=g(u,v); m=sm(-u,.115,.15)*sm(v,.60,.70); return du+an*(v-.66)*m,dv-an*(u+.13)*m
    return h
def poses(f,t,L,x,y,s,**k):
    """Each change of pose is a small hop, and the new one is already there when the feet land."""
    for i,(q,n) in enumerate(L):
        n,fp=(n[1:],-1) if n[0]=='-' else (n,1); nx=L[i+1][0] if i+1<len(L) else 1e9
        if t<q-.05 or t>nx+.13: continue
        a=1. if i==0 else E(t,q-.05,q+.09); a*=1-E(t,nx+.02,nx+.13); j=max([bump(t,z,.24) for z,_ in L[1:]]+[0]); sq=max([bump(t,z+.24,.16) for z,_ in L[1:]]+[0])
        f=draw(f,n,x,y-26*s*j,s,sx=1+.030*sq,sy=1-.030*sq+.02*j,al=a,flip=fp,warp=k.get('warp') or girlwarp(t),rot=k.get('rot',0),tint=k.get('tint'))
    return f
# ---------- weather
def seaplate(t,c,Z=5.):
    x,y=far(c,Z); hz=735*.92; d=np.clip((y-(hz-30))/300,0,1.6); yy=y; x=x+d*(9*np.sin(y*.030-t*2.3)+5*np.sin(x*.012+t*1.7)); y=y+d*(10*np.sin(x*.014+t*1.9)+4*np.sin(x*.037-t*2.6))
    k=1-np.clip((yy-(hz-120))/60,0,1); x=x+k*(12*np.sin(yy*.006+t*.35)+t*5-20); y=y+k*7*np.sin(x*.009-t*.5); i=cv2.remap(water,((x-CX)/.92+1000).astype(f32),(y/.92).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); return fl(i)
def rain(f,t,k,m=None):
    if k<=0: return f
    r=np.random.default_rng(9); l=np.zeros((H//2,W//2),np.uint8)
    for i in range(230): z=r.uniform(.4,1.); v=r.uniform(1500,2300)*z; L=r.uniform(26,60)*z*S/2; x=(r.uniform(-.2,1.3)*W/2-t*v*.16*S/2)%(W*.75)-W*.1; y=(r.uniform(0,1)*H/2+t*v*S/2)%(H*.6)-H*.04; cv2.line(l,(int(x*8),int(y*8)),(int((x-L*.16)*8),int((y+L)*8)),int(120*z),1,cv2.LINE_AA,3)
    l=fl(cv2.resize(l,(W,H)))/255*k; l=l*m if m is not None else l; return f+l[...,None]*(215-f)*.55
def motes(f,t,n,s,k=.5,up=8):
    r=np.random.default_rng(s); l=np.zeros((H//2,W//2),np.uint8)
    for i in range(n): z=r.uniform(.4,1.6); x=(r.uniform(0,850)+14*sin(t*r.uniform(.3,.8)+i)+t*r.uniform(-6,9)*z)%850; y=(r.uniform(0,1512)-t*up*z*r.uniform(.5,1.3))%1512; cv2.circle(l,(int(x*S/2*8),int(y*S/2*8)),int(z*1.1*S/2*8),int(150+90*sin(t*1.3+i)),-1,cv2.LINE_AA,3)
    return f+fl(cv2.resize(cv2.GaussianBlur(l,(0,0),.8),(W,H)))[...,None]/255*k*f32((190,225,240))
CF=[(rng.uniform(-60,910),rng.uniform(-1500,-20),rng.uniform(150,330),rng.uniform(0,6.3),rng.uniform(3,9),rng.uniform(5,12),rng.uniform(.55,1.7),rng.integers(0,5)) for _ in range(210)]
def confetti(f,t,near):
    for x,y,v,p,w,s,z,c in CF:
        if (z>1.15)!=near: continue
        yy=y+v*t*z*1.05; xx=x+26*sin(t*1.7+p)*z
        if yy<-20 or yy>1540: continue
        a=t*w*.6+p; b=abs(cos(t*w+p)); u=np.array([cos(a),sin(a)])*s*z; q=np.array([-sin(a),cos(a)])*s*z*.55*(.15+b); P=np.array([[xx,yy]+u+q,[xx,yy]+u-q,[xx,yy]-u-q,[xx,yy]-u+q])*S*16; col=[(40,196,248),(60,210,250),(200,222,232),(30,160,225),(150,175,190)][c]; col=tuple(int(k*(.62+.38*b)) for k in col); cv2.fillConvexPoly(f,P.astype(np.int32),col,cv2.LINE_AA,4); cv2.polylines(f,[P.astype(np.int32)],True,(18,22,26),1,cv2.LINE_AA,4)
    return f
# ---------- the wall that flies away
sx,sy=rng.uniform(0,850,90),rng.uniform(-10,1080,90); _gy,_gx=np.mgrid[0:1080,0:850].astype(f32); _n=(INKN[:1080]-.5)*70
_d=np.stack([(_gx+_n-a)**2+(_gy+_n[::-1]-b)**2 for a,b in zip(sx,sy)]); LAB=_d.argmin(0).astype(np.int32); del _d
SH=[]
_wm=(WALL[:2160:2,::2]>128)&(FURN[:2160:2,::2]<60)
for k in range(90):
    m=((LAB==k)&_wm).astype(np.uint8)
    if m.sum()<150: continue
    x,y,w,h=cv2.boundingRect(m); m2=cv2.resize(m[y:y+h,x:x+w]*255,None,fx=2,fy=2,interpolation=cv2.INTER_LINEAR); m2=cv2.copyMakeBorder(m2,4,4,4,4,cv2.BORDER_CONSTANT); c=cv2.copyMakeBorder(room[y*2:(y+h)*2,x*2:(x+w)*2],4,4,4,4,cv2.BORDER_REPLICATE)
    ed=cv2.GaussianBlur(cv2.erode(m2,np.ones((5,5))),(0,0),1.5); o=np.dstack([fl(c)*(.25+.75*fl(ed)[...,None]/255),fl(m2)]); o[...,:3]*=o[...,3:]/255; r=np.random.default_rng(k); cx,cy=x+w/2,y+h/2; dx,dy=(cx-330)/500,(cy-620)/620; SH.append((o,cx,cy,dx,dy,r.uniform(-.8,1.4),r.uniform(-3,3),r.uniform(.75,1.4),math.hypot(dx,dy)))
def shards(f,t,c):
    for o,cx,cy,dx,dy,vz,w,sp,d in sorted(SH,key=lambda q:-q[5]*-1):
        u=t-.05-d*.16
        if u<0: x,y,s=scr(cx,cy,1.,c); z=1.;a=0.
        else: q=(1-math.exp(-2.3*u))/2.3*3.; z=max(.10,1-vz*q*.42); X=(cx-CX)/F+dx*q*.55*sp; Y=(cy-CY)/F+dy*q*.55*sp+.42*u*u-.10*q; x,y,s=(CX+F*(X-c[0])/max(z-c[2],.05))*S,(CY+F*(Y-c[1])/max(z-c[2],.05))*S,S/max(z-c[2],.05); a=w*q*.8
        if s>S*7 or x<-900 or x>W+900 or y>H+900 or u>2.6: continue
        h,wd=o.shape[:2]; k=s/2; sqz=.35+.65*abs(cos(a*1.3)) if u>0 else 1; M=np.array([[cos(a)*k,-sin(a)*k*sqz],[sin(a)*k,cos(a)*k*sqz]]); R=int(math.hypot(h,wd)*k/2)+3; x0,x1,y0,y1=max(0,int(x-R)),min(W,int(x+R)),max(0,int(y-R)),min(H,int(y+R))
        if x1-x0<2 or y1-y0<2: continue
        A=np.hstack([M,(np.array([x-x0,y-y0])-M@np.array([wd/2,h/2]))[:,None]]); p=cv2.warpAffine(o,A,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR); fade=1-E(u,1.7,2.5); al=p[...,3:]/255*fade; f[y0:y1,x0:x1]=f[y0:y1,x0:x1]*(1-al)+p[...,:3]*fade*min(1.15,.75+.25/max(z,.3)); 
    return f
# ---------- whale
def swim(t,k=1.): 
    ph=2*pi*t/2.7
    def g(u,v): b=np.clip(u+.15,0,3); y=.055*k*b*b*sin(ph)*1.+.030*k*b*b*np.sin(ph-u*2.0); fl_=np.exp(-((u+.35)/.45)**2)*sm(-v,-.42,0.); return .05*fl_*sin(ph*.5+1),y+.07*fl_*sin(ph*.5)
    return g
def whale(f,t,x,y,s,rot,haze=0.,tint=(1,1,1),soft=0,col=(92,84,76)):
    p=SP['whale']; g=f.copy() if haze else f; g=draw(g,'whale',x,y,s,rot=rot,warp=swim(t),tint=tint,soft=soft); return over(f,g,f32([1-haze])) if haze else g
# ---------- worlds
def interior(c,X,Y): return fl(pick(room,X,Y,2.))
def torn(c,X,Y):
    """The broken wall: the left and the right half each sit against their own side of the frame."""
    x=CX+(bx-CX)*(1-c[2])+F*c[0]; y=CY+(by-CY)*(1-c[2])+F*c[1]; nx=np.where(x<425,x/.80+600,2070-(850-x)/.80); return cv2.remap(frame,nx.astype(f32),(y*1.125).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),y
STARS=[(rng.uniform(0,850),rng.uniform(250,640),rng.uniform(.5,1.6),rng.uniform(0,6)) for _ in range(70)]
def night(t,c):
    x,y=far(c,6.); hs=CY+(694-CY)*6/(6-c[2])-F*c[1]/(6-c[2]); fs=CY+(1080-CY)/(1-c[2])-F*c[1]/(1-c[2]); y=np.where(by>hs,694+(by-hs)*(385/(fs-hs)),y); d=np.clip((y-694)/300,0,1.4); onrail=np.exp(-((x-232)/(40+np.clip(y-690,0,900)*.95))**4); w=d*(1-onrail); x=x+w*(6*np.sin(y*.07-t*1.6)+3*np.sin(x*.02+t)); y2=y+w*3*np.sin(x*.03+t*1.3); k=np.clip((640-y)/80,0,1); x=x+k*(t*3-80); f=fl(cv2.remap(rail,(x-230+1344).astype(f32),(y2+68).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT))
    l=np.zeros((H//2,W//2),np.uint8); [cv2.circle(l,(int((CX+(a-CX)*6/(6-c[2]))*S/2*8),int((CY+(b-CY)*6/(6-c[2]))*S/2*8)),int(r*S/2*8),int(130+110*sin(t*2.3+p)),-1,cv2.LINE_AA,3) for a,b,r,p in STARS]; f=f+fl(cv2.resize(l,(W,H)))[...,None]*.9
    g=np.exp(-((bx-190)/170)**2)*np.clip((by-694)/90,0,1)*np.exp(-np.clip(by-694,0,900)/420)*(.6+.4*np.sin(by*.33-t*3+np.sin(bx*.05+t)*1.4)); return f+(g*38)[...,None]*f32((1.1,1.,.85))
def trainpose(t):
    """How far it has gone. It starts so gently that for a second nobody believes it."""
    u=max(0.,t-25.75); z=1+.10*u**2.15; yb=690+455/z; return yb,z
def train(f,t,c):
    yb,z=trainpose(t); s=1.62/z; Z=1.2+z*.3; x,y,k=scr(236,yb,Z,c); k*=s*.74; jx=1.2*sin(t*17)*min(1,max(0,t-25.7))/z; w,hz=SP['train'],1-math.exp(-(z-1)*.30)
    cutr=lambda u,v,o:(v>.158).astype(f32); f2=draw(f.copy() if hz>.01 else f,'train',x+jx,y+741*.158*k,k,cut=cutr); fy=lambda n:y+741*.158*k-(741-(n*1.0435-770))*k
    a=E(t,24.42,24.60)
    if a>0:                                                       # she stands behind the railing
        gs=(1192-918)*1.0435*k; b=f2.copy(); b=draw(b,'girl_3' if t>25.15 else 'g20_1',x+jx-2*k,fy(1187),gs/(1174*KH['g20']),warp=wavewarp(t) if t>25.15 else girlwarp(t),al=a)
        y0,y1=int(max(0,fy(1040))),int(min(H,fy(1200))); x0,x1=int(max(0,x-170*k)),int(min(W,x+170*k))
        if y1>y0 and x1>x0: q=f2[y0:y1,x0:x1]; m=1-sm(q.mean(2),70,135); b[y0:y1,x0:x1]=over(b[y0:y1,x0:x1],q,m)
        f2=b
    f=over(f,f2,f32([1-hz*.72])) if hz>.01 else f2
    for lx,r in((-248,34),(248,34),(0,46)): f=lampglow(f,x+lx*1.0435*k,fy(942 if lx else 822),r*k*2.6,.95)
    return f,x,y,k
def lampglow(f,x,y,r,k,col=(95,185,255)):
    R=r*4; x0,x1,y0,y1=max(0,int(x-R)),min(W,int(x+R)),max(0,int(y-R)),min(H,int(y+R))
    if x1>x0 and y1>y0: d=np.sqrt((gx[y0:y1,x0:x1]-x)**2+(gy[y0:y1,x0:x1]-y)**2)/r; f[y0:y1,x0:x1]+=((np.exp(-d*d*2)*.9+.35*np.exp(-d*1.6)-.35*math.exp(-6.4)).clip(0)*k)[...,None]*f32(col)
    return f
def melt(X,Y,q):
    """Ink eating through paper: 0 nothing gone, 1 all gone; and the dark edge of it."""
    n=pick(INKN,X,Y); e=q*1.16-.08; return 1-sm(n,e-.035,e+.035),np.exp(-((n-e)/.035)**2)*(1 if 0<q<1 else 0)
# ---------- the small drawing
_g=cv2.imread('img/g6.png'); _q=f32([(884,167),(1181,154),(1190,357),(893,373)])*1.0435; PAPER=cv2.warpPerspective(_g,cv2.getPerspectiveTransform(_q,f32([(0,0),(600,0),(600,420),(0,420)])),(600,420),flags=cv2.INTER_CUBIC)[8:-8,8:-8]
_m=np.zeros(PAPER.shape[:2],np.uint8); _m[120:330,:52]=255; _m[90:330,-62:]=255; _p=cv2.blur(PAPER,(25,25)); _e=((PAPER.min(2)<205)|(PAPER.max(2).astype(int)-PAPER.min(2)>40)).astype(np.uint8)*255; PAPER=cv2.inpaint(PAPER,cv2.dilate(_e&_m,np.ones((9,9))),5,cv2.INPAINT_TELEA)
def paperquad(f,P,al=1.,sh=.5,k=1.):
    P=f32(P); h,w=PAPER.shape[:2]; M=cv2.getPerspectiveTransform(f32([(0,0),(w,0),(w,h),(0,h)]),P); x0,y0=np.maximum(P.min(0)-30,0).astype(int); x1,y1=np.minimum(P.max(0)+30,(W,H)).astype(int)
    if x1<=x0 or y1<=y0: return f
    T=np.array([[1,0,-x0],[0,1,-y0],[0,0,1.]]); q=(x1-x0,y1-y0); p=cv2.warpPerspective(fl(PAPER),T@M,q,flags=cv2.INTER_AREA); m=cv2.warpPerspective(np.ones((h,w),f32),T@M,q,flags=cv2.INTER_LINEAR)*al; d=cv2.GaussianBlur(m,(0,0),7*Q); d=np.roll(d,int(8*Q),0); d[:int(8*Q)]=0
    r=f[y0:y1,x0:x1]; r=r*(1-sh*d[...,None]); f[y0:y1,x0:x1]=r*(1-m[...,None])+p*al*k; return f
def onrug(f,c,al):
    if al<=0: return f
    P=[]
    for a,b in((-1,-1),(1,-1),(1,1),(-1,1)): u=a*.052; v=b*.038; r=-.42; x,z=u*cos(r)-v*sin(r)-.104,u*sin(r)+v*cos(r)+.700; P.append(((CX+F*(x-c[0])/(z-c[2]))*S,(CY+F*(HF-c[1])/(z-c[2]))*S))
    P=[P[3],P[2],P[1],P[0]]; return paperquad(f,P,al,.45)
# ---------- light
hx,hy=bx[::4,::4],by[::4,::4]
def light(f,a,L):
    """a: colour of the dark; L: lamps (x,y in base units on screen, rx, ry, colour)."""
    m=np.ones(hx.shape+(3,),f32)*f32(a)
    for x,y,rx,ry,col in L: m+=np.exp(-(((hx-x)/rx)**2+((hy-y)/ry)**2))[...,None]*f32(col)
    return f*cv2.resize(m,(W,H),interpolation=cv2.INTER_LINEAR)
VIG=(1-.62*sm(np.sqrt(((bx-425)/560)**2+((by-740)/960)**2),.55,1.35))[...,None]
def finish(f,t,k=1.):
    s=cv2.resize(np.clip(f,0,400),(W//4,H//4),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(np.maximum(s-172,0),(0,0),9*Q)*.42+cv2.GaussianBlur(np.maximum(s-172,0),(0,0),30*Q)*.40; f=f+cv2.resize(b,(W,H)); f=f*VIG*k; f=255*(1-np.exp(-np.clip(f,0,None)/255*1.75))/(1-math.exp(-1.75))*.80+f*.20
    l=f.mean(2,keepdims=True)/255; f=f+(1-l)*f32((5,1.5,-3))+l*f32((-7,-1,3)); g=np.random.default_rng(int(t*24)).normal(0,2.6,(H//2,W//2)).astype(f32); return np.clip(f+cv2.resize(g,(W,H))[...,None],0,255).astype(np.uint8)
def words(f,s,x,y,size,col,t,a,b,cps=15): return say(f,s,x,y,size,col[::-1],HAND,int((t-a)*cps)+1,3,.10,0.,1-E(t,b-.35,b)) if a<=t<b else f
# ---------- the forty seconds
G6=[(-1,'g6_0'),(1.02,'g6_1'),(3.86,'g6_3'),(9.05,'g6_2')]
G12=[(9.9,'g12_2'),(10.75,'girl_1'),(12.75,'g12_2')]
STAGE=[(13,'girl_1'),(14.17,'g12_1'),(15.0,'-g12_1'),(15.83,'girl_1'),(16.67,'g12_1'),(17.5,'g12_0'),(18.55,'g12_2'),(19.25,'g12_3')]
QUIET=False; ASK2=True
def shot(t):
    c=cam(t); fl_=.93+.07*sin(t*23)*sin(t*7.1); X,Y=box(c); X=X.astype(f32); Y=Y.astype(f32); lp=scr(746,752,1.,c); lx,ly=lp[0]/S,lp[1]/S; px,py,ps=ground(566,1332,c); phx,phy=px/S,(py-470*ps)/S; k=ps/S
    B=lambda a:(phx,phy-55*k,105*k,165*k,(1.55*a*fl_,1.08*a*fl_,.52*a*fl_)); lamp=lambda a:(lx,ly,330,420,(.42*a,.68*a,.88*a)); post=[]
    if t<at(4)-.02:                                                # ---- 1..3: a drawing of a whale, and then a whale
        ts=t-at(2); f=interior(c,X,Y)
        if ts>=0:
            z=seaplate(t,c); boltt=max(bump(t,3.42,.16),.8*bump(t,5.55,.20),.9*bump(t,7.55,.22)); bolt=boltt
            z=z*(.80+.62*bolt); hm=np.exp(-(((bx-300)/420)**2+((by-560)/300)**2))[...,None]; z=z+hm*f32((58,50,42))*(.55+1.2*bolt)
            # it comes up out of the water far away, turns, and then it is simply here
            if 3.7<t<7.1: u=t-3.7; x=760-u*310; y=770-330*sin(min(1.,u/3.1)*pi*.62)+20*u; q=scr(x,y,4.,c); z=whale(z,t,q[0],q[1],q[2]*.40,-.16+.10*u,haze=.24-.05*u,tint=(.66,.62,.58))
            z2=z if ts<.5 else z; z=rain(z2,t,.75*E(ts,.1,.8)); fr,y=torn(c,X,Y); a=fl(fr[...,3])/255*(y<1081); 
            if t>6.35:
                u=t-6.35; x=1690-spline(u,[(0,0),(1.9,930),(3.2,1180),(3.75,2050)]); yy=880+16*sin(t*1.5)-spline(u,[(0,-70),(1.9,40),(3.7,30)]); q=scr(x,yy,1.7,c); z=whale(z,t,q[0],q[1],q[2]*1.22,.035*sin(t*.9)+.03,tint=(.88+.5*bolt,.86+.5*bolt,.84+.5*bolt))
                z=rain(z,t+3,.35)
            sky=over(z,fl(fr[...,:3])*(.80+.5*bolt),a); m=fl(pick(WALL,X,Y,2.))/255*(1-fl(pick(FURN,X,Y,2.))/255); f=over(f,sky,m*E(ts,0,.04)); post.append(bolt)
            f=shards(f,ts,c) if ts<2.8 else f
        f=dad_girl6(f,t,c); d=E(ts,0,.7) if ts>=0 else 0; bolt=post[0] if post else 0
        amb=np.array((.33,.34,.36))*(1-d)+np.array((.50,.45,.41))*d+bolt*np.array((.42,.38,.34)); f=light(f,amb,[lamp(1-.55*d),B(.58+.37*d),(235*k,960,230,430,(.34,.42,.47))])
        f=motes(f,t,36,1,.30*(1-d)+.25*d,8+40*d)
        if ts>=0: f=rain(f,t+7,.10*d)
        q=max(0,1-ts/.75)**2 if ts>=0 else 0; f=finish(f,t); f=shake(f,t,q+.18*bump(t,7.6,.7)*0); f=words(f,'Dad, look!',.33,.225,172,GOLD,t,1.05,3.45); f=f if ASK2 else words(f,'In a minute',.70,.315,118,CREAM,t,2.15,3.55)
        if t>at(4)-.42: f=wipe(f,t)
        return f
    if t<at(5)-.06 or at(7)-.04<=t:
        late=t>=at(7)-.04; q=0.; f=interior(c,X,Y)
        if late: q=E(t,at(8)-.30,at(8)+1.05)*(1-E(t,at(10)-.55,at(10)+.75))*(0 if QUIET else 1)
        tr=None
        if q>0:
            n=night(t,c); n,tx,ty,tk=train(n,t,c); a,e=melt(X,Y,q); m=fl(pick(BACK,X,Y,2.))/255*(1-fl(pick(FURN,X,Y,2.))/255); f=over(f*(1-.85*(e*m)[...,None]),n,a*m); tr=(tx/S,ty/S,tk/S)
        dark=E(t,at(10)+.28,at(10)+.55)*(1-E(t,at(11)+.24,at(11)+.40)) if late else 0
        if late: f=onrug(f,c,E(t,at(10)-.6,at(10)+.6))
        if not late:
            x,y,s=ground(218,1362,c); f=shadow(f,x,y-6*s,85*s,17*s); f=dad(f,t,c); f=poses(f,t,G12,x,y,s)
        else: f=girl20(f,t,c)
        amb=(.33,.34,.36) if not late else tuple(np.array((.33,.33,.34))*(1-.30*q)*(1-.36*E(t,at(10),at(10)+1.5)*(1-.5*E(t,36.4,37.6)))); lo=1-E(t,at(5)-.34,at(5)-.20) if not late else E(t,at(7),at(7)+.6)*(1-.30*E(t,at(10),at(10)+1))
        L=[lamp(lo),(phx,phy,420,620,tuple(np.array((.20,.13,.08))*(E(t,at(10),at(10)+1.5) if late else 0))),B((.58+.37*(1-lo) if not late else .58+.30*E(t,at(10),at(10)+1))*(1-dark)*(1-(E(t,39.2,39.5) if late else 0))),(235*k,960,230,430,(.34*lo,.42*lo,.47*lo))]
        if q>0: L.append((230,900,300,420,(.30*q,.24*q,.16*q)))
        if late and t>at(10): dd=E(t,31.7,32.7)*(1-E(t,38.6,39.6)); rx=(CX+F*(-.104-c[0])/(.700-c[2])); ry=(CY+F*(HF-c[1])/(.700-c[2])); L.append((rx,ry-40,150*k,190*k,(.34*dd,.46*dd,.56*dd)))
        f=light(f,np.array(amb)*(.30+.70*lo if not late else E(t,at(7)-.1,at(7)+.6)*.75+.25),L); f=motes(f,t,46 if late else 36,1,.30); 
        if late and t>at(11)+1.2: f=message(f,t,c,k)
        end=1-.97*E(t,39.35,39.93); f=finish(f,t,end)
        if t<at(4)+.45: f=wipe(f,t); f=shake(f,t,max(0,1-(t-at(4))/.45)**2*.5)
        if not late: f=words(f,'Dad, look!',.33,.225,172,GOLD,t,10.85,13.2); f=words(f,'In a minute',.70,.315,118,CREAM,t,11.9,13.2)
        else: f=words(f,'Dad',.27,.235,176,GOLD,t,20.85,22.6,9); f=words(f,'Look what I found',.52,.355,124,CREAM,t,34.75,37.0,16); f=words(f,'In a minute, Dad',.42,.215,150,GOLD,t,37.15,39.75,13)
        return f
    # ---- 5, 6: everybody else stood up
    u=t-at(5); ho=fl(pick(hall,np.where(Y>1080,X,CX+(bx-CX)*(1.7-c[2])/1.7+F*c[0]/1.7),np.where(Y>1080,Y,CY+(by-CY)*(1.7-c[2])/1.7+F*c[1]/1.7)+crowd(t),1.,1344-CX,26)); f=ho*.92
    on=E(u,0,.10); dim=E(t,18.4,19.5); out=1-E(t,at(7)-.30,at(7)-.08); f=twinkle(f,t,on*(1-dim)); f=confetti(f,u-.35,False) if u>.35 else f
    f=dad(f,t,c); wob=26*sin(u*1.9)*(1-dim); x,y,s=ground(214+.6*wob,1366,c); f=shadow(f,x,y-6*s,95*s,18*s,.6); dn=(1-E(t,17.2,17.5)); f=poses(f,t,STAGE,x,y-abs(sin(pi*u*1.2))*13*s*dn,s,rot=.05*sin(u*3.77)*dn); f=confetti(f,u-.35,True) if u>.35 else f
    gxn=x/S; bm=1-.55*dim; f=light(f,np.array((.40,.41,.43))*on*(1-.45*dim)*out+.05,[(gxn,1050,250-60*dim,560,np.array((.50,.63,.72))*on*bm*out),(425,430,470,420,np.array((.42,.52,.58))*on*(1-.8*dim)*out),B(.80)]); f=beam(f,t,gxn,1366,on*bm*out); f=motes(f,t,70,4,.42*on*out,14); f=finish(f,t); return shake(f,t,max(0,1-u/.3)**2*.35)
def dad_girl6(f,t,c):
    r=E(t,.05,1.02); x0=-190+405*(1-(1-min(1,max(0,t+.12)/1.12))**1.7) if t<1.0 else 215; go=E(t,4.3,6.6); bk=E(t,9.0,9.6)*0; x,y,s=ground(215-30*go,1362-222*go,c); s*=(662-222*go)/662
    if t<1.02: x,y,s=ground(x0,1362,c)
    f=shadow(f,x,y-6*s,85*s,17*s) if t>.0 else f; bob=abs(sin(t*2*pi*2.1))*20*s*(1-E(t,.85,1.0)) if t<1.02 else abs(sin(t*2*pi*1.4))*7*s*(E(t,4.3,4.5)*(1-E(t,6.3,6.6))); rt=.07*sin(t*2*pi*2.1)*(1-E(t,.8,1.)) if t<1.02 else .025*sin(t*2*pi*1.4)*(E(t,4.3,4.5)*(1-E(t,6.3,6.6)))
    if go>0: f=poses(f,t,G6[:3],x,y-bob,s,rot=rt); return dad(f,t,c)
    f=dad(f,t,c); return poses(f,t,G6[:3],x,y-bob,s,rot=rt)
def girl20(f,t,c):
    if t<at(8)+1.5:
        go=E(t,at(8)+.15,at(8)+1.45); x,y,s=ground(210+24*go,1366-262*go,c); s*=(666-262*go)/666*(1-.30*go*go); a=1-E(t,at(8)+1.08,at(8)+1.24); y-=120*s*E(t,at(8)+.92,at(8)+1.24); f=shadow(f,x,y-6*s,90*s,17*s,.55*a); w=E(t,at(8)+.1,at(8)+.3); L=[(19,'g20_1'),(22.55,'g20_0')]
        if go>0: g=f.copy(); g=poses(g,t,L,x,y-abs(sin(t*2*pi*1.5))*9*s*w,s,rot=.025*sin(t*2*pi*1.5)*w); f=over(f,g,f32([a])); return dad(f,t,c)
        f=dad(f,t,c); return poses(f,t,L,x,y,s)
    f=dad(f,t,c)
    if t>36.55:                                                     # where she always stood, only light is standing now
        a=E(t,36.75,37.7)*(1-E(t,39.1,39.7)); x,y,s=ground(205,1362,c); g=f.copy(); g=draw(g,'g20_2',x,y,s,warp=girlwarp(t,.6)); f=over(f,g*1.08+6,(.66*a*(.95+.05*sin(t*5))*(1-.85*sm(by,980,1360)))[...,None])
    return f
def message(f,t,c,k):
    """What he sends: her drawing, at last."""
    a=E(t,34.55,34.95)*(1-E(t,36.7,37.05)); y=.265-.02*(1-E(t,34.55,35.1)); w=250*Q; x=.52*W; yy=y*H; h=w*.70; r=-.035
    if a>0: P=[(x+(u*cos(r)-v*sin(r)),yy+(u*sin(r)+v*cos(r))) for u,v in((-w,-h),(w,-h),(w,h),(-w,h))]; P=[(p[0],p[1]-.055*H) for p in P]; f=paperquad(f,P,a,.6,.74)
    return f
_cn=noise(1512,2688,8,(16,30)); _cn=cv2.resize(_cn,(850,1512))
def crowd(t):
    m=((by<1075)&(by>300)).astype(f32); p=cv2.resize(_cn,(W,H))*50; return m*(1.5*np.sin(t*2*pi*3.1+p)+.8*np.sin(t*2*pi*4.3+p*1.7))
TW=[(rng.uniform(20,830),rng.uniform(330,1040),rng.uniform(13.4,19),rng.uniform(.7,1.5)) for _ in range(46)]
def twinkle(f,t,k):
    for x,y,q,r in TW:
        b=bump(t,q,.09)*k
        if b>0: f=lampglow(f,x*S,y*S,11*r*S,1.3*b,(235,240,245))
    return f
def beam(f,t,x,y,k):
    if k<=0: return f
    q=(hy+60)/(y+60); cx=425+(x-425)*q; w=60+215*np.clip(q,0,1.05); d=(hx-cx)/w; m=np.exp(-np.abs(d)**3*1.5)*(1-sm(hy,y-60,y+40))*(.62+.38*(1-q))*(.85+.15*np.sin(d*9+t*.8)*np.sin(d*5-t*.5)); return f+cv2.resize((m*k*52)[...,None]*f32((.80,.94,1.)),(W,H))
def shake(f,t,q):
    if q<.01: return f
    z=1+.02*min(1,q); return cv2.warpAffine(f,f32([[z,0,20*S*q*sin(t*47)*.8-(z-1)*W/2],[0,z,17*S*q*sin(t*39+1)-(z-1)*H/2]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def wipe(f,t):
    """The flank goes by so close that for a moment there is nothing else."""
    u=(t-(at(4)-.02))/.30
    if abs(u)>1.05: return f
    g=fl(f); s=6.4*S; w=1968*s; x=W/2-u*(w/2+W/2)-.02*w; g=draw(g,'whale',x,H*.5+410*s,s,tint=(.56,.52,.48),soft=int(330*Q)|1); return np.clip(g,0,255).astype(np.uint8)
def picture(i): return shot((i%960)/FPS)
if __name__=='__main__':
    if sys.argv[1]=='--render':
        a,b=int(sys.argv[2]),int(sys.argv[3]); o=sys.argv[4]; p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast' if Q<1 else 'medium','-crf','20' if Q<1 else '17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','2',o+'.tmp.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(cv2.cvtColor(picture(i),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename(o+'.tmp.mp4',o)
    else:
        import time; T=[float(x) for x in sys.argv[1].split(',')]; t0=time.time(); P=[shot(x) for x in T]; print((time.time()-t0)/len(T),'s a frame'); n=int(os.environ.get('COLS',6)); h=int(os.environ.get('HT',760)); P=[cv2.resize(p,(h*9//16,h),interpolation=cv2.INTER_AREA) for p in P]
        [cv2.putText(p,f'{x:.2f}',(6,h-8),0,.5,(90,90,255),1,cv2.LINE_AA) for p,x in zip(P,T)]
        while len(P)%n: P.append(P[0]*0)
        cv2.imwrite('/tmp/fs.jpg',np.vstack([np.hstack(P[i:i+n]) for i in range(0,len(P),n)]),[1,90])
