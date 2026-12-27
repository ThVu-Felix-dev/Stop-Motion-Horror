"""LEFT HERE. He goes down to bring her back, and finds the only part of her that stayed."""
from entity import *; from room import Cam, room as _room
SS_=1.25; SHOTS=[]; TALL=lambda W,H:H>W
def shot(name,dur,fps=FPS): return lambda fn:(SHOTS.append((name,dur,fps,fn)),fn)[1]
def big(W,H): return int(round(W*SS_/8))*8,int(round(H*SS_/8))*8
def put3(o,back): a=o[...,3:].astype(f32)/255; return u8(o[...,:3]*a+back*(1-a)) if back is not None else o[...,:3].copy()
# ------------------------------------------------------------- the evening
WALTZ=1.5; SEATX=(-1.52,0.,.30)
def steps(t): b=t/WALTZ*3; k=int(b); return (k+E(b-k,0,.8))/3
def dance(t): s=steps(t); return dict(SPIN=.35-2.35*s,SWAY=.75*math.sin(2*math.pi*s),DX=.72+.30*math.sin(.95*t),DZ=.98+.22*math.cos(.95*t),ARMA=.72+.28*math.sin(1.3*t),ARMB=.5+.5*math.sin(1.1*t+1),FLARE=1.+.16*math.sin(2*math.pi*s),NOW=t)
def camroom(W,H,t,e=0.,x=-.25,z=-4.1,fov=45):
    if TALL(W,H): return Cam(W,H,(-.42+.05*math.sin(t*.4),1.28,-3.95+.45*e),.0,-.035,.006*math.sin(t*.5),49-3*e)
    return Cam(W,H,(x+.10*math.sin(t*.35),1.32-.06*e,z+.55*e),.03,-.055,.006*math.sin(t*.5),fov-3*e)
def parlour(W,H,t,cam,pose,warm=1.,shine=1.,dim=1.,back=None,motes=1.,k=None,**p):
    o,m,d=_room(cam,**p); f=put3(o,back); q=u8(f.astype(f32)*np.where(m[...,None]>0,1.,dim)) if dim<1 else f; f=np.ascontiguousarray(q); ms=(m>0).astype(f32)*(shine*min(1,p.get('HER',1)+.15))
    if pose: x,y,s=cam.at(SEATX); w=np.array((p.get('DX',.72)-SEATX[0],0)); f=man(f,pose,x,y,1.74*s,t,.90*dim if dim<1 else .92,rim=(-1,0,.55*shine),k=k,shadow=.5)
    if ms.max()>0: her_=f.astype(f32); f=bloom(f,ms,.46*shine,70); f=u8(f*(1-ms[...,None]*.55)+her_*ms[...,None]*.55)
    if motes: g=np.random.default_rng(5); n=70; P=np.stack([(g.random(n)+.012*t*g.normal(0,1,n)+.01*np.sin(t+g.uniform(0,6,n)))%1*W,(g.random(n)-.010*t*g.random(n))%1*H],1); f=flakes(f,P,g.uniform(.4,1.6,n),g.uniform(0,6,n),g.uniform(.1,.5,n)*motes,min(W,H)/1080)
    c=.25*warm; return f,(1.,.985-.025*warm,.955-.085*warm)
@shot('dance',4.)
def _(t,W,H):
    cam=camroom(W,H,t,E(t,0,4.)); f,ti=parlour(W,H,t,cam,'sit_joy',**dance(t)); return grade(f,t,.42,ti)
FLASH=((.0,.17,'f0'),(.38,.17,'f3'),(.76,.20,'her'),(1.16,.26,'f6'))
def omen(W,H,t,who,u):
    """One face, far too close, for as long as a blink. The third one is hers."""
    W2,H2=big(W,H); F=Field(W2,H2); z=1.+.35*u; s=min(W2,H2)*(.47 if who!='her' else .43)*z; n=who if who!='her' else None; a,b=(ID[f'{n}_1'],ID[f'{n}_2']) if n else (ID['her_half'],ID['her_pain']); base=F.n(500,420,4,int(t*50)%7)*30*F.u; L=[inst(W2*(.5+.02*math.sin(t*60)),H2*.50,s,.10*math.sin(t*31),1,0,a,b,min(1,.4+3*u),1,.4)]
    g=np.random.default_rng(int(t*12)); L+=[inst(g.uniform(0,W2),g.uniform(0,H2),g.uniform(120,330)*F.u,g.normal(0,.6),.9,0,ID[f'f{g.integers(LB.IDN)}_2'],None,0,1,-.55) for _ in range(46)]; F.splat(base,L,1.); d,n_,O=F.light(F.Z,(-.35,.80,.34),60,4.); d2,_=F.light(F.Z,(.8,-.2,.4),shadow=False); T=(.03+1.1*d*(.1+.9*O)+.16*d2)*F.ao(F.Z)**1.3*(1-.95*F.K); T=1-np.exp(-T*2.3); k=F.flesh(T,3.4,9.); return down(np.repeat(u8(k)[...,None],3,2),W,H)
@shot('omen',1.5,24)
def _(t,W,H):
    for a,d,w in FLASH:
        if a<=t<a+d: return grade(jolt(omen(W,H,t,w,t-a),.9,t),t,.55)
    T=4.+.10*math.floor(t*5)*.4; cam=camroom(W,H,4.,1.); f,ti=parlour(W,H,t,cam,'sit_doubt',warm=.5,shine=.8+.2*math.sin(t*40),dim=.75,**{**dance(T),'LAMP':.25}); return grade(jolt(f,.16,t),t,.6,ti)
@lru_cache(4)
def _cloth(W,H,t0):
    """Points on her, taken from the picture itself just before the wind arrives."""
    cam=camroom(W,H,t0,1.); o,m,d=_room(cam,**{**dance(4.4),'NOW':t0}); ys,xs=np.nonzero(m); g=np.random.default_rng(2); i=g.integers(0,len(xs),2600); return np.stack([xs[i],ys[i]],1).astype(float),g.random((len(i),6))
@shot('ash',4.)
def _(t,W,H):
    a=E(t,.35,3.1)*1.02; cam=camroom(W,H,0.,1.); her=max(0.,1-1.05*E(t,.5,3.1)); p={**dance(4.4+.25*min(t,.6)),'ASH':a,'HER':max(.02,her),'LAMP':.55*(1-.75*E(t,.5,3.2)),'MOON':1.}; f,ti=parlour(W,H,t,cam,'sit_doubt' if t<.75 else 'sit_reach',warm=1-E(t,0,2.5),shine=max(.1,her),dim=1-.35*E(t,1,3),motes=.4,**p)
    P,g=_cloth(W,H,0.); k=min(W,H)/1080; x0,x1=P[:,0].min(),P[:,0].max(); born=.35+2.55*(.42*(1-(x1-P[:,0])/(x1-x0))*0+.55*((P[:,0]-x0)/(x1-x0))+.45*g[:,0]); u=np.maximum(0,t-born); on=(u>0)&(u<2.6); sp=(150+330*g[:,1])*k; Q=P+np.stack([-sp*u*(1+.7*u)+30*k*np.sin(u*4+g[:,2]*6),-(60+170*g[:,3])*k*u*(.6+.5*u)+26*k*np.cos(u*3.1+g[:,4]*6)],1); Q=Q[on]; u=u[on]; g=g[on]; f=flakes(f,Q,(1.+5.2*g[:,5]**2)*np.clip(1.2-u/2.6,0,1),g[:,2]*6+u*4*(g[:,4]-.5),np.clip(1.3-u/2.4,0,1),k); return grade(jolt(f,.10*E(t,.3,1)*(1-E(t,2.5,3.5)),t),t,.42+.2*E(t,1,3.5),ti)
# ------------------------------------------------------------- the place
def land_(W,H,t,**k): W2,H2=big(W,H); f,w=land(W2,H2,t,**k); return np.ascontiguousarray(down(f,W,H)),w
@shot('cards',2.4)
def _(t,W,H):
    """The house goes down like four playing cards."""
    a=E(t,.25,1.55); cam=camroom(W,H,0.,1.); b,w=land_(W,H,1.+t,rise=0,hands=(0,0),mouth=0,awake=.0,arms=0,pool=0,fog=.7,skyk=1.25); s=w['hz']/SS_; hy=H/2+cam.f*math.tan(-.05); b=cv2.warpAffine(b,f32([[1,0,0],[0,1,hy-s+H*.02]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    f,ti=parlour(W,H,t,cam,'sit_awe' if t>.5 else 'sit_doubt',warm=0,shine=0,dim=.9,back=b.astype(f32),motes=.3,HER=0,FALL=a,LAMP=.30*(1-E(t,.2,.5)),MOON=.9,NOW=t); q=pulse(t,((.28,.5),(1.30,1.),(1.48,.9)),6); return grade(jolt(f,q,t),t,.5)
@shot('hill',3.4)
def _(t,W,H):
    """A field, a hill, weather. He lets himself think so for three seconds."""
    br=.5+.5*math.sin(2*math.pi*(t-.6)/2.4) if t>.6 else .2; aw=.30*E(t,1.0,3.2); f,w=land_(W,H,3.4+t,rise=0,hands=(0,0),mouth=0,awake=aw,breath=br*1.6,arms=0,pool=.75,fog=1.1,flash=.55*math.exp(-abs(t-2.35)*6)*(t>2.3)); z=1+.05*t; f=cv2.warpAffine(f,f32([[z,0,(1-z)*W/2],[0,z,(1-z)*H*.80]]),(W,H),borderMode=cv2.BORDER_REFLECT); y=.938*H; f=chair(f,.497*W,y,.105*min(W,H)*(1.+.05*t)); f=man(f,'sit_back',.497*W,y,.105*min(W,H)*(1+.05*t),t,.8,rim=(0,1,.4)); return grade(jolt(f,.10*E(t,1,3)+.5*pulse(t,((2.3,1.),),5),t),t,.42)
def chair(f,x,y,h):
    q=lambda a,b:(int((x+a*h)*8),int((y+b*h)*8)); w=max(1,int(h*.03))
    for c,k in (((14,13,14),w*2+1),((92,86,76),w)):
        for a,b in (((-.16,0),(-.15,-.58)),((.16,0),(.15,-.58)),((-.15,-.57),(.15,-.57)),((-.15,-.45),(.15,-.45)),((-.16,-.27),(.16,-.27))): cv2.line(f,q(*a),q(*b),c,k,cv2.LINE_AA,3)
    return f
WAKE=dict(slam=(1.3,2.25),head=(2.7,4.9),mouth=(5.1,6.3))
@shot('wake',8.6)
def _(t,W,H):
    S=WAKE['slam']; hd=tuple(E(t,s-.62,s)**1.4 for s in S); r=E(t,*WAKE['head']); m=E(t,*WAKE['mouth']); hits=((.0,.5),(S[0],1.),(S[1],1.1),(2.75,.7),(4.6,.8),(5.35,1.2)); q=pulse(t,hits,4.6); fl=min(1.,.75*pulse(t,hits,3.6)); B=[(5+i,min(1.,1.2*math.exp(-(t-h)*5.)),x0,x1) for i,(h,x0,x1) in enumerate(((S[0],.40,.21),(S[1],.62,.82),(4.6,.30,.10),(5.35,.72,.93))) if 0<=t-h<.55]
    f,w=land_(W,H,6.8+t,rise=r,hands=hd,mouth=m,awake=.3+.7*E(t,.6,2.6),arms=E(t,3.2,6.),flash=fl,bolt=B,pool=1-.15*r,reach=1.); z=1.+.06*E(t,5.,8.6); c=(.5,.60); f=cv2.warpAffine(f,f32([[z,0,(1-z)*W*c[0]],[0,z,(1-z)*H*c[1]]]),(W,H),borderMode=cv2.BORDER_REFLECT); x,y=((.497*W-W*c[0])*z+W*c[0],(.938*H-H*c[1])*z+H*c[1]); h=.076*min(W,H)*z
    if t>5.6: f=ribbon(f,((x/W+.02,y/H-.05),(x/W+.07,.80),(.52,.72),(.50,.66)) if not TALL(W,H) else ((x/W+.03,y/H-.03),(x/W+.12,.76),(.54,.66),(.50,.60)),t,int(260*E(t,5.6,6.6)),.022,4.2,a1=.98)
    if t<1.2: f=chair(f,x,y,h*1.3); f=man(f,'sit_back',x,y,h*1.3,t,.8)
    else: f=man(f,'back',x,y,h,t,.85,rim=(0,1,.35))
    f=grade(jolt(f,1.35*q+.10*m,t),t,.40); return his(f,'Where is she',.5,.885 if not TALL(W,H) else .86,t,6.9,8.5,96) if t>=6.9 else f
# ------------------------------------------------------------- further down
def tunnel(F,t,P,cx,cy,foc):
    """Depth for flat things: x, y, z in metres to a place on the picture and a scale."""
    return [(cx+foc*x/z,cy+foc*y/z,foc/z) for x,y,z in P]
@shot('statues',8.)
def _(t,W,H):
    W2,H2=big(W,H); F=Field(W2,H2); X,Y,u=F.X,F.Y,F.u; tall=TALL(W,H); sh=min(W2,H2); foc=sh*(.92 if not tall else 1.02); cx=W2*(.5+.012*math.sin(t*.5)); cy=H2*(.60 if not tall else .60); go=1.55*t+.35*math.sin(t*2.*math.pi/1.1)*.12; L=[]; N=11; gap=3.1; he=5.2; CF=N*gap*125*u+600*u
    for i in range(N+1):
        z=(i*gap-go)%(N*gap)+1.15; idn=int((i*gap-go)//(N*gap)); k=(i+idn*5)
        for s in (-1,1):
            for up in (0,1):
                x=s*((2.55 if not tall else 1.75)+.5*up)+.10*math.sin(k*3+s); h=(4.5 if not tall else 3.7)+.5*math.sin(k*1.7+s*2)+up*1.6; sz=foc/z*h/3.2; px=cx+foc/z*x*(1+.10*up); py=cy+foc/z*(1.55-h*.5) if not up else cy-foc/z*(8.4-h*.46)
                near=ss(he+7.5,he-1.,z); tr=near*-s; tw=1+tr*.98; a,b,wt=(0,1,tw) if tw<1 else (1,2,tw-1); st=(k+(s>0)+up)%3; L.append(inst(px,py,sz,(math.pi if up else 0)+.02*math.sin(t+k),1,0,ID[f'st{st}_{a if not up else 2-a}'],ID[f'st{st}_{b if not up else 2-b}'],wt,1,(CF-z*120*u)/sz,z))
    F.splat(np.zeros((H2,W2),f32),L,.8); ok=F.I>=0; zz=F.T; sun=np.array((cx,cy-foc/30*1.2)); r=np.hypot(X-sun[0],(Y-sun[1])*.8)/sh; gl=np.exp(-(r/.20)**1.3)
    la=(-.0,-.30,.52); loc=np.where(ok,F.Z-CF+zz*120*u,0).astype(f32); gx,gy=cv2.Sobel(loc,cv2.CV_32F,1,0,scale=1/8),cv2.Sobel(loc,cv2.CV_32F,0,1,scale=1/8); n=1/np.sqrt(gx*gx+gy*gy+1); lx=np.sign(cx-X)*.80; d=np.clip((-gx*lx-gy*-.32+.16)*n,0,1); d2=np.clip((gx*lx*.6-gy*-.5+.3)*n,0,1); ao=F.ao(np.maximum(loc,-50*u),(5,16,60)); T=(.03+1.15*d*(.5+.5*ss(1.3,-1.2,F.V))+.10*d2)*ao**1.2*(1-.6*F.K); fg=np.exp(-zz/16); T=T*(.45+.75*ss(1.,8.,zz))*(1-.0*fg); T=1-np.exp(-T*2.3); S=np.maximum(F.S,1); per=np.clip(S/26,2.9*u+1.,8*u); k=F.ink(T,(F.V*S+loc*.8)/per,(F.U*S+loc*.3)/per*.9); k=k*(.62+.38*T)*238+8; mist=(1-np.exp(-np.maximum(0,zz-5)/15))[...,]; k=k*(1-mist*.82)+mist*.82*(26+190*gl)
    e=cv2.GaussianBlur((np.abs(cv2.Laplacian(np.where(ok,zz,99).astype(f32),cv2.CV_32F))>.8).astype(f32),(0,0),max(.7,1.4*u)); k*=1-.9*np.clip(e*1.6,0,1)*(1-mist*.7)
    # floor and vault: slabs with names nobody reads, going the wrong way overhead
    gy_=np.maximum(np.abs(Y-cy),1); fl=Y>cy; zf=foc*np.where(fl,1.55,6.9)/gy_; xf=(X-cx)*zf/foc; zs=zf+go*np.where(fl,1,-1); tile=np.minimum(np.abs((zs/1.4)%1-.5),np.abs((xf/1.4+.5*(np.floor(zs/1.4)%2))%1-.5)); fT=np.clip((.10+.95*np.exp(-(xf/1.5)**2)*np.where(fl,1,.35))*np.exp(-zf/20)*(.55+.45*ss(1.,3.,zf))+.02,0,1)*ss(.492,.470,1-tile-.5+.0*tile) ; fT=np.clip(fT,0,1); lv=np.log2(np.maximum(zf/foc*5.2,1e-6)); pf=np.exp2(-np.floor(lv)); fk=F.ink(np.clip(fT*1.15,0,1),xf*pf*.5+.03*np.sin(zs*3),zs*pf*.22)*(.6+.4*fT)*220+7; mf=(1-np.exp(-np.maximum(0,zf-5)/15)); fk=fk*(1-mf*.85)+mf*.85*(26+190*gl); f=np.where(ok,k,fk); f=f+gl*70; f=down(np.repeat(np.clip(f,0,255)[...,None],3,2).astype(f32),W,H)
    f=u8(f); hx,hy,hs=cx/SS_+math.sin(t*.8)*.012*W,(cy+foc*1.55/he)/SS_,foc/he*1.74/SS_; f=ribbon(f,((hx/W+.03,hy/H-.10),(hx/W-.05,cy/SS_/H+.06),(.52,cy/SS_/H+.01),(cx/SS_/W,cy/SS_/H-.02)),t,260,.030,4.5); f=man(f,'walk',hx,hy,hs,t*.9,.92,rim=(0,1,.6),shadow=.7)
    f=grade(jolt(f,.35*pulse(t%2.,((0,.5),),7),t),t,.55); return f
@shot('arms',9.)
def _(t,W,H):
    W2,H2=big(W,H); F=Field(W2,H2); X,Y,u=F.X,F.Y,F.u; tall=TALL(W,H); sh=min(W2,H2); foc=sh*(.80 if not tall else 1.15); run=E(t,1.,3.5); go=1.4*t+1.9*max(0,t-1.5)-1.5*max(0,t-6.8)*E(t,6.8,8.4); cx=W2*(.5+.02*math.sin(t*1.1)); cy=H2*(.50+.012*math.sin(t*5.)*run); L=[]; N=15; gap=1.05; CF=N*gap*180*u+600*u; g=np.random.default_rng(6); TB=g.random((40,16,8)); he=4.3; grab=E(t,5.6,8.2)
    for i in range(N):
        z=(i*gap-go)%(N*gap)+.95; ring=int(math.floor((i*gap-go)/(N*gap)))*3+i
        for j in range(16):
            q=TB[ring%40,j]; a=(j+q[0]*.8+.5*(ring%2))/16*2*math.pi; low=math.sin(a)>.55; R=2.05+.35*q[1]; ln=1.15+.55*q[2]+.35*grab*(q[3]>.4); wv=.5+.5*math.sin(t*(2.2+2*q[4])+q[5]*6.3); rt=R-ln*(.40+.20*wv)*(.55 if low else 1); z2=z+.5*q[6]; s=foc/z2*ln*.72; L.append(inst(cx+foc/z2*rt*math.cos(a)*1.12,cy+foc/z2*rt*math.sin(a)*.98,s,a-math.pi/2+.35*(q[7]-.5)+.16*math.sin(t*2.6+q[5]*9),1,0,ID[f'arm{int(q[3]*8)}_0'],ID[f'arm{int(q[3]*8)}_1'],wv,1 if q[0]<.5 else -1,(CF-z2*170*u)/s,z2))
    F.splat(np.zeros((H2,W2),f32),L,.9); ok=F.I>=0; zz=np.where(ok,F.T,20).astype(f32); loc=np.where(ok,F.Z-CF+zz*170*u,0).astype(f32); gx,gy=cv2.Sobel(loc,cv2.CV_32F,1,0,scale=1/8),cv2.Sobel(loc,cv2.CV_32F,0,1,scale=1/8); n=1/np.sqrt(gx*gx+gy*gy+1); rr=np.hypot(X-cx,Y-cy)+1; lx,ly=(cx-X)/rr,(cy-Y)/rr; d=np.clip((-gx*lx*.85-gy*ly*.85+.22)*n,0,1); ao=F.ao(loc,(5,16)); hd=ss(1.35,-.9,F.V); T=(.03+1.5*d*hd)*ao*(.30+.9*np.exp(-((zz-he-1.5)/3.2)**2)+.25*ss(9,14,zz)); T=1-np.exp(-T*2.3); S=np.maximum(F.S,1); k=F.ink(T,(F.V*S+loc*.7)/np.clip(S/22,2.7*u+1.,7.5*u),(F.U*S)/(6.5*u)); k=k*(.62+.38*T)*238+7; gl=np.exp(-(rr/sh/.27)**1.5); ms=np.where(ok,1-np.exp(-np.maximum(0,zz-4.6)/3.6),1); k=np.where(ok,k,10); k=k*(1-ms*.92)+ms*.92*(12+225*gl); e=cv2.GaussianBlur((np.abs(cv2.Laplacian(zz,cv2.CV_32F))>.25).astype(f32),(0,0),max(.7,1.3*u)); k*=1-.85*np.clip(e*1.5,0,1)*(1-ms*.8); k+=gl*60; f=u8(down(np.repeat(np.clip(k,0,255)[...,None],3,2).astype(f32),W,H))
    X0,Y0=cx/SS_,(cy+foc*1.20/he)/SS_; hs=foc/he*1.74/SS_; f=ribbon(f,((X0/W+.02,Y0/H-.18),(X0/W-.04,.56),(.52,.51),(cx/W2,cy/H2)),t,240,.030,4.5,speed=.2); f=man(f,'run' if .9<t<7.2 else 'walk' if t<7.2 else 'reach_back',X0+.01*W*math.sin(t*4),Y0,hs*(1-.0*grab),t*(1.25 if run>.5 else .9),.95,.05*math.sin(t*7)*run,rim=(0,1,.6),shadow=.35)
    if grab>0: # the ones that got hold of him
        F2=Field(*big(W,H)); L=[]; 
        for i,(a,r,s) in enumerate(((-2.6,.30,.34),(-.5,.32,.36),(2.75,.26,.32),(.35,.27,.33),(-1.95,.42,.30),(-1.15,.42,.30),(2.1,.36,.36),(1.0,.36,.36))): kk=max(0.,min(1.,grab*1.7-i*.09)); d_=mix(1.05,r,kk)*hs*SS_*1.5+s*hs*SS_*.75; L.append(inst(X0*SS_+math.cos(a)*d_,(Y0-hs*.52)*SS_+math.sin(a)*d_,hs*SS_*s*1.5,a-math.pi/2+.06*math.sin(t*6+i*2),1,0,ID[f'arm{i}_0'],ID[f'arm{i}_1'],kk,1,.5))
        F2.splat(np.zeros((F2.H,F2.W),f32),L,.9); a=(F2.I>=0).astype(f32)*ss(1.40,.55,F2.V); d1,_=F2.light(F2.Z,(-.3,-.75,.35),shadow=False); T=(.05+1.15*d1)*F2.ao(F2.Z,(5,16)); T=1-np.exp(-T*2.2); k=F2.ink(T,(F2.V*F2.S+(F2.Z)*.7)/np.clip(F2.S/22,3.6*F2.u,7.5*F2.u),F2.U*F2.S/(6.5*F2.u))*(.62+.38*T)*238+7; a=down(cv2.GaussianBlur(a,(0,0),1.2),W,H)[...,None]; k=down(k.astype(f32),W,H)[...,None]; f=u8(f*(1-a)+k*a)
    b=.42-.26*E(t,1,6.5); q=max(0.,math.exp(-((t/b)%1)*4)) if t<8.3 else 0; return grade(jolt(f,(.18+.35*E(t,3,7.5))*q+.12*run,t),t,.55)
# ------------------------------------------------------------- the only face he knows by heart
@lru_cache(3)
def _wall(W,H):
    F=Field(W,H); u=F.u; g=np.random.default_rng(21); hx,hy=W*.5,H*(.40 if W>H else .38); sh=min(W,H); hs=sh*.185; occ=np.zeros((H//4+1,W//4+1),np.uint8); cv2.circle(occ,(int(hx)//4,int(hy)//4),int(hs*1.12/4),1,-1); o=[]
    for s,n in ((250,400),(180,900),(125,3000),(85,9000),(56,20000),(36,30000)):
        for x,y,a,b,i,f_,l,p in zip(g.uniform(0,W-1,n),g.uniform(0,H-1,n),g.uniform(.85,1.15,n),g.normal(0,.42,n),g.integers(0,LB.IDN,n),g.choice([-1,1],n),g.uniform(-.25,.08,n),g.uniform(0,6.28,n)):
            if occ[int(y)//4,int(x)//4]: continue
            k=s*a*u; cv2.circle(occ,(int(x)//4,int(y)//4),max(1,int(k*.60/4*1.2)),1,-1); o.append((x,y,k,b,i,l,f_,p))
    bs=F.n(1500,1300,3,8)*150*u-260*u*(((F.X-hx)/W)**2+((F.Y-hy)/H)**2); return F,o,(hx,hy,hs),bs.astype(f32)
def wall(W,H,t,her=(0,1,.5),glow=1.,awake=0.,dark=0.,him=None,calm=0.,look=0.,push=1.,pull=0.,pos=None,flash=0.):
    """Everybody, in one wall. her: (a, b, blend) of her four faces."""
    F,o,(hx,hy,hs),bs=_wall(W,H); u=F.u; NM=('her_pain','her_half','her_calm','her_open'); L=[]; cx,cy=W/2,hy; Zm=lambda x,y:((x-cx)*push+cx,(y-cy)*push+cy)
    for x,y,k,b,i,l,f_,p in o:
        x,y=Zm(x,y); kk=k*push
        if not(-kk*2<x<W+kk*2 and -kk*2<y<H+kk*2): continue
        m=(.5+.5*math.sin(t*(1.2+.4*math.sin(p*5))+p))*(1-calm); a1,a2,w=(f'f{i}_0',f'f{i}_1',m*2) if m<.5 else (f'f{i}_1',f'f{i}_2',m*2-1)
        if awake>0: a1,a2,w=(f'f{i}_0',f'f{i}_3',awake)
        L.append(inst(x,y,kk,b+.05*math.sin(t*.9+p),1,0,ID[a1],ID[a2],w,f_,l+.10*math.sin(t*.8+p*3)*(1-calm)))
    dx=0 if pos is None else pos; x,y=Zm(hx-dx*sh_(W,H),hy); L.append(inst(x,y,hs*push,.05*math.sin(t*1.1)*(1-calm)+look,1,0,ID[NM[her[0]]],ID[NM[her[1]]],her[2],1,.62+pull,2))
    if him: HM=('him_pain','him_half','him_calm','him_open'); x2,y2=Zm(hx+dx*sh_(W,H),hy+.01*H); L.append(inst(x2,y2,hs*push*1.02,-look,1,0,ID[HM[him[0]]],ID[HM[him[1]]],him[2],1,mix(-.9,.62,him[3]),3))
    F.splat(bs,L,.95); Z=F.Z; d,_,O=F.light(Z,(-.52,-.64,.42),50,3.); d2,_=F.light(Z,(.8,-.1,.35),shadow=False); ao=F.ao(Z); r=np.hypot(F.X-x,(F.Y-y)*.9)/sh_(W,H); T=(.03+1.05*d*(.1+.9*O)*(.55+.45*flash)+.14*d2)*ao**1.25; T*=(1-.93*F.K)*(1-dark*(.80-.0*r))*(.45+.55*np.exp(-(r/.75)**2)); m=(F.T>=2); T=np.where(m,(.10+1.25*d*(.35+.65*O)+.30*d2)*ao**.8*(1-.93*F.K)*(1.+.10*glow)*np.where(F.T>=3,.62,.90),T)
    if glow>0: dx_,dy_=(x-F.X),(y-F.Y); T+=.30*glow*np.exp(-(r/.26)**1.5)*(~m)*(.35+.65*d)
    T=1-np.exp(-T*2.2); k=F.flesh(T); return k,m,(x,y,hs*push)
sh_=lambda W,H:min(W,H)
@shot('found',11.)
def _(t,W,H):
    W2,H2=big(W,H); p=1.+.62*E(t,.0,7.)+.25*E(t,7.4,9.6); aw=E(t,9.55,9.72); pu=.55*E(t,8.2,9.5)*(1-aw)*(.85+.15*math.sin(t*25)); k,m,(x,y,s)=wall(W2,H2,t,(1,0,.5+.5*math.sin(t*2.3)),glow=E(t,1.6,3.2)*(1-.6*aw),awake=aw,dark=.25*(1-E(t,0,1.5)),push=p,pull=pu,flash=.8*pulse(t,((9.6,1.),),3)); f=np.repeat(np.clip(k,0,255)[...,None],3,2).astype(f32); f=down(f,W,H); g=down(m.astype(f32),W,H)*E(t,1.6,3.)*(1-aw); f=bloom(u8(f),g*.6,.20,60); x,y,s=x/SS_,y/SS_,s/SS_
    q=min(W,H); h=q*(.20+.24*E(t,0,6.5)+.06*E(t,7,9)); mx,my=W*.5+.02*W*math.sin(t*.9)*(t<6),H*(1.0+.0*t)+h*.10; f=ribbon(f,((mx/W+.02,my/H-h/H*.8),(mx/W-.06,.62),(.53,.54),(x/W,(y+s*.8)/H)),t,int(260*(1-E(t,6,7.5))),.03,5.)
    pose='walk' if t<3.1 else 'back' if t<4.3 else 'run' if t<7.2 else 'reach_back'; f=man(f,pose,mx,my,h,t*(1.3 if pose=='run' else 1),.80,rim=(0,1,.9*E(t,1.5,3)),shadow=0); f=grade(jolt(f,.12*E(t,7.4,9)+1.6*pulse(t,((9.6,1.),),3.),t),t,.50); f=his(f,'I found you',.76 if not TALL(W,H) else .5,.84 if not TALL(W,H) else .715,t,4.5,6.6,110)
    return u8(f*(1-E(t,10.25,10.4)))
@shot('truth',17.5)
def _(t,W,H):
    """Nothing else is lit. Only what he carried down here by himself."""
    W2,H2=big(W,H); F=Field(W2,H2); q=min(W2,H2); tall=TALL(W,H); s=q*(.215+.03*E(t,0,17)); ap=E(t,.8,2.6); sm=E(t,9.2,13.5); wt=.5+.5*math.sin(t*2.1)*(1-sm); a,b,w=('her_half','her_pain',wt*(1-sm)) if sm<.02 else ('her_pain','her_half',sm*2) if sm<.5 else ('her_half','her_calm',0.); y=H2*(.375 if not tall else .36)
    F.splat(np.full((H2,W2),-300*F.u,f32),[inst(W2*.5,y,s,.04*math.sin(t*.9),1,0,ID[a],ID[b],min(1,w),1,.5)],.95); m=F.I>=0; Z=np.where(m,F.Z,0).astype(f32); an=.5*math.sin(t*.22); d,_,O=F.light(Z,(-.55+an*.5,-.60,.42),50,3.); d2,_=F.light(Z,(.8,-.1,.35),shadow=False); T=(.03+1.25*d*(.1+.9*O)+.10*d2)*F.ao(Z)*(1-.94*F.K)*m; T=(1-np.exp(-T*2.0))*ap; r=np.hypot(F.X-W2*.5,F.Y-y)/s; er=ss(-.2,.6,F.n(260,260,4,5,dy=t*40)+3.*(1-E(t,12.5,16.8))-1.1); T*=er; k=F.flesh(T)*(m*ap)*er+6*(1-m*ap*er); f=np.ascontiguousarray(down(np.repeat(np.clip(k,0,255)[...,None],3,2).astype(f32),W,H)); f=bloom(u8(f),down((m*T).astype(f32),W,H)*.5,.30,60)
    k=min(W,H)/1080
    if t>12.3: g=np.random.default_rng(4); n=900; b_=g.uniform(12.4,16.4,n); u=t-b_; on=(u>0)&(u<3); P=np.stack([W*.5+g.normal(0,.55,n)*s/SS_+60*k*u*g.normal(0,1,n),y/SS_+g.normal(-.1,.6,n)*s/SS_-(40+110*g.random(n))*k*u],1); f=flakes(f,P[on],(1+4*g.random(n)**2)[on]*np.clip(1.2-u[on]/2.6,0,1),(g.uniform(0,6,n)+t*2)[on],np.clip(1.2-u[on]/2.6,0,1),k)
    h=min(W,H)*.150; f=man(f,'awe' if t<9.5 else 'back',W*.5,H*(.975 if not tall else .93),h,t,.80,rim=(0,1,.5),shadow=0); f=grade(f,t,.25); ty=.775 if not tall else .70
    f=its(f,'You were never meant to save her',.5,ty,t,2.2,5.6,112); f=its(f,'That is not her',.5,ty,t,6.4,8.9,124); f=its(f,'That is only how much it hurt',.5,ty,t,9.6,12.7,112,.5); return its(f,'It is all you have left of her face',.5,ty,t,13.4,16.9,104,.3)
@lru_cache(2)
def _palm(W,H):
    F=Field(W,H); u=F.u; X,Y=F.X,F.Y; G=H if W>H else W*1.42; cx=W*.5; yb=H*(.80 if W>H else .74); c=lambda P,z:[(cx+a[0]*G,yb+a[1]*G,a[2]*G,cx+b[0]*G,yb+b[1]*G,b[2]*G,z*G) for a,b in zip(P,P[1:])]; B=[]
    for i,(x0,x1,y1,x2,y2,x3,y3,r) in enumerate(((-.36,-.43,-.28,-.42,-.50,-.36,-.66,.075),(-.14,-.17,-.38,-.16,-.60,-.12,-.76,.080),(.08,.09,-.38,.09,-.60,.07,-.75,.079),(.28,.32,-.31,.32,-.51,.27,-.65,.072))): B+=c([(x0,-.02,r*1.25),(x1,y1,r*1.05),(x2,y2,r*.95),(x3,y3,r*.72)],-.10)
    B+=c([(.44,.05,.11),(.60,-.10,.095),(.66,-.28,.080),(.62,-.42,.060)],.02); fin=F.bones(B); e=1-((X-cx)/(.62*G))**2-((Y-yb-.13*G)/(.225*G))**2; pal=np.where(e>0,.05*G+.20*G*np.sqrt(np.clip(e,0,1)),-1e4); pal=np.where((e>0),pal-.10*G*np.exp(-(((X-cx)/(.36*G))**2+((Y-yb-.07*G)/(.09*G))**2)),pal); base=np.maximum(fin,pal).astype(f32); ok=base>-5e3; b=np.where(ok,base,0).astype(f32); b=np.where(ok,F.B(b,10)/np.maximum(F.B(ok.astype(f32),10),.05),0).astype(f32); g=np.random.default_rng(31); bs=F.B(b,26); gx,gy=cv2.Sobel(bs,cv2.CV_32F,1,0,scale=1/8),cv2.Sobel(bs,cv2.CV_32F,0,1,scale=1/8); occ=np.zeros((H//4+1,W//4+1),np.uint8); o=[]
    for s,n in ((190,160),(135,900),(95,3500),(66,12000),(46,30000)):
        for x,y,a,r_,i,fl,l,p in zip(g.uniform(0,W-1,n),g.uniform(0,H-1,n),g.uniform(.85,1.15,n),g.normal(0,.4,n),g.integers(0,LB.IDN,n),g.choice([-1,1],n),g.uniform(-.3,.0,n),g.uniform(0,6.28,n)):
            xi,yi=int(x),int(y)
            if not ok[yi,xi] or occ[yi//4,xi//4]: continue
            k=s*a*u; q_=math.hypot(gx[yi,xi],gy[yi,xi]); cv2.circle(occ,(xi//4,yi//4),max(1,int(k*.58/4*1.2)),1,-1); o.append((x,y,k,r_,max(.55,1/math.sqrt(1+.5*q_*q_)),math.atan2(gy[yi,xi],gx[yi,xi]),i,fl,l,p))
    return F,b,ok,o,(cx,yb,G)
@shot('palm',9.5)
def _(t,W,H):
    W2,H2=big(W,H); F,b,ok,o,(cx,yb,G)=_palm(W2,H2); u=F.u; X,Y=F.X,F.Y; tall=TALL(W,H); up=(1-E(t,0,2.2))*G*.75; b=shift(b,up,0.); ok=shift(ok.astype(f32),up,0.)>.5; calm=E(t,5.4,7.5); L=[inst(x,y+up,k,r_,sq,sd,ID[f'f{i}_0'],ID[f'f{i}_1'],(.3+.3*math.sin(t*1.1+p))*(1-calm),fl,l) for x,y,k,r_,sq,sd,i,fl,l,p in o if y+up<H2+k*2]; F.splat(np.where(ok,b,0).astype(f32),L,.62); hm=ok|(F.I>=0); d,_,O=F.light(F.Z,(-.30,-.72,.40),50,3.); dm,_=F.light(b,(-.30,-.72,.40),shadow=False); d2,_=F.light(F.Z,(.85,-.1,.3),shadow=False); ao=F.ao(F.Z); T=(.03+1.05*d*(.15+.85*O)*(.35+.8*dm)+.15*d2)*ao**1.2*(1-.85*F.K); mx,my=cx,yb+.115*G; ring=E(t,5.0,5.5); gl=np.exp(-(np.hypot(X-(mx+.052*G),(Y-my-up)*1.3)/(.16*G))**1.4); T+=.30*np.exp(-(np.hypot(X-mx,(Y-my-up)*2.2)/(.30*G))**2)*(.3+.7*d)+ring*.75*gl*(.3+.7*d); T=1-np.exp(-T*(1.9)); k=F.flesh(T)*(1-.35*ss(yb-.2*G,yb-.8*G,Y)); a=cv2.GaussianBlur(hm.astype(f32),(0,0),max(.6,1.2*u))
    n1=F.n(1100,700,5,9,dx=t*40); bg=np.clip(.10+.09*n1+.30*np.exp(-(np.hypot(X-cx,(Y-(yb-.55*G))*1.1)/(.62*G))**2),0,1); bk=F.ink(bg*1.1,(Y*.9+60*u*n1)/(8.5*u),(X+Y*.4)/(13*u))*(.4+.6*bg)*200+8; f=bk*(1-a)+k*a; f=u8(down(np.repeat(np.clip(f,0,255)[...,None],3,2).astype(f32),W,H)); h=.200*G/SS_; x,y=mx/SS_,(my+up)/SS_+.015*G; pose='back' if t<2.6 else 'kneel' if t<7.0 else 'back'; f=man(f,pose,x,y,h,t,.92,rim=(0,1,.4))
    if ring>0: rx,ry=int(x+.052*G/SS_*1.06+h*.02),int(y-h*.02); q=max(2,int(h*.046)); c=np.zeros((H,W),f32); cv2.ellipse(c,(rx,ry),(q*2,q),0,0,360,1.,max(1,int(q*.55)),cv2.LINE_AA); f=f.astype(f32); f=f*(1-c[...,None]*ring)+c[...,None]*ring*f32(GOLD); g=cv2.resize(cv2.GaussianBlur(cv2.resize(c,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),h*.045),(W,H))[...,None]*(5.5+1.5*math.sin(t*4))*ring; f=u8(f+np.clip(g,0,.9)*(f32((255,206,96))-f*.6))
    f=grade(jolt(f,.10*(1-E(t,1.8,2.4))+.5*pulse(t,((2.2,1.),),6),t),t,.5); return its(f,'Leave it here',.5,.13 if not tall else .16,t,2.9,6.2,140,.3)
@shot('two',8.)
def _(t,W,H):
    W2,H2=big(W,H); ap=E(t,.6,2.6); c=E(t,2.6,4.6); op=0.; hw=(0,1,c*2) if c<.5 else (1,2,E(c,.55,.75)); he=(0,1,c*2) if c<.5 else (1,2,E(c,.62,.82))
    if op>0: hw=(2,3,op); he=(2,3,op)
    k,m,_=wall(W2,H2,20+t,hw,glow=.5+.5*c,him=he+(ap,),calm=E(t,2.4,5.),push=1.35 if not TALL(W,H) else 1.05,pos=.235 if not TALL(W,H) else .215,look=-.20*E(t,4.8,6.6),dark=.35+.25*c); f=u8(down(np.repeat(np.clip(k,0,255)[...,None],3,2).astype(f32),W,H)); f=bloom(f,down(m.astype(f32),W,H)*.5,.12+.12*c,70); return grade(f,t,.55,gain=1-E(t,7.3,8.))
@shot('again',14.)
def _(t,W,H):
    """The same evening. This time he can see her."""
    o=E(t,8.6,12.6); f_=E(t,2.6,4.2); s=steps(t); d=dance(t+1.); turn=E(t,2.5,4.3); d['SPIN']=mix(d['SPIN'],round((d['SPIN'])/(2*math.pi))*2*math.pi+.20,turn); d['DX']=mix(d['DX'],.45,turn); d['DZ']=mix(d['DZ'],.75,turn); d['SWAY']*=1-.6*turn; d['ARMA']=mix(d['ARMA'],.15,E(t,5.,6.4)); d['ARMB']=mix(d['ARMB'],.05,E(t,5.,6.4)); z=E(t,2.9,5.6)*(1-E(t,7.6,9.8)); tall=TALL(W,H); c0=camroom(W,H,t,.3*(1-o)); p1=np.array((d['DX'],1.66,-1.15 if not tall else -1.35)); pos=c0.c*(1-z)+p1*z; cam=Cam(W,H,pos,.03*(1-z),-.05*(1-z)+.0*z,0,mix(45 if not tall else 49,30,z)); gone=E(t,9.4,11.8); f,ti=parlour(W,H,t,cam,'sit_joy' if t<9.6 else 'sit_peace',warm=1.,shine=1-gone,dim=1-.15*gone,motes=1.,FACE=E(t,2.2,2.8),**{**d,'HER':max(0.02,1-.85*gone) if gone<1 else 0,'ASH':0,'LAMP':.55+.25*gone})
    if gone>0: f2,_=parlour(W,H,t,cam,'sit_peace',warm=1.,shine=0,dim=.92,motes=1.,HER=0,LAMP=.8,NOW=t+1.); f=u8(f*(1-gone)+f2.astype(f32)*gone)
    f=grade(f,t,.42+.1*o,ti,gain=E(t,0,.9)*(1-E(t,13.1,13.95))); return f
DUR=sum(s[1] for s in SHOTS)
AT={}; _t=0.
for _n,_d,_p,_fn in SHOTS: AT[_n]=_t; _t+=_d
_S={s[0]:s for s in SHOTS}
def pace(n): return _S[n][2]
def draw(n,t,W,H): return _S[n][3](t,W,H)
if __name__=='__main__':
    import time; W,H=(960,540) if '-v' not in sys.argv else (540,960); want=[a for a in sys.argv[1:] if ':' in a]; O=[]
    for a in want:
        n,ts=a.split(':'); fn=[s[3] for s in SHOTS if s[0]==n][0]
        for q in ts.split(','): t0=time.time(); f=fn(float(q),W,H).copy(); cv2.putText(f,f'{n} {q}  {time.time()-t0:.1f}s',(6,14),0,.42,(255,70,70),1); O.append(f)
    c=3 if W>H else 6
    while len(O)%c: O.append(O[0]*0)
    cv2.imwrite('/tmp/fs.jpg',np.vstack([np.hstack(O[i:i+c]) for i in range(0,len(O),c)])[:,:,::-1],[1,88]); print(DUR,AT)
