"""The last forty seconds. Nothing happens in them, and that is the point."""
from dad import *; import dad as F2
from PIL import Image,ImageDraw,ImageFont
from props import line,hatch
T0=42.05; END=26*B
hi('DAD2','x_dad2',((1355,303),(1361,309,602,1052)),'dad_2'); hi('DAD3','x_dad3',((1986,293),(1992,299,603,1062)),'dad_3')
LG.clear()
CE=[(45.0,(.0005,-.001,.05)),(47.9,(.0,-.002,.085)),(50.3,(.004,-.006,.125)),(52.6,(-.012,.004,.150)),(55.6,(-.088,.205,.375)),(57.6,(-.092,.210,.392)),(60.3,(.052,.026,.300)),(62.6,(.0775,.080,.468)),(78.6,(.0775,.076,.455)),(83.6,(.004,-.002,.110)),(86.67,(.008,.0,.082))]
def ecam(t): return tuple(spline(t,[(a,p[i]) for a,p in CE]) for i in range(3))
def father(f,t,x,y,s):
    f=shadow(f,x,y-14*s,215*s,38*s,.62); L=[(0,'2'),(49.0,'3'),(59.5,'2'),(80.2,'3')]; hr=s/S*2>1.25*.5*Q*2
    for i,(q,n) in enumerate(L):
        if i+1<len(L) and t>L[i+1][0]+.6: continue
        a=1. if i==0 else E(t,q,q+.42)
        if a>0: f=draw(f,'DAD'+n if hr else 'dad_'+n,x+(.5*s if n=='3' else 0),y,s,warp=dadwarp(t,-.5*bump(t,49.1,.7)+.5*bump(t,59.4,.7)+.4*bump(t,79.9,.7)),al=a,tint=(.73,.75,.77))
    return f
def endroom(t,c):
    X,Y=box(c); f=interior(c,X.astype(f32),Y.astype(f32)); dof=4.5*E(c[2],.20,.44)
    if dof>.3: s=cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA); f=cv2.resize(cv2.GaussianBlur(s,(0,0),dof*Q),(W,H))
    f=F1.onrug(f,c,E(t,45.0,46.2)); lp=scr(746,752,1.,c); px,py,ps=ground(566,1332,c); k=ps/S; phx,phy=px/S,(py-470*ps)/S; fk=.93+.07*sin(t*23)*sin(t*7.1); f=father(f,t,px,py,ps)
    gh=E(t,81.2,82.4)*(1-E(t,83.9,85.3))
    if gh>0: x,y,s=ground(222,1362,c); g=draw(f.copy(),'g20_2',x,y,s,warp=girlwarp(t,.6)); f=over(f,g*1.08+6,(.62*gh*(.95+.05*sin(t*5))*(1-.85*sm(by,980,1360)))[...,None])
    on=(1-E(t,47.55,47.72))+E(t,60.15,60.5)*(1-E(t,80.7,81.0)); near=E(c[2],.15,.42); q=E(t,45.,47.); rx=(CX+F*(-.104-c[0])/(.700-c[2])); ry=(CY+F*(HF-c[1])/(.700-c[2])); dk=1/(1-c[2]/.7); dd=E(t,50.2,53.)*(1-.55*E(t,58.,61.))*(1-E(t,84.4,86.))
    lo=1-.42*E(t,47.6,49.5); f=light(f,np.array((.33,.33,.34))*(1-.30*q)*(1-.12*near),[(lp[0]/S,lp[1]/S,330*(1+near),420*(1+near),(.42*lo,.68*lo,.88*lo)),(phx,phy,420*k,620*k,(.17*q,.11*q,.07*q)),(phx,phy-55*k,105*k,165*k,tuple(np.array((1.55,1.08,.52))*(.60+.10*near)*on*fk)),(rx,ry-40,150*dk,190*dk,(.34*dd,.46*dd,.56*dd))]); return motes(f,t,46,1,.32)
# ---------- his telephone: everything she ever asked, and everything he ever answered
PW_,PH_=int(900*Q),int(1440*Q); K_=Q
def font(z): return ImageFont.truetype(HAND,int(z*K_))
FB=font(96); FS=font(52)
def paper(h,w,c,seed): n=cv2.resize(nz(max(8,h//3),max(8,w//3),40,seed),(w,h)); return np.clip(f32(c)*(1+.03*n[...,None]),0,255)
def bubble(txt,mine,seed,pic=None):
    """Drawn by hand like everything else. Hers are yellow."""
    m=int(34*K_); f=FB
    if pic is None: ls=txt.split('\n'); w=int(max(f.getlength(l) for l in ls))+2*m; h=int(len(ls)*78*K_)+int(40*K_)
    else: w,h=int(430*K_),int(318*K_)
    p=12; o=np.zeros((h+2*p,w+2*p,4),f32); r=int(38*K_); P=[]
    for cx,cy,a in((p+r,p+r,pi),(p+w-r,p+r,1.5*pi),(p+w-r,p+h-r,0),(p+r,p+h-r,.5*pi)): P+=[(cx+r*cos(a+q),cy+r*sin(a+q)) for q in np.linspace(0,pi/2,9)]
    a=np.zeros(o.shape[:2],np.uint8); cv2.fillPoly(a,[np.int32(np.array(P)*16)],255,cv2.LINE_AA,4); col=(92,206,250) if not mine else (224,212,196); im=paper(o.shape[0],o.shape[1],col,seed).astype(np.uint8)
    if pic is not None: q=cv2.resize(PAPER,(w-int(28*K_),h-int(28*K_)),interpolation=cv2.INTER_AREA); y0=x0=p+int(14*K_); im=im.copy(); im[y0:y0+q.shape[0],x0:x0+q.shape[1]]=q
    else:
        I=Image.fromarray(im[...,::-1].copy()); d=ImageDraw.Draw(I); [d.text((p+m,p+int(20*K_)+(i+.5)*78*K_),l,font=f,fill=(26,24,28),anchor='lm',stroke_width=max(1,int(1.2*K_))) for i,l in enumerate(ls)]; im=np.array(I)[...,::-1].copy()
    line(im,P,3.4*K_,(26,24,28),closed=True); a=np.maximum(a,(cv2.GaussianBlur((np.abs(im.astype(int)-paper(im.shape[0],im.shape[1],col,seed)).max(2)>90).astype(f32),(0,0),.8)*255*(a>0)).astype(np.uint8)); o[...,:3]=im; o[...,3]=a; return o
def stick(d,o,x,y,k=1.,al=1.):
    if k!=1.: o=cv2.resize(o,None,fx=k,fy=k,interpolation=cv2.INTER_LINEAR)
    h,w=o.shape[:2]; x,y=int(round(x)),int(round(y)); y0,y1,x0,x1=max(0,y),min(d.shape[0],y+h),max(0,x),min(d.shape[1],x+w)
    if y1>y0 and x1>x0: s=o[y0-y:y1-y,x0-x:x1-x]; a=s[...,3:]/255*al; d[y0:y1,x0:x1]=d[y0:y1,x0:x1]*(1-a)+s[...,:3]*a
MSG="I miss you, daughter!"
TS,TE,SEND,SEEN,DOTS,REPLY=66.3,69.6,70.45,71.5,72.4,75.0
OLD=[('My show is tonight, Dad',0,63.),('In a minute',1,63.),('My train leaves at six',0,63.),('In a minute',1,63.),('Dad?',0,63.),(None,1,65.25),(MSG,1,SEND),('In a minute, Dad',0,REPLY)]
BB=[bubble(t or '',m,20+i,pic=True if t is None else None) for i,(t,m,_) in enumerate(OLD)]
YS=[]; _y=int(34*K_)
for i,b in enumerate(BB): YS.append(_y); _y+=b.shape[0]+int((14 if i in(0,2) else 40)*K_)
_f=cv2.imread('img/x_g61.png'); _f=_f[(480-145)*4:(480-145)*4+900,(1062-822)*4-430:(1062-822)*4+470] if _f is not None else None
def face():
    z=int(104*K_); i=np.full((900,900,3),215,np.uint8); s=SP['G1']['i']; h=s.shape[0]; cy=int(300*4*1.); cx=int(SP['G1']['ax']*4); c=s[cy-450:cy+450,max(0,cx-450):cx+450]; c=cv2.resize(c,(900,900)); a=c[...,3:]/255; i=(i*(1-a)+c[...,:3]).clip(0,255).astype(np.uint8); i=cv2.resize(i,(z,z),interpolation=cv2.INTER_AREA); a=np.zeros((z,z),np.uint8); cv2.circle(a,(z//2,z//2),z//2-3,255,-1,cv2.LINE_AA); cv2.circle(i,(z//2,z//2),z//2-4,(26,24,28),max(1,int(4*K_)),cv2.LINE_AA); return np.dstack([i,a]).astype(f32)
FACE=face(); WALLP=np.clip(hatch(np.full((PH_,PW_),.80,f32)+.10*nz(PH_,PW_,260,5)-.10*(np.mgrid[0:PH_,0:PW_][0]/PH_).astype(f32),1.25*K_,77,paper=(222,206,188),ink=(150,130,112)),0,255)
def screen(t):
    d=WALLP.copy(); hh=int(150*K_); ih=int(132*K_); bot=PH_-ih; view=bot-hh
    target=lambda n:max(0,YS[n]+BB[n].shape[0]+int(56*K_)-view)
    sc=target(2)*0+spline(t,[(61.5,0),(62.9,0),(64.7,target(4)),(65.3,target(4)),(65.9,target(5)),(SEND-.02,target(5)),(SEND+.5,target(6)),(DOTS-.1,target(6)),(DOTS+.4,target(6)+130*K_),(REPLY-.05,target(6)+130*K_),(REPLY+.35,target(7))])
    for i,(tx,m,q) in enumerate(OLD):
        if t<q: continue
        a=E(t,q,q+.22) if q>63.5 else 1.; o=BB[i]; y=hh+YS[i]-sc; x=(PW_-o.shape[1]-24*K_) if m else 24*K_; k=.86+.14*a if a<1 else 1.
        if -o.shape[0]<y-hh<view+40: stick(d,o,x+(o.shape[1]*(1-k) if m else 0),y+(1-a)*50*K_,k,a)
    I=None; lab=[]
    if t>SEEN: lab.append(('Delivered',PW_-40*K_,hh+YS[6]+BB[6].shape[0]-sc+20*K_,'rm',E(t,SEEN,SEEN+.3)))
    if DOTS<t<REPLY:
        w,h=int(170*K_),int(92*K_); y=hh+YS[7]-sc+6*K_; a=E(t,DOTS,DOTS+.25)*(1-E(t,73.35,73.5)+E(t,73.95,74.1)); o=np.zeros((h+8,w+8,4),f32); o[...,:3]=(92,206,250); m=np.zeros(o.shape[:2],np.uint8); cv2.ellipse(m,(h//2+4,h//2+4),(h//2,h//2),0,0,360,255,-1,cv2.LINE_AA); cv2.ellipse(m,(w-h//2+4,h//2+4),(h//2,h//2),0,0,360,255,-1,cv2.LINE_AA); cv2.rectangle(m,(h//2+4,4),(w-h//2+4,h+4),255,-1); o[...,3]=m
        q=o[...,:3].copy().astype(np.uint8)
        for j in range(3): cv2.circle(q,(int(w*(.28+.22*j))+4,int(h/2+4-9*K_*max(0,sin(t*5.2-j*.9)))),int(11*K_),(26,24,28),-1,cv2.LINE_AA)
        o[...,:3]=q; stick(d,o,24*K_,y,1.,max(0,min(1,a)))
    top=paper(hh,PW_,(214,198,180),9); d[:hh]=top; d[bot:]=paper(ih,PW_,(206,190,172),10); stick(d,FACE,36*K_,(hh-104*K_)/2)
    im=np.clip(d,0,255).astype(np.uint8); line(im,[(0,hh),(PW_,hh)],3.4*K_,(30,28,32)); line(im,[(0,bot),(PW_,bot)],3.4*K_,(30,28,32)); bx=[(30*K_,bot+22*K_),(PW_-130*K_,bot+22*K_),(PW_-130*K_,PH_-24*K_),(30*K_,PH_-24*K_)]; cv2.fillPoly(im,[np.int32(bx)],(238,230,220)); line(im,bx,2.6*K_,(40,36,40),closed=True)
    on=t<SEND and t>TS; c=(60,170,240) if on else (170,160,150); cx,cy=int(PW_-66*K_),int(bot+ih/2); cv2.circle(im,(cx,cy),int((40-5*bump(t,SEND,.12))*K_),c,-1,cv2.LINE_AA); cv2.circle(im,(cx,cy),int(40*K_),(30,28,32),max(1,int(3*K_)),cv2.LINE_AA); line(im,[(cx-14*K_,cy+16*K_),(cx+16*K_,cy),(cx-14*K_,cy-16*K_)],4*K_,(30,28,32))
    I=Image.fromarray(im[...,::-1].copy()); g=ImageDraw.Draw(I); g.text((168*K_,hh/2),'My little girl',font=font(82),fill=(28,26,30),anchor='lm',stroke_width=max(1,int(1.4*K_)))
    s=''
    if TS-.0<=t<SEND: s=MSG[:int(np.searchsorted(KEYS,t,'right'))]
    x=52*K_; g.text((x,bot+ih/2),s,font=FB,fill=(28,26,30),anchor='lm',stroke_width=max(1,int(1.2*K_)))
    if t<SEND and (t*1.7)%1<.55 or TS<t<TE: q=x+FB.getlength(s)+5*K_; g.line([(q,bot+36*K_),(q,PH_-38*K_)],fill=(40,110,220),width=max(2,int(5*K_)))
    out=np.array(I)[...,::-1].astype(f32)
    if lab: Z=Image.fromarray(out.clip(0,255).astype(np.uint8)[...,::-1].copy()); g=ImageDraw.Draw(Z); [g.text((x,y),s,font=FS,fill=(70,62,70),anchor=an,stroke_width=1) for s,x,y,an,a in lab]; out=over(out,np.array(Z)[...,::-1].astype(f32),f32([lab[0][4]]))
    return out
_r=np.random.default_rng(12); _d=np.array([1.]*len(MSG)); _d[2]=2.2; _d[7]=2.; _d[11]=3.6; _d+=_r.uniform(-.35,.45,len(MSG)); KEYS=TS+np.cumsum(_d)/_d.sum()*(TE-TS)
_pm=None
def phone(t,bg):
    """Close enough to read. Kept above the place where the app puts its own words."""
    global _pm
    s=screen(t); k=.955+.022*E(t,62.,79.); w,h=PW_*k,PH_*k; cx,cy=W*.5+3*Q*sin(t*.9),H*.455+4*Q*sin(t*.7); r=.012*sin(t*.55)-.006
    f=bg*.42; b=26*Q; M=lambda ex:np.array([[cx+u*cos(r)-v*sin(r),cy+u*sin(r)+v*cos(r)] for u,v in((-w/2-ex,-h/2-ex*2.2),(w/2+ex,-h/2-ex*2.2),(w/2+ex,h/2+ex*2.2),(-w/2-ex,h/2+ex*2.2))],f32)
    gl=np.exp(-(np.maximum(np.abs(gx-cx)-w/2,0)**2+np.maximum(np.abs(gy-cy)-h/2,0)**2)/(170*Q)**2); f=f+(gl*46)[...,None]*f32((1.25,.95,.62))
    def rr(P,rad): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.int32(P*16)],255,cv2.LINE_AA,4); z=int(rad)*2+1; e=cv2.erode(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(z,z))); return fl(cv2.dilate(e,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(z,z))))[...,None]/255
    m=rr(M(b+5*Q),64*Q); f=f*(1-m)+f32((10,9,9))*m; m=rr(M(b),60*Q); f=f*(1-m)+f32((62,56,54))*(.8+.25*(gx/W))[...,None]*m
    P=M(0); A=cv2.getPerspectiveTransform(f32([(0,0),(PW_,0),(PW_,PH_),(0,PH_)]),P); c=cv2.warpPerspective(s,A,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); m=rr(P,40*Q); fk=.97+.03*sin(t*21)*sin(t*6.3); return f*(1-m)+c*fk*f32((1.0,.955,.89))*m
def door(t):
    u=t-T0; g=min(1.,E(t,42.35,45.15)); oz=.02+.875*g**1.15; c=(-.0052*g,.111*g,oz); f=doorview(t,c,1); f=doorlayer(f,c); f=light(f,np.array((.62,.60,.60))*(1-g)+1.05*g,[(425,1300,300,260,np.array((.10,.22,.34))*(1-g)),(470,800,300,380,np.array((.16,.12,.06))*(1-g))]); r=np.random.default_rng(31)
    for j in range(26):
        a=r.uniform(0,6.3); q=u*r.uniform(.18,.4); e=r.random(); k=E(u,0,.15)*(1-E(u,.6+1.5*e,1.5+1.6*e)); x=W*(.44+.13*r.normal()+.05*sin(u*2.4+a)); y=H*(.82-.28*q-.10*r.random()); col=((70,205,255),(230,220,90),(235,120,215))[j%3]; z=r.uniform(2.2,5.5)
        if k>0: f=lampglow(f,x,y,z*S,1.2*k,col)
    return finish(f,t)*E(t,T0,T0+.35)
def ending(t):
    if t<45.0: return np.clip(door(t),0,255).astype(np.uint8)
    c=ecam(t); q=E(t,62.35,62.85)*(1-E(t,78.95,79.6)); f=endroom(t,c) if q<1 else endroom(62.9,ecam(62.9)) if False else endroom(t,c)
    if q>0: s=cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA); f=over(f,phone(t,cv2.resize(cv2.GaussianBlur(s,(0,0),7*Q),(W,H))),f32([q]))
    f=finish(f,t,1-.97*E(t,85.3,86.5)); return over(fl(np.clip(door(t),0,255)),fl(f),f32([E(t,45.0,45.25)])).astype(np.uint8) if t<45.25 else f
F2.N=int(round(END*24)); _shot=F2.shot
def shot(t): t=t%END; return ending(t) if t>=T0 else _shot(t)
F2.shot=shot
if __name__=='__main__': F2.main()
