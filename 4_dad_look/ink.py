"""Words, blows, light, grain, crayon."""
import os, math, numpy as np, cv2; from PIL import Image, ImageDraw, ImageFont; D=os.path.dirname(os.path.abspath(__file__)); f32=np.float32
HAND,BOOK=D+'/fonts/ReenieBeanie.ttf',D+'/fonts/IMFeENrm28P.ttf'; CREAM,INK,GOLD=(243,238,226),(13,12,11),(250,196,60)
E=lambda t,a,b:(lambda v:v*v*(3-2*v))(min(1.,max(0.,(t-a)/(b-a)))); mix=lambda a,b,u:a+(b-a)*u; u8=lambda f:np.clip(f,0,255).astype(np.uint8)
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
def jolt(f,q,t):
    if q<.02: return f
    H,W=f.shape[:2]; k=min(W,H)/1080; r=np.random.default_rng(int(t*24)+5); z=1+.022*q; return cv2.warpAffine(f,f32([[z,0,r.normal(0,14)*q*k-(z-1)*W/2],[0,z,r.normal(0,14)*q*k-(z-1)*H/2]]),(W,H),borderMode=cv2.BORDER_REFLECT)
def grade(f,t,vig=.45,tint=(1.,.985,.955),grain=3.,gain=1.,c=(.5,.5)):
    H,W=f.shape[:2]; y,x=np.mgrid[:36,:64].astype(f32); q=1-vig*np.clip(((x/63-c[0])**2*1.6+(y/35-c[1])**2*1.6)*1.8-.18,0,1); q=cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC)[...,None]; g=np.random.default_rng(int(t*12)+11).normal(0,grain,(H//2+1,W//2+1)).astype(f32); g=cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]; return u8(f.astype(f32)*q*f32(tint)*gain+g)

def glow(f,m):
    """The phone breathes cold into the air, she breathes yellow."""
    H,W=f.shape[:2]; k=W/1080; q=cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA).astype(f32); a=np.clip(q[...,2]-q[...,0]-20,0,70)/70+(cv2.resize((m==250).astype(f32),(W//4,H//4),interpolation=cv2.INTER_AREA)); y=np.clip(q[...,0]-q[...,2]-60,0,140)/140; w=np.clip(q.min(2)-205,0,40)/40
    B=lambda x,s:cv2.GaussianBlur(x,(0,0),s*k)[...,None]; g=B(a,15)*f32([16,40,62])+B(a,55)*f32([8,24,40])+B(y,12)*f32([60,42,8])+B(y,50)*f32([38,26,4])+B(w,16)*f32([44,40,32]); g=cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR); x=f.astype(f32)/255*1.50; x=x/(1+.16*x*x); x=np.where(x<.5,x*(.82+.36*x),x)*255; return u8(x+g)
def lens(f,d,focus,amt):
    """Only one thing at a time is sharp."""
    if amt<=0: return f
    H,W=f.shape[:2]; k=W/1080; c=np.clip(np.abs(1/np.maximum(d,.05)-1/focus)*amt,0,1); c=cv2.GaussianBlur(c,(0,0),3*k+.3); a=cv2.GaussianBlur(f,(0,0),2.6*k+.2); h=cv2.resize(f,(W//2,H//2),interpolation=cv2.INTER_AREA); b=cv2.resize(cv2.GaussianBlur(h,(0,0),3.6*k+.2),(W,H)); u=np.clip(c*2,0,1)[...,None]; v=np.clip(c*2-1,0,1)[...,None]; x=f*(1-u)+a*u; return u8(x*(1-v)+b*v)
def strokes(f,x,y,z,s,ang,br,dep,col,size,soft=1.):
    """Crayon marks in real space: hidden by what stands in front of them. size is metres."""
    H,W=f.shape[:2]; o=np.zeros((H,W),f32)
    for a,b,c,q,g,l in zip(x,y,z,s,ang,br):
        if not(-40<a<W+40 and -40<b<H+40) or c>1e8: continue
        i,j=min(H-1,max(0,int(b))),min(W-1,max(0,int(a)))
        if dep[i,j]<c-.05: continue
        r=max(.5,size*q); r=min(r,W*.011); dx,dy=math.cos(g)*r,math.sin(g)*r; cv2.line(o,(int((a-dx)*8),int((b-dy)*8)),(int((a+dx)*8),int((b+dy)*8)),float(l)*min(1,r*1.2),max(1,int(r*.42)),cv2.LINE_AA,3)
    if o.max()<=0: return f
    k=W/1080; h=cv2.resize(cv2.GaussianBlur(cv2.resize(o,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),4*k+.3),(W,H))*1.5*soft; a=np.clip(o,0,1)[...,None]; q=f.astype(f32); q=q*(1-a)+f32(col)*a; return u8(q+np.clip(h,0,.8)[...,None]*f32(col)*.7)
