"""The hill that was never a hill."""
from stage import *
IDN,GI,GS=LB.IDN,None,None
@lru_cache(2)
def world(W,H):
    """Its whole body, once, in the pose it will end in. Every limb keeps its own map, so it can be buried and dug up again."""
    F=Field(W,H); X,Y,u=F.X,F.Y,F.u; tall=H>W; G=H if not tall else W*1.50; gs=G*.335; cx,cy=W*.5,(H*.375 if not tall else H*.36); XF=G*1.7778*(1. if not tall else .50); yf=lambda y:cy+(y-.375)*G; hz=int(yf(.845)); rg=np.random.default_rng(4)
    v=(Y-cy)/gs; U_=(X-cx)/(gs*(1.+.17*np.clip(v,-1.4,1.6))); U_=U_+.038*F.n(1300,1100,3,51)+.03*np.sin(v*2.1+.6); v=v+.035*F.n(1300,1300,3,52)+.03*U_; mx,my=(U_/1.1*.5+.5)*(FW-1),(v/1.6*.5+.5)*(FH-1); g={}
    for n in ('giant','giant_shut'): A=np.where(LIB[ID[n]]<-5,0,LIB[ID[n]]); z=np.maximum(cv2.remap(A,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT),0); g[n]=(z*ss(-.02,.36,z)**.6,cv2.remap(DRK[ID[n]],mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT))
    nx=F.n(1100,1100,4,3); ux=(X-cx)/(XF/1.); top=yf(.84)-G*.60*np.exp(-np.abs(ux/.30)**3.2)-G*.05*np.exp(-(ux/.5)**2)+nx*20*u; hill=np.where(Y>top,np.sqrt(np.clip((Y-top)/(G*.5),0,1))*430*u*G/(2160*u),-1e4).astype(f32); q=G/2160.
    topA=yf(.86)-G*.36*np.exp(-np.abs(ux/.235)**2.4)-G*.12*np.exp(-((ux+.22)/.10)**2)-G*.05*np.exp(-(ux/.55)**2)+nx*16*u; sleep=np.where(Y>topA,np.sqrt(np.clip((Y-topA)/(G*.42),0,1))*520*q,-1e4).astype(f32)
    arms=[]
    for s,j in ((-1,0.),(1,.02)):
        M=lambda x:cx+s*x*XF; c=lambda P,z:[(a[0],a[1],a[2],b[0],b[1],b[2],z) for a,b in zip(P,P[1:])]; p=lambda x,y,r:(M(x),yf(y),r*G); B=c([p(.17,.44,.13)][:not tall]+[p(.33,.235+j,.105 if not tall else .082),p(.395,.27+j,.092 if not tall else .080),p(.375,.56+j,.070),p(.36,.635+j,.085)],260*q)
        for i,(x1,y1,x2,y2,x3,y3,r_) in enumerate(((.415,.665,.468,.70,.475,.905,.036),(.385,.685,.425,.745,.418,.945,.039),(.350,.690,.358,.755,.338,.950,.039),(.318,.680,.290,.735,.258,.925,.036),(.315,.640,.232,.655,.190,.835,.034))): B+=c([p(.36+(x1-.36)*.4,.64+j,.060),p(x1,y1+j,.047),p(x2,y2+j,r_*1.12),p((x2+x3)/2+.004,(y2+y3)/2+j*.5,r_*.92),p(x3,y3,r_*.55)],(330+18*i)*q)
        B+=c([p(.17,.44,.13),p(.10,.62,.15),p(.03,.86,.17)],150*q) if not tall else c([p(.33,.235+j,.082),p(.26,.335,.090)],235*q)+c([p(.26,.335,.090),p(.18,.455,.098)],140*q)+c([p(.18,.455,.098),p(.10,.58,.10),p(.02,.80,.10)],20*q)
        arms.append(F.bones(B))
    face=np.where(g['giant'][0]>.01,430*q+g['giant'][0]*gs*.95,-1e4).astype(f32); limbs=np.maximum(*arms)
    def crowd(base,big,rules,seed):
        ok=base>-5e3; b=np.where(ok,base,0).astype(f32); bs=F.B(b,26); gx,gy=cv2.Sobel(bs,cv2.CV_32F,1,0,scale=1/8),cv2.Sobel(bs,cv2.CV_32F,0,1,scale=1/8); k4=4; occ=np.zeros((H//k4+1,W//k4+1),np.uint8); o=[]; g_=np.random.default_rng(seed); ar=W*H/(3840*2160*u*u)
        for s,n,lap in ((165,90,.60),(128,700,.58),(96,3000,.56),(70,9000,.55),(50,26000,.55),(35,50000,.56),(24,60000,.62)):
            if s>big: continue
            for x,y,a1,a2,a3,a4,a5,a6 in zip(g_.uniform(0,W-1,n),g_.uniform(0,min(H-1,yf(.95)),n),g_.uniform(.85,1.18,n),g_.normal(0,.40,n),g_.integers(0,IDN,n),g_.choice([-1,1],n),g_.uniform(-.22,.10,n),g_.uniform(0,6.28,n)):
                a,c_=int(x),int(y)
                if not ok[c_,a] or occ[c_//k4,a//k4]: continue
                k=s*a1; pt=rules(a,c_,k)
                if pt is None: continue
                k*=u; cv2.circle(occ,(a//k4,c_//k4),max(1,int(k*lap/k4*1.25)),1,-1); p_,q_=gx[c_,a],gy[c_,a]; sl=math.hypot(p_,q_); o.append((x,y,k,a2,max(.62,1/math.sqrt(1+.5*sl*sl)),math.atan2(q_,p_),a3,a5,a4,a6,pt))
        return np.array(o,f32)
    G0,GD=g['giant']; yl=yf(.60)
    big_=lambda s:(lambda a,b,k:None if k>(150 if b<yl else 62) else s)
    def rules0(a,b,k):
        if GD[b,a]>.4 or (G0[b,a]>.30 and k>86): return None
        return 3 if face[b,a]>hill[b,a] else 0
    A=np.concatenate([crowd(np.maximum(hill,face),999,rules0,4),crowd(arms[0],150,big_(1),14),crowd(arms[1],150,big_(2),15)]); S=crowd(sleep,150,lambda a,b,k:0,9)
    return dict(F=F,G=G,gs=gs,cx=cx,cy=cy,hz=hz,yf=yf,U=U_,v=v,g=g,hill=hill,sleep=sleep,arms=arms,face=face,A=A,S=S,q=q,XF=XF)
def sky(w,t,amt=1.,flash=0.,hole=None):
    """Grey, heavy, turning; and it has been listening the whole time."""
    F=w['F']; X,Y,u,W,H=F.X,F.Y,F.u,F.W,F.H; hx,hy=w['cx'],w['cy']-w['gs']*.25; R=np.hypot(X-hx,(Y-hy)*1.12)/u; TH=np.arctan2((Y-hy)*1.12,X-hx); w1,w2=F.n(800,800,5,21,dx=t*46,dy=t*9),F.n(1800,1400,3,22,dx=t*20); sp=TH*2+R/520+.55*w2+t*.10; cz=ss(120,900,R); sb=F.B((np.sin(sp*1.5)*.5*cz+np.sin(sp*4.+w1*.8)*.42*cz+w1*.42-np.abs(F.n(330,300,4,33,dx=t*60))*.42)*88*u,4); sk=[]
    for i,(x,y,s,a) in enumerate(((.085,.12,300,-.5),(.235,.085,250,-.3),(.335,.30,120,-.4),(.77,.09,255,.32),(.925,.15,310,.5),(.66,.27,110,.4),(.035,.47,230,-.7),(.97,.50,230,.7),(.15,.40,130,-.5),(.86,.38,120,.6))):
        dr=.012*math.sin(t*.35+i*2.1); m=.5+.5*math.sin(t*.8+i*1.9); idn=(0,3,6,8,11,4,9,2,12,14)[i]; sk.append(inst((x+dr)*W,(y+.010*math.cos(t*.4+i))*H,s*u*(1+.04*math.sin(t*.5+i)),a+.06*math.sin(t*.4+i),.88,0,ID[f'f{idn}_0'],ID[f'f{idn}_2'],m,1 if i%2 else -1,-.10))
    f2=Field(W,H) if False else F; keep=[getattr(F,k,None) for k in ('Z','U','V','S','K','T','I','base')]; F.splat(sb,sk,.70); er=ss(-3.,-1.3,w1+.5*w2)*(.55+.45*ss(-.8,.6,F.n(1500,900,2,71,dx=t*70)+.6)); wg=ss(.30,.85,F.B((F.I>=0).astype(f32),40)*er); sZ=F.B(sb+(F.Z-sb)*wg,2.2); sd=F.B(F.K,4)*wg
    for k,a in zip(('Z','U','V','S','K','T','I','base'),keep): setattr(F,k,a)
    d,_,O=F.light(sZ,(.10+.5*math.sin(t*.5),.72,.50),36,4.); ao=F.ao(sZ,(12,40,140)); hal=np.exp(-(R/1340)**2.2); sT=(.08+.85*d*(.30+.70*O))*ao**1.3*(1-.80*sd)*(.36+.50*hal+.55*flash)+.13*hal**2+.10*flash; sT=np.clip(sT*amt,0,1.05); si=F.ink(sT*.95+.06,(R*u+.30*sZ+70*u*w2)/(8.5*u),TH*70+R/40); return (si*.5+.5*ss(.02,.95,sT))*(.30+.70*sT)*240+8
def bolts(w,sv,seed,k,x0,x1):
    F=w['F']; W,H=F.W,F.H; g=np.random.default_rng(seed); o=np.zeros((H,W),f32)
    def go(x,y,x2,y2,wd,dp):
        P=[(x,y),(x2,y2)]; am=math.hypot(x2-x,y2-y)*.16
        for _ in range(7): P=[p for a,b in zip(P,P[1:]) for p in (a,((a[0]+b[0])/2+g.normal(0,am),(a[1]+b[1])/2+g.normal(0,am*.6)))]+[P[-1]]; am*=.52
        for i,(a,b) in enumerate(zip(P,P[1:])): cv2.line(o,(int(a[0]*8),int(a[1]*8)),(int(b[0]*8),int(b[1]*8)),1.,max(1,int(wd*(1-.6*i/len(P)))),cv2.LINE_AA,3)
        if dp<2:
            for _ in range(3): a=P[int(g.uniform(.2,.8)*len(P))]; go(a[0],a[1],a[0]+(x2-x)*g.uniform(.2,.5)+g.normal(0,130*F.u),a[1]+(y2-y)*g.uniform(.25,.5),wd*.5,dp+1)
    go(W*x0,-20,W*x1,H*.52,10*F.u,0); bg=np.clip(F.B(o,18)*1.6+F.B(o,90)*3.2,0,1.2)*120*k; return (sv+bg)*(1-o*k)+255*o*k
def shift(a,dy,fill): return a if abs(dy)<.5 else cv2.warpAffine(a,f32([[1,0,0],[0,1,dy]]),(a.shape[1],a.shape[0]),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=fill)
def body(w,t,rise=1.,hands=(1.,1.),mouth=1.,awake=1.,breath=0.,flash=0.,sun=0.,scream=True,calm=0.):
    """Returns the drawing and its silhouette. rise 0: a hill. rise 1: it is looking at you."""
    F,G,gs,cx,cy,yf,q,u=[w[k] for k in ('F','G','gs','cx','cy','yf','q','u')] if 'u' in w else [w[k] for k in ('F','G','gs','cx','cy','yf','q')]+[w['F'].u]; X,Y=F.X,F.Y; H,W=F.H,F.W; a0=.5+.5*math.sin(t*2.2)
    dh=(1-rise)*G*.80+G*.5*math.exp(-rise*30)+4*u*math.sin(t*1.3); da=[(1-min(1,h))*G*1.05-(math.sin(math.pi*min(1,h))*.30*G if h<1 else 0) for h in hands]; ds=(rise**2)*G*.50-breath*.012*G; g1,k1=w['g']['giant']; g0,k0=w['g']['giant_shut']; gm=g0*(1-mouth)+g1*mouth; gd=shift(k0*(1-mouth)+k1*mouth,dh,0.); fz=np.where(gm>.01,430*q+gm*gs*.95,-1e4).astype(f32); fz=shift(fz,dh,-1e4)
    hl=w['hill'] if rise>.02 else np.full((H,W),-1e4,f32); hl=shift(hl,(1-rise)*G*.62,-1e4); sl=shift(w['sleep'],ds,-1e4)*1. ; sl=np.where(sl>-5e3,sl*(1+.05*breath),-1e4); arms=[shift(a,d,-1e4) for a,d in zip(w['arms'],da)]; lim=np.maximum(*arms); rest=np.maximum(np.maximum(hl,fz),sl); base=np.maximum(rest,lim); ok=base>-5e3; lm=(lim>rest)&ok; b0=np.where(ok,base,0).astype(f32); base=np.where(ok,F.B(b0,8)/np.maximum(F.B(ok.astype(f32),8),.05),0).astype(f32)
    L=[]; off={0:(1-rise)*G*.62,1:da[0],2:da[1],3:dh}; A=w['A'] if rise>.02 or max(hands)>.02 else w['A'][:0]
    for src,o_ in ((A,off),(w['S'],None)):
        if o_ is None and ds>G*.55: continue
        for x,y,s,a,sq,sd,i,lf,fl,ph,pt in src:
            yy=y+(o_[int(pt)] if o_ else ds)
            if yy<-s*2 or yy>H+s*2: continue
            xi,yi=int(x),min(H-1,max(0,int(yy)))
            if not ok[yi,xi] or (o_ is not None and (int(pt) in (1,2))!=bool(lm[yi,xi])) or (o_ is None and lm[yi,xi]): continue
            m=.5+.5*math.sin(t*(1.1+.5*math.sin(ph*7))+ph); m=m*(.25+.75*awake)*(1-calm); j=int(i)
            i0,i1,wt=(ID[f'f{j}_0'],ID[f'f{j}_1'],m*2) if m<.5 else (ID[f'f{j}_1'],ID[f'f{j}_2'],m*2-1)
            L.append((x,yy,s,a+.05*math.sin(t*.9+ph),sq,sd,i0,i1,wt,fl,lf+.13*math.sin(t*.8+ph*3)*(.3+.7*awake),0))
    if scream and mouth>.3 and rise>.6:                                    # inside the scream there is another one, and it is hers
        P=lambda uu,vv:(cx+uu*gs*(1+.17*vv),cy+vv*gs+dh); z=ss(.3,1.,mouth); x,y=P(-.02,.95+.10*(1-z)); L.append(inst(x,y,gs*.205,.07+.04*math.sin(t*2),1,0,ID['her_half'],ID['her_pain'],.5+.5*math.sin(t*3.),1,.55*z,2))
        for n,(uu,vv,k,a,i) in enumerate(((-.20,1.12,.115,-.35,0),(-.09,1.20,.13,-.1,2),(.05,1.19,.14,.12,3),(.17,1.12,.12,.4,5),(-.24,.98,.085,-.7,4),(.22,.95,.09,.75,1))): x,y=P(uu,vv+.05*math.sin(t*2.6+n)); L.append(inst(x,y,k*gs*z,a+.12*math.sin(t*3.1+n*2),1,0,ID[f'arm{i}_0'],ID[f'arm{i}_1'],.5+.5*math.sin(t*4+n),1,1.9,1))
        for uu,vv,k,a,i in ((-.345,-.10,.105,.12,4),(.335,-.10,.105,-.12,9)): x,y=P(uu,vv); L.append(inst(x,y,k*gs,a+.1*math.sin(t*1.7+i),1,0,ID[f'f{i}_1'],ID[f'f{i}_2'],.5+.5*math.sin(t*2+i),1,.8,3))
    F.splat(base,L,.40+.55*awake); Z=F.Z; hm=ok|(F.I>=0); tg=F.T; la=(-.50+sun,-.66,.44); lb=(.86,-.30,.26); d,n,O=F.light(Z,la,52,3.); dm,_,Om=F.light(base,la,34,14.); d2,_,O2=F.light(Z,lb,32,3.); dm2,_=F.light(base,lb,shadow=False); ao=F.ao(Z); aom=F.ao(base,(70,220))
    T=.03+1.05*d*(.10+.90*O)*(.30+.70*Om)*(.35+.80*ss(-.05,.85,dm))+(.62+.7*flash)*d2*(.15+.85*O2)*ss(.02,.7,dm2)*(.35+.65*ss(W*.42,W*.66,X)); T*=ao**1.3*(.40+.60*aom); T*=(1+.45*flash)*(.40+.60*awake)*np.where(F.I<0,.18,1); dep=ss(.15,.9,gd)*(~lm); v=(Y-cy-dh)/gs; uu=(X-cx)/(gs*(1+.17*np.clip(v,-1.4,1.6))); T*=(1-.93*F.K)*np.where(tg>0,.10,1-.93*dep)
    gxs=np.clip((-cv2.Sobel(F.B(Z,1.5),cv2.CV_32F,1,0,scale=1/8)*-.45-cv2.Sobel(F.B(Z,1.5),cv2.CV_32F,0,1,scale=1/8)*.62+.42)*n,0,1); md=((np.abs(uu)/.31)**2.3+(np.abs(v-.85)/.44)**2.3)**(1/2.3); tooth=ss(1.,.95,md)*ss(.45,.2,gd)*(tg==0)*(~lm)*mouth*(rise>.5); T+=(tooth*.55+np.where(tg==2,1.25,np.where(tg==1,.95*ss(1.40,1.16,v),np.where(tg==3,.42,0)))*np.where(tg==2,.35+.65*ss(.62,.85,v),1))*gxs*(1-.93*F.K)*(.35+.65*ao); jaw=ss(.35,.75,v)*ss(1.75,1.45,v)*ss(.9,.5,np.abs(uu))*ss(1.,1.08,md)*(~lm)*(rise>.5); T+=jaw*.42*gxs*(1-.9*F.K)*ao
    T*=np.where((tg>0)|(tooth>.3),1.6,1)*(1-.60*ss(yf(.60),yf(.88),Y)*(~lm)*ss(.55,.9,np.abs(uu))*rise); T=(1-np.exp(-T*2.15))*1.07; k=F.flesh(T)
    if rise>.3:                                                              # it has been crying for a very long time
        g=np.random.default_rng(3); tr=np.zeros((H,W),f32)
        for s in (-1,1):
            for _ in range(56):
                x=cx+s*gs*g.normal(.35,.055); y=cy-gs*.02+dh; wd=g.uniform(2,11)*u; ln=g.uniform(.25,1.25)*gs*(.82+.18*math.sin(t*.8+_)); jj=g.normal(0,1.4,60).cumsum()*u; ys=y+ln*np.linspace(0,1,60); xs=x+jj+s*1.35*np.arange(60)*u; P=np.int32(np.stack([xs,ys],1)*8); cv2.polylines(tr,[P],False,1.,max(1,int(wd)),cv2.LINE_AA,3); cv2.circle(tr,(int(xs[-1]),int(ys[-1])),max(1,int(wd*.9)),1.,-1,cv2.LINE_AA)
        tr*=np.where(lm,0,1); te=np.clip(tr-cv2.warpAffine(tr,f32([[1,0,max(1,3*u)],[0,1,0]]),(W,H)),0,1); k=k*(1-.93*tr)+tr*8+te*170
    return k,hm,gd
def plain(w,t,mx,my,pool=1.,arms=1.,reach=1.,back=0.):
    """The ground, and everyone who came down here before him and did not go home."""
    F=w['F']; X,Y,u,W,H,hz=F.X,F.Y,F.u,F.W,F.H,w['hz']; dn=H*1.10-hz; gT=np.clip(.10+.62*pool*np.exp(-((X-mx)/(470*u))**2-((Y-my)/(90*u))**2)+.05*F.n(300,40,4,12),0,1); gv=F.ink(gT,(Y+9*u*F.n(500,90,3,13,dx=t*6))/((4+6*ss(hz,H,Y))*u+.8),(X*.5+Y)/(14*u))*(.6+.4*gT)*235+7
    if arms<=0: return gv,None,None
    g=np.random.default_rng(12); L=[]; sc=W/(3840*u)
    for i in range(int(520*max(.55,sc))):
        r=g.random(12); y=hz+dn*r[0]**1.35; p=(y-hz)/dn; x=-60*u+(W+120*u)*r[1]; k=(34+270*p**1.12)*(.75+.5*r[2])*u
        if abs(x-mx)<(300+980*p**1.1)*u*max(.5,min(1,sc))+(r[3]-.5)*70*u: continue
        gr=min(1.,max(0.,arms*1.6-r[4]*.6)); gr=gr*gr*(3-2*gr)
        if gr<=0: continue
        L.append(inst(x,y-k*(.55*gr-1.5*(1-gr)),k,(mx-x)/W*.75*reach+(r[5]-.5)*.7+.10*math.sin(t*(1.6+r[6])+i),1,0,ID[f'arm{int(r[7]*8)}_0'],ID[f'arm{int(r[7]*8)}_1'],.5+.5*math.sin(t*(2.+1.5*r[8])+i*1.7),1 if r[9]<.5 else -1,y*3./k,0)+(y,))
    L.sort(key=lambda a:a[-1]); L=[a[:-1] for a in L]; keep=[getattr(F,k,None) for k in ('Z','U','V','S','K','T','I','base')]; F.splat(np.zeros((H,W),f32),L,.9); am=F.I>=0; lf=np.array(L,f32)[np.maximum(F.I,0),10]; loc=(F.Z-lf*F.S)/np.maximum(F.S,1); lz=F.B(loc*F.S*am,1.5); gx,gy=cv2.Sobel(lz,cv2.CV_32F,1,0,scale=1/8),cv2.Sobel(lz,cv2.CV_32F,0,1,scale=1/8); sd=np.sign(mx-X); ad=np.clip((-gx*sd*.62-gy*.62*-1*-1*-1+.18)/np.sqrt(gx*gx+gy*gy+1),0,1); T=ad*2.3*np.exp(-np.abs(X-mx)/(max(W,1500*u)*.40))*(.35+.65*pool)+.07; T*=ss(1.15,-.6,F.V)*.9+.1; T*=1-.55*ss(H*.94,H*1.02,Y); T=1-np.exp(-T*2.2); Zm=np.where(am,F.Z,0).astype(f32); T*=1-.85*np.clip((F.B(Zm,4)-Zm)/(9*u),0,1); S=F.S; k=F.ink(T,(F.V*S+loc*S*.7)/np.clip(S/22,2.4*u+1.2,7.5*u),(F.U*S)/(6.5*u)); k=np.where(S<34*u,ss(.1,.6,T),k); av=k*(.65+.35*T)*235+6; hy=np.where(S<0,0,am)
    for q_,a in zip(('Z','U','V','S','K','T','I','base'),keep): setattr(F,q_,a)
    return gv,av,cv2.GaussianBlur(hy.astype(f32),(0,0),max(.6,1.4*u))
def land(W,H,t,mx=.497,my=.938,pool=1.,arms=1.,skyk=1.,flash=0.,bolt=None,fog=1.,reach=1.,**k):
    """The whole place. Everything in it is breathing."""
    w=world(W,H); F=w['F']; X,Y,u=F.X,F.Y,F.u; hz=w['hz']; G=w['G']; MX,MY=mx*W,my*H; sv=sky(w,t,skyk,flash)
    if bolt: 
        for sd,kk,x0,x1 in bolt: sv=bolts(w,sv,sd,kk,x0,x1) if kk>.05 else sv
    bd,hm,gd=body(w,t,flash=flash,**k); gv,av,am=plain(w,t,MX,MY,pool,arms,reach); a=cv2.GaussianBlur(hm.astype(f32),(0,0),max(.6,1.3*u)); hb=ss(w['yf'](.965),w['yf'](.90),Y+10*u*F.n(300,300,3,77)); f=np.where(Y<hz,sv,gv); f=np.where(Y<hz,f+(1-a)*F.B(hm.astype(f32),40)*38,f); f=f*(1-a*hb)+bd*a*hb
    mist=np.exp(-((Y-w['yf'](.885))/(G*.040))**2)*(.34+.20*F.n(900,120,4,61,dx=t*50))+.95*pool*np.exp(-((X-MX)/(330*u))**2-((Y-(MY-.033*G))/(G*.045))**2); mist=np.clip(mist*fog,0,.94)[...,None]; f=np.repeat(np.clip(f,0,255)[...,None],3,2).astype(f32); f=f*(1-mist)+mist*(.82+.18*(.5+.5*np.cos((Y+30*u*F.n(900,200,3,63,dx=t*30))/(8*u)*2*np.pi)))[...,None]*f32([214,211,205])
    if av is not None: f=f*(1-am[...,None])+av[...,None]*am[...,None]
    return u8(f),w
