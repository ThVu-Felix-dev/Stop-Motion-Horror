"""What every scene shares: the old man, the words, the blows, the light, the grain."""
import sys, os; D=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D]
from relief import *; import zipfile; from PIL import Image, ImageDraw, ImageFont; from functools import lru_cache
HAND,BOOK=D+'/fonts/ReenieBeanie.ttf',D+'/fonts/IMFeENrm28P.ttf'; CREAM,INK,GOLD=(243,238,226),(13,12,11),(246,190,52); FPS=12
E=lambda t,a,b:(lambda v:v*v*(3-2*v))(min(1.,max(0.,(t-a)/(b-a)))); mix=lambda a,b,u:a+(b-a)*u; pulse=lambda t,hs,k=5.:sum(a*math.exp(-(t-h)*k) for h,a in hs if t>=h); u8=lambda f:np.clip(f,0,255).astype(np.uint8)
@lru_cache(None)
def _folk():
    z=zipfile.ZipFile(D+'/assets/folk.zip'); return {n[:-5]:cv2.cvtColor(cv2.imdecode(np.frombuffer(z.read(n),np.uint8),-1),cv2.COLOR_BGRA2RGBA) for n in z.namelist()}
def man(f,name,x,y,h,t,dim=1.,rot=0.,flip=1,k=None,shadow=.55,fade=1.,rim=None):
    """He stands on (x, y), h tall when upright. Eight drawings a second, never smoothed."""
    k=int(t*8)%4 if k is None else k; a=_folk()[f'{name}_{k}'].astype(f32); s=h/880.
    if s<.5: q=.5 if s>.25 else .25 if s>.12 else .125; al=a[...,3:]/255; p=np.dstack([a[...,:3]*al,a[...,3]]); p=cv2.resize(p,None,fx=q,fy=q,interpolation=cv2.INTER_AREA); s/=q; ox,oy=400*q,1000*q
    else: al=a[...,3:]/255; p=np.dstack([a[...,:3]*al,a[...,3]]); ox,oy=400,1000
    H,W=f.shape[:2]; c,n=math.cos(rot)*s,math.sin(rot)*s; M=f32([[c*flip,-n,x-c*flip*ox+n*oy],[n*flip,c,y-n*flip*ox-c*oy]]); R=int(h*1.35)+4; x0,x1,y0,y1=max(0,int(x-R)),min(W,int(x+R)),max(0,int(y-R)),min(H,int(y+R*.5))
    if x1<=x0 or y1<=y0: return f
    M[0,2]-=x0; M[1,2]-=y0; w=cv2.warpAffine(p,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR); A=w[...,3:]/255*fade; r=f[y0:y1,x0:x1].astype(f32)
    if shadow: e=np.zeros(r.shape[:2],f32); cv2.ellipse(e,(int(x-x0),int(y-y0)),(max(1,int(h*.20)),max(1,int(h*.035))),0,0,360,1.,-1,cv2.LINE_AA); r*=1-shadow*cv2.GaussianBlur(e,(0,0),max(1,h*.02))[...,None]
    col=w[...,:3]*dim*fade
    if rim is not None: al=w[...,3]/255; ed=np.clip(al-cv2.warpAffine(al,f32([[1,0,-rim[0]*h*.012],[0,1,-rim[1]*h*.012]]),(al.shape[1],al.shape[0])),0,1); col=col+cv2.GaussianBlur(ed,(0,0),max(.6,h*.003))[...,None]*f32([255,246,226])*rim[2]*A
    f[y0:y1,x0:x1]=u8(r*(1-A)+col); return f
# ---- words. No full stops: nobody down here is finished talking
_f={}
def font(p,s): return _f.setdefault((p,s),ImageFont.truetype(p,s))
def say(f,s,x,y,size,col=CREAM,face=BOOK,n=999,seed=0,edge=.09,shake=1.,alpha=1.):
    """x, y are fractions of the picture; size is in 1/1080 of its shorter side. Long lines break by themselves."""
    H,W=f.shape[:2]; K=min(W,H)/1080.; mx=W*.90; fo=font(face,max(8,int(size*K)))
    if '\n' not in s and fo.getlength(s)>mx: w=s.split(' '); c=min(range(1,len(w)),key=lambda i:abs(len(' '.join(w[:i]))-len(s)/2)) if len(w)>1 else 0; s=' '.join(w[:c])+'\n'+' '.join(w[c:]) if c else s
    ls=s.split('\n'); m=max(fo.getlength(l) for l in ls)
    if m>mx: size*=mx/m; fo=font(face,max(8,int(size*K)))
    sz=size*K; lh=sz*(.92 if face==HAND else 1.04); wd=max(fo.getlength(l) for l in ls); r=np.random.default_rng(seed); cx,cy=x*W,y*H-(len(ls)-1)*lh/2; cx=min(max(cx,wd/2+W*.035),W-wd/2-W*.035); X0,X1,Y0,Y1=max(0,int(cx-wd/2-sz)),min(W,int(cx+wd/2+sz)),max(0,int(cy-sz)),min(H,int(cy+lh*len(ls)+sz*.4)); a=Image.new('L',(X1-X0,Y1-Y0),0); b=Image.new('L',a.size,0); d,e=ImageDraw.Draw(a),ImageDraw.Draw(b)
    for i,l in enumerate(ls):
        q=l[:max(0,n)]; n-=len(l)
        if q: p=(cx-fo.getlength(l)/2+r.normal(0,shake)*K-X0,cy+i*lh+r.normal(0,shake)*K-Y0); d.text(p,q,font=fo,fill=255,anchor='lm',stroke_width=max(1,int(sz*(.012 if face==HAND else .003)))); e.text(p,q,font=fo,fill=255,anchor='lm',stroke_width=max(1,int(sz*edge)))
    b=cv2.GaussianBlur(np.asarray(b,f32),(0,0),sz*.03+.5)[...,None]/255*.94*alpha; a=np.asarray(a,f32)[...,None]/255*alpha; q=f[Y0:Y1,X0:X1].astype(f32); q=q*(1-b)+f32(INK)*b; f[Y0:Y1,X0:X1]=u8(q*(1-a)+f32(col)*a); return f
def his(f,s,x,y,t,t0,t1=99,size=104,cps=15): return say(f,s,x,y,size,CREAM,HAND,int((t-t0)*cps)+1,int(t*4),.10,1.2,1-E(t,t1-.25,t1)) if t0<=t<t1 else f
def its(f,s,x,y,t,t0,t1=99,size=128,hard=1.):
    """It does not raise its voice. The letters arrive all at once and the picture feels them."""
    return say(f,s,x,y,size*(1+.09*hard*math.exp(-(t-t0)*7)),CREAM,BOOK,999,int(t*12),.075,.6+8*hard*math.exp(-(t-t0)*5),E(t,t0-.01,t0+.12)*(1-E(t,t1-.4,t1))) if t0<=t<t1 else f
# ---- blows and air
def jolt(f,q,t):
    if q<.02: return f
    H,W=f.shape[:2]; k=min(W,H)/1080; r=np.random.default_rng(int(t*24)+5); z=1+.022*q; return cv2.warpAffine(f,f32([[z,0,r.normal(0,14)*q*k-(z-1)*W/2],[0,z,r.normal(0,14)*q*k-(z-1)*H/2]]),(W,H),borderMode=cv2.BORDER_REFLECT)
def bloom(f,m,amt=.8,r=60):
    """m: 0..1 map of what shines."""
    H,W=f.shape[:2]; k=min(W,H)/1080; s=cv2.resize(m,(W//8,H//8),interpolation=cv2.INTER_AREA); g=cv2.GaussianBlur(s,(0,0),r*k/8)+.6*cv2.GaussianBlur(s,(0,0),r*k/24)+.5*cv2.GaussianBlur(s,(0,0),r*k/2.6); g=np.clip(cv2.resize(g,(W,H))*amt,0,1)[...,None]; return u8(f+(f32([255,250,238])-f)*g*(1-.0*g))
def grade(f,t,vig=.45,tint=(1.,.985,.955),grain=3.,gain=1.,c=(.5,.5)):
    H,W=f.shape[:2]; y,x=np.mgrid[:36,:64].astype(f32); q=1-vig*np.clip(((x/63-c[0])**2*1.6+(y/35-c[1])**2*1.6)*1.8-.18,0,1); q=cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC)[...,None]; g=np.random.default_rng(int(t*12)+11).normal(0,grain,(H//2+1,W//2+1)).astype(f32); g=cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]; return u8(f.astype(f32)*q*f32(tint)*gain+g)
def flakes(f,P,sizes,ang,br,k):
    """Ash: a handful of small white strokes, each with its own angle."""
    o=np.zeros(f.shape[:2],f32)
    for (x,y),s,a,b in zip(P,sizes,ang,br):
        if s*k<.35 or not(-50<x<f.shape[1]+50 and -50<y<f.shape[0]+50): continue
        dx,dy=math.cos(a)*s*k,math.sin(a)*s*k; cv2.line(o,(int((x-dx)*8),int((y-dy)*8)),(int((x+dx)*8),int((y+dy)*8)),float(b),max(1,int(s*k*.55)),cv2.LINE_AA,3)
    g=cv2.GaussianBlur(cv2.resize(o,(f.shape[1]//4,f.shape[0]//4),interpolation=cv2.INTER_AREA),(0,0),4*k)*1.3; g=np.clip(cv2.resize(g,(f.shape[1],f.shape[0])),0,.55)[...,None]; q=f.astype(f32); q+=(f32([255,250,236])-q)*g; o=np.clip(o,0,1)[...,None]; return u8(q*(1-o)+f32([255,253,246])*o)
def ribbon(f,path,t,n=420,width=.05,size=5.,seed=3,speed=.10,a0=0.,a1=1.):
    """What is left of her, always a little way ahead of him. path: fractions of the picture."""
    H,W=f.shape[:2]; k=min(W,H)/1080; g=np.random.default_rng(seed); P=np.array(path,float)*(W,H); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; L/=L[-1]; u=(g.random(n)+t*speed*g.uniform(.7,1.4,n))%1; u=a0+(a1-a0)*u; o=g.normal(0,1,n)*(.4+.6*np.sin(np.pi*np.clip(u,0,1))); Q=np.stack([np.interp(u,L,P[:,i]) for i in (0,1)],1); d=np.stack([np.interp(np.clip(u+.02,0,1),L,P[:,i])-np.interp(np.clip(u-.02,0,1),L,P[:,i]) for i in (0,1)],1); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-6; w=min(W,H)*width; Q+=np.stack([-d[:,1],d[:,0]],1)*(o*w)[:,None]+np.stack([np.sin(t*2+g.uniform(0,6,n)),np.cos(t*1.7+g.uniform(0,6,n))],1)*w*.14
    return flakes(f,Q,g.uniform(.6,1.5,n)*size*np.exp(-o*o*.35)*(1-.45*u)*np.clip(np.minimum(u-a0,a1-u)*14,0,1),np.arctan2(d[:,1],d[:,0])+g.normal(0,.7,n)+t*g.normal(0,2,n),g.uniform(.6,1,n),k)
def down(f,W,H): return cv2.resize(f,(W,H),interpolation=cv2.INTER_AREA) if f.shape[:2]!=(H,W) else f
