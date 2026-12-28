"""What she sees. A sea, a stage and a railway, bent into one ring around her, and everything in it is moving."""
import numpy as np,cv2,math,os
from film import *; from film import _cn
from props import nz
TAU=2*pi; PW,PH,PF=6000,2500,6000/TAU
def gmap(l,stops):
    """Ink and light to colour. stops: (level, R, G, B)"""
    x=[s[0] for s in stops]; l=np.clip(l,0,1); return np.dstack([np.interp(l,x,[s[c] for s in stops]) for c in(3,2,1)]).astype(f32)
SEA=[(0,3,6,26),(.18,6,32,70),(.42,8,104,138),(.66,58,204,206),(.85,176,248,232),(1,250,255,246)]
GOLD_=[(0,20,4,14),(.18,82,14,26),(.40,184,56,30),(.62,250,152,52),(.82,255,222,130),(1,255,252,228)]
VIO=[(0,6,4,28),(.20,34,18,84),(.42,92,48,168),(.64,196,104,222),(.84,255,186,214),(1,255,248,240)]
gray=lambda i:cv2.cvtColor(i[...,:3],cv2.COLOR_BGR2GRAY).astype(f32)/255
def have(n,alt):
    p=f'img/{n}.png'; return (cv2.imread(p,-1),4.) if os.path.exists(p) else (cv2.imread(f'img/{alt}.png',-1),1.)
import ctypes; _L=ctypes.CDLL(os.path.dirname(os.path.abspath(__file__))+'/libwaves.so'); _p=lambda a:a.ctypes.data_as(ctypes.c_void_p)
MOON=430/PF
def ring():
    if os.path.exists('build_ring.npy') and os.environ.get('FRESH') is None: return np.load('build_ring.npy')
    P=np.zeros((PH,PW,3),f32); M=np.zeros((PH,PW,1),f32); y,x=np.mgrid[0:PH,0:PW].astype(f32); wob=nz(PH,PW,260,71)*150+nz(PH,PW,70,72)*50
    for k,n in enumerate(('sea','stage','deep')):
        i=np.load(f'build_{n}.npy').astype(f32); dx=(x-k*2000+PW/2)%PW-PW/2; w=1-sm(np.abs(dx)+wob,860,1130); xs=(np.arange(PW)-k*2000+PW//2)%PW-PW//2+1350; ok=(xs>=0)&(xs<2700); L=np.zeros_like(P); L[:,ok]=i[:,xs[ok]]; w=(w*ok[None,:])[...,None]; P+=L*w; M+=w
    P/=np.maximum(M,1e-3); e=np.zeros((PH,PW),f32)
    for k in range(3): dx=(x-(k*2000+1000)+PW/2)%PW-PW/2; e+=np.exp(-((dx+wob*.8)/200)**2)*np.clip(.55+.6*nz(PH,PW,120,90+k)+.35*nz(PH,PW,40,95+k),0,1.5)          # between two worlds there is only light
    P=P*(1-.45*np.clip(e,0,1))[...,None]+e[...,None]*f32((190,120,150))*.60; P=np.clip(P,0,330).astype(np.float16); np.save('build_ring.npy',P); return P
RING=np.clip(ring(),0,255).astype(np.uint8)
RING=np.hstack([RING[:,-40:],RING,RING[:,:40]])
class View:
    def __init__(s,yaw,pitch,roll,f): s.y,s.p,s.r,s.f=yaw,pitch,roll,f*W; s.cy,s.sy,s.cp,s.sp,s.cr,s.sr=cos(yaw),sin(yaw),cos(pitch),sin(pitch),cos(roll),sin(roll)
    def rays(s):
        a=(gx-W/2)/s.f; b=(gy-H*.5)/s.f; X=a*s.cr+b*s.sr; Y=-a*s.sr+b*s.cr; Z=1.; Y2=Y*s.cp+Z*s.sp*-1; Z2=Y*s.sp+Z*s.cp; return X*s.cy+Z2*s.sy,Y2,-X*s.sy+Z2*s.cy
    def proj(s,P):
        """P: (...,3) right, down, ahead in the ring's own frame."""
        P=np.asarray(P,f32); X,Y,Z=P[...,0],P[...,1],P[...,2]; a=X*s.cy-Z*s.sy; z=X*s.sy+Z*s.cy; b=Y*s.cp+z*s.sp; c=-Y*s.sp+z*s.cp; u=a*s.cr-b*s.sr; v=a*s.sr+b*s.cr; q=np.maximum(c,.02); return W/2+s.f*u/q,H*.5+s.f*v/q,c
def cyl(az,h,r=1.): return np.stack([np.sin(az)*r,np.asarray(h)*r,np.cos(az)*r],-1)
def backdrop(V,t,flash=0.):
    X,Y,Z=V.rays(); d=np.hypot(X,Z); az=np.arctan2(X,Z).astype(f32); h=(Y/d).astype(f32); off=lambda c:np.abs(((az-c+pi)%TAU)-pi); hl=np.exp(-(off(TAU/3)/.95)**6)
    px=(az%TAU)*PF; py=h*PF+PH/2+hl*(h<.9)*(1.9*np.sin(t*19+px*.031+np.sin(h*31)*3)+1.2*np.sin(t*27+px*.083)); f=np.ascontiguousarray(fl(cv2.remap(RING,(np.clip(px,0,PW)+40).astype(f32),py.astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)))
    wob=.05*np.sin(h*9+az*5)
    for c,cl in((0.,0),(2*TAU/3,1)):
        w=np.ascontiguousarray((1-sm(off(c)+wob,.86,1.10)).astype(f32))
        if w.max()>.004: _L.waves(_p(az),_p(h),_p(w),_p(f),az.size,ctypes.c_float(t),ctypes.c_float(1./V.f),cl,ctypes.c_float(MOON),ctypes.c_float(flash))
    return f
# ---------- creatures and people, dyed by the light they are in
def dye(i,stops,keep=0.,g=1.):
    a=fl(i[...,3:])/255; l=gray(i); lo,hi=np.percentile(l[i[...,3]>200],(1,99)); c=gmap(np.clip((l-lo)/(hi-lo),0,1)**g,stops); c=c*(1-keep)+fl(i[...,:3])*keep; return np.dstack([c*a,i[...,3]])
def put(n,i,k,r=1.,ax=None): SP[n]=dict(i=i.astype(f32),r=r,h0=i.shape[0]/r,w0=i.shape[1]/r,ax=i.shape[1]/r/2 if ax is None else ax,k=k)
def key4(n,bgcol=None):
    """Cut a sharpened figure out of its magenta sheet, at four times the size."""
    i=cv2.imread(f'img/{n}.png').astype(f32); bg=np.median(np.vstack([i[:12].reshape(-1,3),i[:,:6].reshape(-1,3)]),0); b,g,r=cv2.split(i); k=np.clip(np.minimum(r-g,(b-g)*(bg[2]-bg[1])/(bg[0]-bg[1]))/(bg[2]-bg[1]),0,1); a=np.clip(1-(k-.05)/.62,0,1); fg=np.clip((i-bg*(1-a[...,None]))/np.maximum(a[...,None],.05),0,255); m=(a>.5).astype(np.uint8); n_,lab,st,_=cv2.connectedComponentsWithStats(m); keep=np.isin(lab,[j for j in range(1,n_) if st[j,4]>.004*m.size]).astype(np.uint8); a*=cv2.dilate(keep,np.ones((9,9)))
    B_,G_,R_=cv2.split(fg); pk=(R_-G_>14)&(cv2.erode(m,np.ones((31,31)))==0)&~((R_>150)&(G_>110)&(B_<130)); fg[pk]=np.minimum(fg[pk],fg[pk].min(1,keepdims=True)+8); return np.dstack([fg,a*255])
WH=[(0,4,10,34),(.25,10,52,96),(.5,34,132,168),(.75,140,226,224),(1,244,255,250)]
_w,_k=have('x_whale','big_0')
if _k==4.: _w=key4('x_whale')[(95-87)*4:,(370-362)*4:][:624*4,:1968*4]; _w=cv2.resize(_w,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); _k=2.
put('W',dye(np.clip(_w,0,255).astype(np.uint8),WH,.10),1.,_k)
_d=cv2.imread('img/dolphin.png',-1); put('D',dye(_d,[(0,4,8,30),(.3,14,70,120),(.6,60,190,220),(1,240,255,255)],.06),1.)
CAR=cv2.imread('img/car.png',-1); _c=dye(np.dstack([CAR[...,:3],np.full(CAR.shape[:2],255,np.uint8)]),[(0,10,6,30),(.4,96,40,96),(.7,220,120,130),(1,255,214,190)],.12)[...,:3]; _g=fl(CAR[...,3:])/255; CARC=np.clip(_c*(1-_g)+fl(CAR[...,:3])*1.12*_g,0,255).astype(np.uint8)
_t=cv2.imread('img/big_1.png',-1); put('T',dye(_t,[(0,16,8,34),(.35,112,48,92),(.7,238,150,120),(1,255,236,206)],.10),1.)
if os.path.exists('img/x_g121.png'):
    A=key4('x_g121'); q=lambda x,y:((x*1.0435-665)*4,(y*1.0435-190)*4); m=np.zeros(A.shape[:2],np.uint8); cv2.fillPoly(m,[np.int32([q(*p) for p in((1225,180),(1325,180),(1325,262),(1266,345),(1172,520),(1128,528),(1096,462),(1214,306))])],255); m=cv2.GaussianBlur(m,(0,0),5).astype(f32)/255; A=A.copy(); A[...,3]*=m; ys,xs=np.where(A[...,3]>30); A=A[ys.min():ys.max()+1,xs.min():xs.max()+1]; A[...,:3]*=A[...,3:]/255; put('ARM',A,1.,4.,ax=(1118-1096+0)*1.0435+6)
def sprite(f,V,n,az,h,size,rot=0.,flip=1,warp=None,al=1.,tint=None,glow=None,soft=0,r=1.):
    """A thing in the ring, facing her. size: its height as an angle."""
    x,y,z=V.proj(cyl(np.float32(az),h,r))
    if z<.15: return f
    s=V.f*size/z/(SP[n]['h0']*SP[n]['k'])*math.sqrt(1+h*h); hh=SP[n]['h0']*SP[n]['k']*s; ro=rot+V.r; fx,fy=float(x)-sin(ro)*hh*.5,float(y)+cos(ro)*hh*.5
    if abs(fx-W/2)>W*2.4+hh*2 or abs(fy-H/2)>H*1.6+hh: return f
    if glow is not None and al>.02:
        q=f.shape; g=np.zeros((H//8,W//8,4),f32); k=draw_small(n,fx/8,fy/8,s/8,ro,flip,warp); m=cv2.GaussianBlur(k,(0,0),max(1.2,hh*.018/8*3)); f=f+cv2.resize(m,(W,H))[...,None]*f32(glow)*al
    return draw(f,n,fx,fy,s,rot=ro,flip=flip,warp=warp,al=al,tint=tint,soft=soft)
_ys,_xs=np.mgrid[0:H//8,0:W//8].astype(f32)
def draw_small(n,x,y,s,rot,flip,warp):
    p=SP[n]; h=p['h0']*p['k']*s; X,Y=_xs-x,y-_ys; c,q=cos(rot),sin(rot); u=(X*c-Y*q)/h*flip; v=(X*q+Y*c)/h
    if warp: du,dv=warp(u,v); u=u-du; v=v-dv
    if 'sm' not in p: r=min(1.,220/p['i'].shape[0]); p['sm']=(cv2.resize(p['i'][...,3],None,fx=r,fy=r,interpolation=cv2.INTER_AREA)/255,p['r']*r)
    a,r=p['sm']; return cv2.remap(a,((p['ax']+u*p['h0'])*r).astype(f32),((1-v)*p['h0']*r).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
# ---------- light that flies
class Sparks:
    def __init__(s,n,seed,r=(.6,3.),h=(-1.3,1.),w=(.10,.55),sz=(.5,2.2)): q=np.random.default_rng(seed); s.a=q.uniform(0,TAU,n); s.r=q.uniform(*r,n)**1.; s.h=q.uniform(*h,n); s.w=q.uniform(*w,n); s.z=q.uniform(*sz,n); s.p=q.uniform(0,TAU,n); s.c=q.random(n)
    def pos(s,t,k): az=s.a+s.w*k; return cyl(az,(s.h+.10*np.sin(t*.8+s.p))/1.,s.r)
def streaks(f,A,B,z,w,col,k=1.,blur=2.2):
    """Points of light, drawn as long as they travelled while the shutter was open."""
    l=np.zeros((H//2,W//2,3),np.uint8); sc=.5*16
    for i in range(len(z)):
        if z[i]<.34: continue
        x0,y0,x1,y1=A[0][i],A[1][i],B[0][i],B[1][i]
        if max(x0,x1)<-60 or min(x0,x1)>W+60 or max(y0,y1)<-60 or min(y0,y1)>H+60: continue
        c=col[i]; th=max(1,int(round(w[i]/z[i]*Q))); cv2.line(l,(int(x0*sc),int(y0*sc)),(int(x1*sc),int(y1*sc)),(float(c[0]),float(c[1]),float(c[2])),th,cv2.LINE_AA,4)
    l=fl(l); g=cv2.GaussianBlur(cv2.resize(l,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),blur*Q*1.4)*2.6; return f+(cv2.resize(l,(W,H))+cv2.resize(g,(W,H)))*k
def ribbon(f,V,P,w,col,k=1.,tail=True):
    """A path of light through the ring. P: (n,3), newest last."""
    x,y,z=V.proj(P); l=np.zeros((H//2,W//2,3),np.uint8); n=len(z)
    for i in range(n-1):
        if min(z[i],z[i+1])<.10 or max(abs(x[i]),abs(x[i+1]))>W*4 or max(abs(y[i]),abs(y[i+1]))>H*4: continue
        a=((i+1)/n)**1.5 if tail else 1.; cv2.line(l,(int(x[i]*8),int(y[i]*8)),(int(x[i+1]*8),int(y[i+1]*8)),tuple(float(c*a) for c in col),max(1,int(w*a/z[i]*Q)),cv2.LINE_AA,4)
    l=fl(l); g=cv2.GaussianBlur(cv2.resize(l,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),3.4*Q)*2.4; return f+(cv2.resize(l,(W,H))*.8+cv2.resize(g,(W,H)))*k
