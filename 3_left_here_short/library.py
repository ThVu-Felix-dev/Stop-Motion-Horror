"""Every surface in LEFT HERE is made of people. This builds them once and keeps them in build/lib.npz."""
import os; from faces import *; import faces as F0
D=os.path.dirname(os.path.abspath(__file__)); IDN=18; PH=4                 # 18 people, each: mouth low / half / full, and awake
def cap(h,ax,ay,bx,by,ra,rb,z=0.):
    dx,dy=bx-ax,by-ay; t=np.clip(((u0-ax)*dx+(v0-ay)*dy)/(dx*dx+dy*dy+1e-9),0,1); d=np.hypot(u0-ax-t*dx,v0-ay-t*dy); r=ra+(rb-ra)*t; q=r*r-d*d; return np.maximum(h,np.where(q>0,z+np.sqrt(np.maximum(q,0)),-9))
def arm(seed,grab=0.):
    r=np.random.default_rng(seed); h=np.full((FH,FW),-9,np.float32); n=lambda s:r.normal(0,s); wx=n(.10); h=cap(h,n(.12),1.75,wx,-.10,.23,.135); h=cap(h,wx,-.08,wx,-.30,.150,.165)
    for i,(a,l) in enumerate(((-.62,.44),(-.26,.60),(.02,.66),(.28,.60))):
        a+=n(.09); bx,by=wx+a*.46,-.52+abs(a)*.12; h=cap(h,wx+a*.20,-.20,bx,by,.120,.098); c=r.uniform(.72,1.05)*(1-.45*grab); px,py=bx,by; an=a*.75+n(.08)
        for j,(q,w) in enumerate(((.46,.070),(.32,.060),(.26,.050))): L=l*q*(c if j else 1); nx,ny=px+math.sin(an)*L,py-math.cos(an)*L; h=cap(h,px,py,nx,ny,w*1.18,w*1.02,.02+.02*j+.05*grab*j); h=np.maximum(h,np.where(np.hypot(u0-nx,v0-ny)<w*1.2,.02+.02*j+.05*grab*j+np.sqrt(np.maximum((w*1.12)**2-(u0-nx)**2-(v0-ny)**2,0)),-9)); px,py=nx,ny; an+=n(.22)+a*.25*(1-c)*3-grab*.25*np.sign(a)
    s=r.choice([-1,1]); h=cap(h,wx+s*.13,-.22,wx+s*.34,-.44,.105,.085,.03); h=cap(h,wx+s*.34,-.44,wx+s*(.40+n(.03)),-.68,.080,.064,.05)
    b=h<-5; t=np.where(b,0,h); t+=.022*np.exp(-((u0-wx-.05*np.sin(v0*4+seed))/.022)**2)*(v0>-.1)*(v0<1.3)+.016*np.exp(-((u0-wx+.09+.05*np.sin(v0*3+seed))/.018)**2)*(v0>-.2); t+=.004*smooth(6,r)+.010*smooth(26,r); t=cv2.GaussianBlur(t.astype(np.float32),(0,0),2.0); t[b]=-9; return t,np.zeros((FH,FW),np.float32)
def statue(seed,turn):
    """A robe as tall as a cathedral, and where the face should be, nothing at all."""
    r=np.random.default_rng(seed); u,v=u0,v0; w=np.interp(v,[-1.6,-1.18,-.98,-.80,-.55,.2,1.0,1.6],[.02,.10,.20,.46,.52,.50,.62,.80]).astype(np.float32); q=np.where(v>-1.0,1-(np.abs(u)/w)**2.4,0); h=.42*np.sqrt(np.clip(q,0,1)); k=ss(-.85,.2,v)
    fo=u/w*7.5+.7*np.sin(v*2.1+seed)+1.6*turn*(1-k)*.4; h+=k*(.050*np.sin(fo*2)+.030*np.sin(fo*4.3+v*3)); h+=.05*np.exp(-((np.abs(u)-.44+.12*(v+.2)**2)/.07)**2)*ss(-.8,-.6,v)*ss(.5,.1,v)
    for s in (-1,1): h=np.maximum(h,np.where(v>-.70,.30+.20*np.exp(-(((u-s*(.33-.26*np.clip((v+.65)/.75,0,1)))/.13)**2))-.5*np.clip(np.abs(v+.28)-.42,0,9),-9)*ss(-9,0,q)+np.where(q>0,0,-9))
    hx=.10*turn; hd=1-((u-hx)/.185)**2-((v+1.17)/.255)**2; hood=1-((u-hx*.6)/.265)**2-((v+1.15)/.345)**2; h=np.maximum(h,np.where(hood>0,.30+.24*np.sqrt(np.clip(hood,0,1)),-9)); inn=1-((u-hx)/.190)**2-((v+1.135)/.262)**2; fz=.20+.30*np.sqrt(np.clip(hd,0,1)); h=np.where(inn>0,np.where(hd>0,fz,.16),h); h+=np.where((hood>0)&(inn<=0),.012*np.sin(np.arctan2(v+1.15,u)*24),0)
    hands=1-(u/.13)**2-((v+.02)/.11)**2; h=np.where(hands>0,np.maximum(h,.52+.10*np.sqrt(np.clip(hands,0,1))+.012*np.sin(u*90)),h); h+=.004*smooth(6,r)+.008*smooth(30,r); b=(q<=.004)&(hood<=0); h=cv2.GaussianBlur(h.astype(np.float32),(0,0),1.6); h[b]=-9; dk=np.where((inn>0)&(hd<=.03),.75,0).astype(np.float32); return h,cv2.GaussianBlur(dk,(0,0),3)
def her(pain,open_=0.):
    """Soft, young, no lines. pain 1: the only way he has been able to see her. pain 0: how she was."""
    k=dict(warp=0,lean=0,dy=0,dx=0,soft=1-.35*pain,hair=1,nl=.22,mx=0,drip=3 if pain>.8 else 0,sock=.17+.06*pain,gaunt=.0+.10*pain,ang=.06+.40*pain,mh=.09+.24*pain,mw=.17)
    if pain<.5: k['lips']=1-2*pain
    return face(77,mo=.10+.80*pain,eye='open' if open_>.5 else 'shut',**k)
def him(pain,open_=0.):
    kw=dict(lips=.7) if pain<.5 else {}
    h,dk=face(31,mo=.03+.75*pain,eye='shut' if open_<.5 else 'open',warp=0,lean=0,dy=0,dx=0,ang=.16+.28*pain,gaunt=.16,mw=.21,mh=.07+.26*pain,nl=.29,mx=0,drip=2 if pain>.8 else 0,**kw); m=h>-5; a=np.abs(u0); y=.29+.13+.20*np.clip(a-.03,0,1)**1.3; mu=np.exp(-((v0-y)/.050)**4)*ss(.30,.16,a); h=np.where(m,h+mu*(.072+.008*np.sin(a*90+v0*30)),-9); return h.astype(np.float32),dk*(1-mu)
NAMES={}
def build(path):
    E=['hollow','shut','open','hollow','shut','none','hollow','shut','hollow']; L=[]; r=np.random.default_rng(1)
    def add(n,x): NAMES[n]=len(L); L.append((x[0].astype(np.float16),(np.clip(x[1],0,1)*255).astype(np.uint8)))
    for i in range(IDN):
        mo=float(np.clip(r.choice([.55,1.0,1.25,.8,1.0])+r.normal(0,.08),.3,1.45)); dr=int(r.integers(0,4)); e=E[i%len(E)]
        for p,k in enumerate((.12,.55,1.0)): add(f'f{i}_{p}',face(100+i,mo=mo*k,eye=e,drip=dr))
        add(f'f{i}_3',face(100+i,mo=mo*.5,eye='open',drip=dr))
    for i in range(8): add(f'arm{i}_0',arm(40+i)); add(f'arm{i}_1',arm(40+i,1.))
    for i in range(3):
        for k,t in enumerate((-1.,0.,1.)): add(f'st{i}_{k}',statue(60+i,t))
    for n,a in (('her_pain',(1.,)),('her_half',(.5,)),('her_calm',(0.,)),('her_open',(0.,1.))): add(n,her(*a))
    for n,a in (('him_pain',(1.,)),('him_half',(.5,)),('him_calm',(0.,)),('him_open',(0.,1.))): add(n,him(*a))
    g=face(9,mo=1.25,eye='hollow',giant=True,mh=.44,mw=.31,ang=.55,gaunt=.24,sock=.34,warp=0,lean=0); add('giant',g); add('giant_shut',face(9,mo=1.25,eye='hollow',giant=True,mh=.075,mw=.30,ang=.45,gaunt=.24,sock=.34,warp=0,lean=0))
    os.makedirs(os.path.dirname(path),exist_ok=True); np.savez(path+'.tmp.npz',h=np.stack([a for a,_ in L]),d=np.stack([b for _,b in L]),n=np.array(list(NAMES))); os.replace(path+'.tmp.npz',path)
def load():
    p=D+'/build/lib.npz'
    if not os.path.exists(p): build(p)
    z=np.load(p); return z['h'].astype(np.float32),z['d'].astype(np.float32)/255,{str(n):i for i,n in enumerate(z['n'])}
if __name__=='__main__':
    import sys
    if '-f' in sys.argv and os.path.exists(D+'/build/lib.npz'): os.remove(D+'/build/lib.npz')
    H,K,N=load(); o=[]
    for n in ('f0_0','f0_2','f3_3','arm1_0','arm1_1','st0_0','st1_1','st2_2','her_pain','her_half','her_calm','her_open','him_pain','him_calm','him_open','giant_shut'):
        h=H[N[n]]; b=h<-5; z=np.where(b,0,h)*300; gy,gx=np.gradient(z); o.append(np.where(b,30,np.clip((gx*.5+gy*.62+.6)/np.sqrt(gx**2+gy**2+1)*235*(1-.85*K[N[n]]),0,255)).astype(np.uint8)[::3,::3])
    cv2.imwrite(D+'/build/lib.jpg',np.vstack([np.hstack(o[:8]),np.hstack(o[8:])])); print(len(N))
