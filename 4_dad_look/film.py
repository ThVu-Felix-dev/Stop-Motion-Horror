"""DAD, LOOK. One chair, one father, one daughter. Forty seconds, twelve bars.
python film.py scene:t1,t2 ...   draws a test sheet"""
import sys; from look import *; from ink import *
B=10/3; SHOTS=[]; HEAD=np.array([0,1.24,.50])
def shot(n,bars,fps):
    def w(f): SHOTS.append((n,bars*B,fps,f)); return f
    return w
def path(t,*K):
    """A camera on a wire: (second, position, target, fov, roll). Hermite, so it never stops at a post."""
    T=[k[0] for k in K]; V=np.array([[*k[1],*k[2],k[3],k[4] if len(k)>4 else 0] for k in K],float); t=min(max(t,T[0]),T[-1]); i=min(max(np.searchsorted(T,t,side='right')-1,0),len(K)-2); h=T[i+1]-T[i]; u=(t-T[i])/h
    m=lambda j:np.zeros(8) if j in(0,len(K)-1) else (V[j+1]-V[j-1])/(T[j+1]-T[j-1]); a,b=m(i)*h,m(i+1)*h; q=(2*u**3-3*u*u+1)*V[i]+(u**3-2*u*u+u)*a+(-2*u**3+3*u*u)*V[i+1]+(u**3-u*u)*b; return q[:3],q[3:6],q[6],q[7]
def breath(t,k=1.): return np.array([math.sin(t*1.1)*.012+math.sin(t*2.7+1)*.005,math.sin(t*1.4+2)*.010,0])*k
def draw_(W,H,t,cam,focus=2.,dof=.5,vig=.42,T0=0.,**k):
    p,a,fov,roll=cam; c=Cam(W,H,p,a,roll,fov); f,m,d=look(c,**{**dict(NOW=t+T0,THUMB=(t+T0)*5),**k}); f=lens(f,d,focus,dof); return glow(f,m),m,d,c
def end(f,t,vig=.42): return grade(f,t,vig,grain=2.4)
def hers(f,s,x,y,t,t0,t1,size=150,cps=16): return say(f,s,x,y,size,GOLD,HAND,int((t-t0)*cps)+1,int(t*4),.10,1.3,1-E(t,t1-.25,t1)) if t0<=t<t1 else f
def his(f,s,x,y,t,t0,t1,size=112,cps=15): return say(f,s,x,y,size,CREAM,HAND,int((t-t0)*cps)+1,int(t*4)+7,.10,1.0,1-E(t,t1-.25,t1)) if t0<=t<t1 else f
def crayon(f,c,d,t,P,V,life,born,seed,size=.05,col=GOLD,br=1.):
    """P0 + V*age for every mark that is alive."""
    g=np.random.default_rng(seed); n=len(P); a=t-born; ok=(a>0)&(a<life); 
    if not ok.any(): return f
    a=a[ok]; q=P[ok]+V[ok]*a[:,None]+np.array([0,-.25,0])*a[:,None]**2; x,y,z,s=at(c,q); return strokes(f,x,y,z,s,g.uniform(0,6.3,n)[ok]+a*g.normal(0,2.5,n)[ok],br*g.uniform(.55,1,n)[ok]*np.clip((life[ok]-a)*2.5,0,1),d,col,size)
def motes(f,c,d,t,n=70,seed=4,box=((-2.4,.2,-2.4),(2.4,2.8,2.4)),col=(255,240,205),size=.006,br=.5):
    g=np.random.default_rng(seed); lo,hi=np.array(box[0]),np.array(box[1]); p=lo+(hi-lo)*((g.random((n,3))+t*g.normal(0,.018,(n,3)))%1); x,y,z,s=at(c,p); return strokes(f,x,y,z,s,g.uniform(0,6,n),br*(.35+.65*np.sin(t*g.uniform(.5,2,n)+g.uniform(0,6,n))**2),d,col,size,.6)
# ---------------------------------------------------------------- 1. she is five
KID=dict(GON=1,GAGE=5,PAPER=1)
@shot('ask',1,12)
def ask(t,W,H):
    r=E(t,.15,1.05); w=(1-r)*math.sin(t*17); on=E(t,0,.16)
    cam=path(t,(0,(-.20,1.20,-.10),(.0,1.25,.46),36,0),(.45,(-.05,1.22,-.42),(-.02,1.20,.40),38,0),(1.25,(.98,1.04,-1.80),(-.24,.80,.30),42,.0),(3.4,(1.10,.94,-1.98),(-.26,.76,.28),41,.012))
    hop=abs(math.sin(t*8.5))*.05*(1-E(t,2.2,2.6))*r; f,m,d,c=draw_(W,H,t,cam,mix(.6,2.1,E(t,.3,1.)),mix(.9,.34,E(t,.4,1.2)),PHONE=on,LAMP=.75*on,FILL=.24*on+.03,**KID,GX=mix(-2.5,-.70,r),GY=hop,GZ=mix(-1.3,-.10,r),GROT=mix(-1.1,-.75,r),STEP=w,GRX=.10,GRY=mix(-.5,.02,E(t,.7,1.2))+.03*math.sin(t*9),GRZ=-.75,GHY=.15-.10*E(t,2.4,3),GHP=-.1-.12*E(t,1.,1.4))
    f=motes(f,c,d,t); f=hers(f,'Dad, look!',.29,.300,t,.62,3.3,156); f=his(f,'In a minute',.72,.200,t,1.75,3.3,116); return end(f,t)
# ---------------------------------------------------------------- 2. the drawing gets up
def fly(s,**k):
    a,b=k['WYAW'],k['WPIT']; F=np.array([-math.sin(a)*math.cos(b),math.sin(b),-math.cos(a)*math.cos(b)]); p=np.array(k.pop('P'))+F*s; return dict(k,WON=1,WX=p[0],WY=p[1],WZ=p[2])
def rider(w,t,u=.24,**k): q=whale_at(w,u,0,-.05); s=math.sin(t*7); return dict(GON=1,GAGE=5,GX=q[0],GY=q[1],GZ=q[2],GROT=w['WYAW']+.15*math.sin(t*2),GLX=-.72,GLY=.62+.14*s,GLZ=0,GRX=.72,GRY=.62-.14*s,GRZ=0,GHP=-.10,PAPER=0,**k)
@shot('whale',1,24)
def whale_(t,W,H):
    o=E(t,0,.30); b=math.exp(-t*3.2); w=fly(mix(-15,5.5,1-(1-min(1,t/3.6))**1.6),P=(2.9,7.4,5.6),WYAW=.92,WPIT=.03,WROL=-.42+.10*math.sin(t),WS=19,WT=t*1.9+.2)
    cam=path(t,(0,(.55,.62,-2.5),(.0,1.5,.8),66,0),(1.2,(-.55,.44,-2.95),(.05,2.7,1.1),72,-.02),(3.4,(-1.35,.40,-2.85),(.05,3.1,1.3),74,-.05))
    f,m,d,c=draw_(W,H,t,cam,3.4,.10,T0=B,ROOF=max(.02,o),MOONL=1.15*o,LAMP=.45,FILL=.22,DEB=.12+1.0*(1-math.exp(-t*1.1)),**w,**rider(w,t))
    g=np.random.default_rng(5); n=420; born=np.sort(g.uniform(0,3.3,n)); P=np.array([whale_at(fly(mix(-15,5.5,1-(1-min(1,q/3.6))**1.6),P=(2.9,7.4,5.6),WYAW=.92,WPIT=.03,WROL=-.42,WS=19,WT=q*1.9),u,x,.2) for q,u,x in zip(born,g.uniform(.05,.95,n),g.normal(0,1.2,n))]); f=crayon(f,c,d,t,P,g.normal(0,.7,(n,3)),g.uniform(.5,1.6,n),born,6,.055)
    P2=np.stack([g.uniform(-3,3,260),np.full(260,3.),g.uniform(-2,2.6,260)],1); f=crayon(f,c,d,t,P2,g.normal(0,1.5,(260,3))+[0,1.4,0],g.uniform(.5,1.8,260),g.uniform(-.02,.25,260),8,.022,(235,230,218),.9)
    return end(jolt(f,1.5*b,t),t)
@shot('ride',1,24)
def ride(t,W,H):
    w=fly(t*1.5,P=(2.6,8.6,8.2),WYAW=1.10,WPIT=.16,WROL=-.10+.06*math.sin(t*1.3),WS=21,WT=t*1.9+3.6); g_=np.array(whale_at(w,.24)); z=t-0
    cam=path(t,(0,g_+[-4.2,1.2,-6.0],g_+[.6,.7,0],50,.05),(1.35,g_+[-5.8,2.5,-7.0],g_+[1.7,-4.6,-1.4],58,.02),(2.15,(-3.0,9.4,-7.2),(.0,1.2,.1),56,-.03),(2.80,(-1.2,4.3,-3.3),(.0,1.0,.3),52,.02),(3.4,(-.34,1.42,-.62),HEAD,40,0))
    f,m,d,c=draw_(W,H,t,cam,mix(9,1.2,E(t,2.4,3.3)),mix(.05,.5,E(t,2.8,3.3)),T0=2*B,ROOF=1,MOONL=1.12,LAMP=.6,FILL=.18,DEB=1.15,**w,**rider(w,t,GSM=1))
    g=np.random.default_rng(15); n=360; born=g.uniform(-1,3.3,n); P=np.array([whale_at(fly(q*1.5,P=(2.6,8.6,8.2),WYAW=1.10,WPIT=.16,WROL=-.10,WS=21,WT=q*1.9+3.6),u,x,.15) for q,u,x in zip(born,g.uniform(.05,.8,n),g.normal(0,.9,n))]); f=crayon(f,c,d,t,P,g.normal(0,.5,(n,3)),g.uniform(.6,1.8,n),born,16,.05); return end(f,t)
# ---------------------------------------------------------------- 3. she is ten
TEN=dict(GON=1,GAGE=10); UP=dict(GLX=-.50,GLY=.80,GLZ=-.12,GRX=.50,GRY=.80,GRZ=-.12)
@shot('ask2',1,12)
def ask2(t,W,H):
    r=E(t,.3,1.2); s=E(t,1.2,1.5); cam=path(t,(0,(-.34,1.42,-.62),HEAD,40,0),(1.15,(1.35,1.62,.62),(-.05,1.15,-.6),50,.0),(3.4,(1.0,1.74,1.98),(-.14,1.02,-1.0),47,.01)); sway=math.sin(t*5)*.05
    f,m,d,c=draw_(W,H,t,cam,mix(1.2,3.0,E(t,.6,1.3)),mix(.6,.26,E(t,.6,1.3)),T0=3*B,AGE=.35,LAMP=1.0,FILL=.40,**TEN,GX=mix(-1.9,-.42,r),GZ=mix(-2.2,-1.45,r),GY=abs(math.sin(t*8))*.04*(1-s),GROT=math.pi+.25+sway,STEP=(1-r)*math.sin(t*15),GLX=mix(-.3,-.62,s),GLY=mix(-.85,.10,s),GLZ=-.2,GRX=mix(.3,.62,s),GRY=mix(-.85,.10,s),GRZ=-.2,GSM=1-.6*E(t,2.7,3.2),GHP=-.05+.10*E(t,2.8,3.2))
    f=motes(f,c,d,t,seed=9); f=hers(f,'Dad, look!',.33,.275,t,.95,3.3,146); f=his(f,'In a minute',.66,.180,t,1.95,3.3,112); return end(f,t)
@shot('stage',2,24)
def stage_(t,W,H):
    u=E(t,0,.45); sp=t*3.6-1.2*math.sin(t*3.6/2)*.4; bow=E(t,4.3,4.8); clap=E(t,.3,1.2); tw=(sp%(2*math.pi)) if t<4.3 else mix((4.3*3.6)%(2*math.pi)-2*math.pi,math.pi-.1-2*math.pi+0,bow); gx,gz=mix(-.42,.10,E(t,0,1.)),mix(-1.45,-1.95,E(t,0,1.)); k=math.sin(t*3.6)
    arm=dict(UP) if t<4.3 else dict(GLX=mix(-.5,-.35,bow),GLY=mix(.8,-.80,bow),GLZ=-.15,GRX=mix(.5,.35,bow),GRY=mix(.8,-.80,bow),GRZ=-.15)
    if t<4.3: arm.update(GLX=-.62+.22*k,GLY=.62+.22*k,GRX=.62-.22*k,GRY=.62-.22*k)
    cam=path(t,(0,(1.0,1.74,1.98),(-.14,1.02,-1.0),47,.01),(1.5,(1.75,1.35,1.55),(.0,2.3,-2.0),62,.03),(3.0,(3.1,.75,-2.3),(-.2,2.2,-.2),66,.02),(4.4,(1.5,.85,-4.4),(-.15,1.75,.2),60,-.02),(5.4,(-1.55,1.22,-2.75),(.02,1.12,-.35),58,0),(6.7,(-.36,1.20,-.75),HEAD,38,0))
    f,m,d,c=draw_(W,H,t,cam,mix(3.6,1.2,E(t,4.8,6.2)),mix(.08,.55,E(t,5.,6.3)),T0=4*B,AGE=.35,THEA=1,SPOT=.95*u,CLAP=clap*(1-.55*E(t,5.2,6.4)),LAMP=0,FILL=.10,**TEN,GX=gx,GZ=gz,GY=.06*abs(math.sin(t*3.6))*(t<4.3),GROT=tw,GSM=1-.9*E(t,4.9,5.4),GHP=.12*E(t,5.,5.5),**arm)
    # the beam, and what falls through it
    q=np.array([[gx,.2,gz],[gx+2.5,15,gz-5.]]); x,y,z,s=at(c,q)
    if z[0]<1e8 and z[1]<1e8 and u>0:
        h,w_=H//4,W//4; b=np.zeros((h,w_),f32); d0=np.array([x[1]-x[0],y[1]-y[0]]); L=np.hypot(*d0)+1e-6; n=np.array([-d0[1],d0[0]])/L; r0=s[0]*1.15; r1=s[1]*.1; pts=np.array([[x[0]+n[0]*r0,y[0]+n[1]*r0],[x[0]-n[0]*r0,y[0]-n[1]*r0],[x[1]-n[0]*r1,y[1]-n[1]*r1],[x[1]+n[0]*r1,y[1]+n[1]*r1]])/4; cv2.fillPoly(b,[np.clip(pts*8,-3e5,3e5).astype(np.int32)],1.,cv2.LINE_AA,3); b=cv2.GaussianBlur(b,(0,0),6*W/1080+.3); f=u8(f+cv2.resize(b,(W,H))[...,None]*f32([34,31,24])*u)
    g=np.random.default_rng(31); n=520; born=g.uniform(.4,6,n); P=np.stack([g.uniform(-5,5,n),g.uniform(4,9,n),g.uniform(-6,4,n)],1); V=np.stack([g.normal(0,.35,n),g.uniform(-1.5,-.7,n),g.normal(0,.35,n)],1); f=crayon(f,c,d,t,P,V,g.uniform(1.8,3.2,n),born,32,.040,GOLD,.95); f=motes(f,c,d,t,90,33,((-3,.2,-4),(3,5,3)),(255,246,225),.010,.6); return end(f,t,.36)
# ---------------------------------------------------------------- 4. she is eighteen
OFF=dict(GON=1,GAGE=18)
@shot('door',1,12)
def door(t,W,H):
    turn=E(t,2.35,3.2); a=E(t,.9,1.35)*(1-E(t,1.7,2.2)); cam=path(t,(0,(-.72,1.36,-.95),(.2,1.18,.42),42,0),(1.0,(-1.55,1.40,-1.62),(.72,1.12,.15),50,.0),(3.4,(-1.80,1.38,-1.90),(.80,1.10,.08),48,.01))
    f,m,d,c=draw_(W,H,t,cam,mix(1.4,4.4,E(t,.3,1.1)),.42,T0=6*B,AGE=.62,LAMP=.85,FILL=.34,**OFF,GX=2.30,GZ=-.10,GROT=mix(1.25,-1.2,turn),SUIT=1,GSM=.12,GHY=-.10,GHP=-.03+.12*E(t,1.8,2.3),GLX=mix(-.30,-.10,a),GLY=mix(-.88,-.35,a),GLZ=mix(-.05,-.72,a),GRX=.25,GRY=-.93,GRZ=0)
    f=motes(f,c,d,t,50,41); f=say(f,'Dad'[:1+int((t-1.05)*7)],.70,.265,146,GOLD,HAND,99,int(t*4),.10,1.3,1-E(t,1.75,2.3)) if 1.05<=t<2.3 else f; return end(f,t)
@shot('train',2,24)
def train_(t,W,H):
    x=4.9+.35*t+1.15*max(0,t-1.0)**2.15*.62; o=E(t,0,.3); cam=path(t,(0,(1.35,1.45,-1.55),(4.4,1.30,.55),52,0),(1.0,(.35,1.62,-1.95),(4.4,1.36,.60),54,.0),(2.4,(-2.7,2.3,-3.2),(4.0,1.45,.9),62,.02),(4.2,(-2.4,1.95,-1.9),(5.0,1.35,.75),54,-.01),(5.6,(-1.0,1.50,-.95),(1.6,1.22,.60),46,0),(6.7,(-.62,1.34,-.72),(.30,1.22,.52),42,0))
    wv=math.sin(t*7)*.16; f,m,d,c=draw_(W,H,t,cam,mix(9,1.3,E(t,4.6,6.2)),mix(.05,.5,E(t,4.8,6.3)),T0=7*B,AGE=mix(.62,.92,E(t,1,6)),ROOF=1,OPENR=1,TRAIN=1,TRX=x,MOONL=.85*o,LAMP=.42,FILL=.18,DEB=1.1,**OFF,GX=x-.60,GZ=.55,GROT=math.pi/2,GSM=.05,GLX=-.3,GLY=-.85,GLZ=-.2,GRX=.42+wv,GRY=mix(-.8,.72,E(t,.7,1.3)*(1-E(t,2.6,3.2))),GRZ=-.12)
    g=np.random.default_rng(51); n=420; born=g.uniform(-.5,5.5,n); X=4.9+.35*born+1.15*np.maximum(0,born-1.0)**2.15*.62; P=np.stack([X-1.2+g.uniform(0,9,n),g.uniform(-.6,3.2,n),.55+g.normal(0,1.5,n)],1); V=np.stack([g.uniform(-3.5,-.8,n),g.uniform(-.1,.8,n),g.normal(0,.5,n)],1); f=crayon(f,c,d,t,P,V,g.uniform(.8,2.2,n),born,52,.035,(238,232,218),.8); y=g.random(n)<.35; f=crayon(f,c,d,t,P[y],V[y]*.6,g.uniform(.8,2.4,n)[y],born[y],53,.045); return end(jolt(f,.5*math.exp(-t*3),t),t)
# ---------------------------------------------------------------- 5. he looks up
@shot('empty',1,12)
def empty(t,W,H):
    up=E(t,.55,1.15); l=E(t,1.35,1.7)-E(t,1.95,2.35)*1.9; dn=E(t,2.45,2.9); blink=1-(abs(t-1.85)<.09); cam=path(t,(0,(-.36,1.18,-.92),(.0,1.16,.46),36,0),(2.1,(-.33,1.20,-1.02),(.0,1.16,.46),37,0),(3.4,(-.52,1.62,-1.70),(.08,.62,.05),52,0)); ph=1-E(t,.28,.36)
    f,m,d,c=draw_(W,H,t,cam,mix(1.45,1.9,dn),.42,T0=9*B,AGE=1,PHONE=ph,LAMP=1.05,FILL=.34,DHEAD=mix(.42,.02,up)+.46*dn,DYAW=.34*l*(1-dn),EYE=up*blink*(1-.35*dn),PAP=1,PPX=.36,PPY=.024,PPZ=-.42,PPT=.02)
    f=motes(f,c,d,t,60,61); return end(f,t,.5)
@shot('found',1,12)
def found(t,W,H):
    cam=path(t,(0,(-.58,1.66,.42),(-.02,.80,.10),44,-.10),(3.4,(-.46,1.56,.40),(-.01,.80,.12),40,-.06)); f,m,d,c=draw_(W,H,t,cam,.95,.30,T0=10*B,AGE=1,PHONE=.85*E(t,.25,.4),GRIN=1,LAMP=.9,FILL=.36,DHEAD=.44,EYE=0,PAP=1,PPX=-.03,PPY=.735,PPZ=.09,PPT=-.10+.012*math.sin(t*5)); f=motes(f,c,d,t,50,71); f=his(f,'Look what I found',.5,.205,t,.75,3.3,132); return end(f,t,.46)
@shot('minute',1,12)
def minute(t,W,H):
    cam=((-.72,1.21,-.98),(.02,1.06,.42),36,0); off=1-E(t,2.55,2.65); dark=1-E(t,2.75,3.15); f,m,d,c=draw_(W,H,t,cam,1.6,.40,T0=11*B,AGE=1,PHONE=.95*off,GRIN=1,LAMP=.62*dark,FILL=.24*dark+.012,DHEAD=.42+.05*E(t,1.2,2.2),PAP=1,PPX=-.03,PPY=.735,PPZ=.09,PPT=-.10)
    f=hers(f,'In a minute, Dad',.5,.215,t,.35,2.75,138,14); f=end(f,t,.5); return u8(f*(.12+.88*dark)) if dark<1 else f
S={s[0]:s for s in SHOTS}
def pace(n): return S[n][2]
def draw(n,t,W,H): return S[n][3](t,W,H)
if __name__=='__main__':
    import time; O=[]; W=int(os.environ.get('TW',360))
    for a in sys.argv[1:]:
        n,ts=a.split(':')
        for q in ts.split(','): t0=time.time(); f=draw(n,float(q),W,W*16//9).copy(); cv2.putText(f,f'{n} {q} {time.time()-t0:.1f}',(5,13),0,.4,(255,90,90),1); O.append(f)
    while len(O)%9: O.append(O[0]*0)
    cv2.imwrite(D+'/sheet.jpg',np.vstack([np.hstack(O[i:i+9]) for i in range(0,len(O),9)])[...,::-1],[1,90])
