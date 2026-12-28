"""Three skies, drawn from nothing: 2000 x 2500 each, with the eye line at 1250."""
import numpy as np,cv2,math
from props import nz,sm,line,curve,mask
f32=np.float32; W,H,C=2700,2500,1350; pi=math.pi
Y,X=np.mgrid[0:H,0:W].astype(f32); U=X-C; V=Y-H/2
mix=lambda a,b,m:a+(b-a)*(m[...,None] if np.ndim(m)==2 else m)
def rgb(*c): return f32(c[::-1])
def grad(v,S): x=[s[0] for s in S]; return np.dstack([np.interp(v,x,[s[k] for s in S]) for k in(3,2,1)]).astype(f32)
def swirl(seed,s,oct_=3,warp=1.6):
    """Noise that has been stirred."""
    a,b=nz(H,W,s,seed),nz(H,W,s,seed+1); a2,b2=nz(H,W,s*.4,seed+2),nz(H,W,s*.4,seed+3); mx=X+warp*s*.55*a+warp*s*.2*a2; my=Y+warp*s*.55*b+warp*s*.2*b2; o=0; k=1.
    for i in range(oct_): o=o+k*cv2.remap(nz(H,W,s/2**i,seed+10+i),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); k*=.5
    return o/1.75
def contour(n,k,w=.10): q=np.abs(((n*k)%1)-.5)*2; g=np.hypot(cv2.Sobel(n,cv2.CV_32F,1,0),cv2.Sobel(n,cv2.CV_32F,0,1))/8*k*2; return 1-sm(q/np.maximum(g,1e-4),w*8,w*8+1.6)
def stars(seed,n,big,col=(1.,.95,.9)):
    r=np.random.default_rng(seed); S=np.zeros((H,W),f32); S[r.integers(0,H,n),r.integers(0,W,n)]=r.random(n)**4*9+.7; S=cv2.GaussianBlur(S,(0,0),.95)*5.5; im=np.zeros((H,W),np.uint8)
    for _ in range(big):
        x,y,q=r.integers(40,W-40),r.integers(40,H-40),r.uniform(6,24)
        for a in(0,pi/2): dx,dy=math.cos(a)*q,math.sin(a)*q; cv2.fillPoly(im,[np.int32(np.array([(x+dx,y+dy),(x+dy*.07,y-dx*.07),(x-dx,y-dy),(x-dy*.07,y+dx*.07)])*16)],255,cv2.LINE_AA,4)
        cv2.circle(im,(int(x),int(y)),max(1,int(q*.14)),255,-1,cv2.LINE_AA)
    S=np.clip(S+fl(im)/255+cv2.GaussianBlur(fl(im),(0,0),7)/255*1.6,0,1.5); return S[...,None]*f32(col)*255
fl=lambda a:a.astype(f32)
def sea_sky():
    c=grad(V,[(-1250,5,8,44),(-800,8,28,92),(-420,14,78,132),(-150,42,150,172),(0,150,226,208)]); n=swirl(3,420); m=swirl(23,250)
    band=np.zeros((H,W),f32); c*=(1+.10*n+.06*m)[...,None]
    s=stars(5,2600,46,(1.,.98,.86)); c+=s*(sm(-V,250,800)*(1-.75*band))[...,None]
    # aurora: curtains, folded
    for k,(h0,a,col,ph) in enumerate(((-640,150,rgb(60,255,170),0.),(-820,190,rgb(90,190,255),2.),(-500,110,rgb(170,110,255),4.))):
        f=h0+a*np.sin(X/310+ph)+a*.5*np.sin(X/131+ph*2)+a*.18*np.sin(X/47+ph); d=V-f; ray=.45+.55*np.abs(np.sin(X/13+3*np.sin(X/97+ph)))*(.6+.4*np.sin(X/5.1)); g=np.where(d<0,np.exp(d/(230+90*np.sin(X/160+ph))),np.exp(-d/16)); c+=(g*ray*.40)[...,None]*col
    mx,my,R=430,-500,300; d=np.hypot(U-mx,V-my); t=nz(H,W,90,41)*.5+nz(H,W,30,42)*.3; disc=1-sm(d,R-2,R+2); face=(.92+.16*t-.16*sm((U-mx+V-my)/R,-.2,1.4))[...,None]*rgb(255,250,214)
    for q in range(26): r=np.random.default_rng(200+q); a=r.uniform(0,6.3); e=r.uniform(0,.86)*R; z=r.uniform(8,38); dd=np.hypot(U-mx-e*math.cos(a),V-my-e*math.sin(a)); face*=(1-.17*(1-sm(dd,z*.75,z))+.13*np.exp(-((dd-z)/3.5)**2))[...,None]
    c=mix(c,face,disc); c*=(1-.55*np.exp(-((d-R)/2.6)**2))[...,None]; c+=(np.exp(-np.maximum(d-R,0)/150)*(1-disc)*120+np.exp(-((d-R*1.5)/7)**2)*34)[...,None]*rgb(180,255,236)/255*1.
    hz=np.exp(-(V/70)**2); return np.clip(c+(hz*90)[...,None]*rgb(170,255,230)/255,0,320)
def stage_hall():
    """Balcony over balcony, all the way up into the gold."""
    c=grad(V,[(-1250,26,4,20),(-700,60,10,26),(-200,96,20,28),(200,60,10,20),(1250,20,3,10)]); r=np.random.default_rng(77); im=np.clip(c,0,255).astype(np.uint8); cx=C
    def tier(h0,sag,H1,rows,sz,lit):
        nonlocal im
        x=np.arange(0,W+20,20.); f=lambda x:H/2+h0+sag*(((x-cx)/1000)**2)
        # the dark behind them, with arches and lamps
        P=np.vstack([np.stack([x,f(x)-H1],1),np.stack([x,f(x)],1)[::-1]]); m=mask((H,W),P); bk=grad((V-h0+H1)/H1,[(0,120,34,30),(.35,58,10,22),(1,30,4,14)]); im=np.clip(mix(fl(im),bk*lit,m),0,255).astype(np.uint8)
        for k in range(-9,10):
            ax=cx+k*158; y1=f(ax); Q=[(ax-58,y1),(ax-58,y1-H1*.55)]+[(ax-58*math.cos(a),y1-H1*.55-58*math.sin(a)*1.0) for a in np.linspace(0,pi,18)]+[(ax+58,y1-H1*.55),(ax+58,y1)]; cv2.fillPoly(im,[np.int32(np.array(Q)*16)],tuple(int(v*lit) for v in(22,8,40)),cv2.LINE_AA,4); line(im,Q,5,tuple(int(v*lit) for v in(70,150,216))); line(im,np.array(Q)*1.+np.array([0,7]),2,(20,30,70))
            for s in(-1,1):                                                        # velvet, tied back
                for j in range(7): u=j/6; p=curve([(ax+s*(54-u*34),y1-H1*.55-30+u*8),(ax+s*(50-u*22),y1-H1*.34),(ax+s*54,y1-H1*.20),(ax+s*(56-u*8),y1)],10,False); line(im,p,7-j*.6,tuple(int(v*lit) for v in(26+j*5,14+j*4,(150,96,180,110,196,120,150)[j])))
        for rr in range(rows):                                                       # everybody
            for k in range(int(W/(sz*1.45))+2):
                hx=k*sz*1.45+(rr%2)*sz*.7+r.uniform(-3,3); hy=f(hx)-22-(rows-1-rr)*sz*1.02+r.uniform(-4,4); L=lit*r.uniform(.66,1.12)*(.62+.38*rr/max(rows-1,1)); sk=(int(118*L),int(166*L),int(232*L)); co=[(40,34,92),(66,44,40),(52,30,30),(34,40,120),(80,70,60)][r.integers(0,5)]; co=tuple(int(v*L*1.25) for v in co); z=sz*.36
                cv2.ellipse(im,(int(hx),int(hy+z*2.6)),(int(z*1.75),int(z*2.)),0,180,360,co,-1,cv2.LINE_AA); cv2.ellipse(im,(int(hx),int(hy+z*2.6)),(int(z*1.75),int(z*2.)),0,180,360,(12,6,18),1,cv2.LINE_AA)
                if r.random()<.62:
                    up=r.random()<.55
                    for s in(-1,1): e=(hx+s*z*(1.9 if up else .5),hy-(z*1.7 if up else -z*1.5)); line(im,[(hx+s*z*1.4,hy+z*1.7),(hx+s*z*(2.2 if up else 1.6),hy+z*.4 if up else hy+z*2.),e],max(2,z*.42),co); cv2.circle(im,(int(e[0]),int(e[1])),max(2,int(z*.34)),sk,-1,cv2.LINE_AA)
                cv2.ellipse(im,(int(hx),int(hy)),(int(z*.82),int(z)),0,0,360,sk,-1,cv2.LINE_AA); hc=(18,14,26) if r.random()<.7 else tuple(int(v*L) for v in(70,110,160)); cv2.ellipse(im,(int(hx),int(hy-z*.25)),(int(z*.90),int(z*.84)),0,180,360,hc,-1,cv2.LINE_AA)
                if z>7: cv2.circle(im,(int(hx-z*.3),int(hy+z*.12)),1,(16,10,20),-1); cv2.circle(im,(int(hx+z*.3),int(hy+z*.12)),1,(16,10,20),-1); cv2.ellipse(im,(int(hx),int(hy+z*.42)),(max(1,int(z*.3)),max(1,int(z*.2))),0,0,180,(24,20,90),-1,cv2.LINE_AA)
        # the gilded front
        bh=74; P=np.vstack([np.stack([x,f(x)-6],1),np.stack([x,f(x)+bh],1)[::-1]]); m=mask((H,W),P); d=(Y-(H/2+h0+sag*((X-cx)/1000)**2))/bh; g=grad(d,[(-.1,255,236,170),(.10,240,180,88),(.5,196,112,44),(.85,120,54,26),(1.05,60,20,18)])*lit; im=np.clip(mix(fl(im),g,m),0,255).astype(np.uint8); dk=(18,20,52); hi=tuple(int(v*lit) for v in(178,232,255))
        for o,w in((-6,5),(6,3),(14,2),(58,2),(66,3),(74,6)): line(im,np.stack([x,f(x)+o],1),w,dk)
        line(im,np.stack([x,f(x)-1],1),4,hi)
        for k in range(-18,19):
            ax=cx+k*79.; y=f(ax)+36
            for s in(-1,1): t=np.linspace(0,4.4,22); p=np.stack([ax+s*(8+ (18-3.6*t)*np.cos(t)+6),y+(18-3.6*t)*np.sin(t)*.9],1); line(im,p,3,dk); line(im,p-np.array([1.2,1.6]),1.3,hi)
            cv2.circle(im,(int(ax),int(y)),8,tuple(int(v*lit) for v in(150,214,255)),-1,cv2.LINE_AA); cv2.circle(im,(int(ax),int(y)),8,dk,2,cv2.LINE_AA)
            if k%2==0: cv2.circle(im,(int(ax+39),int(f(ax+39)-16)),7,(190,240,255),-1,cv2.LINE_AA); GL.append((ax+39,f(ax+39)-16,1.*lit))
    GL=[]
    for h0,sag,H1,rows,sz,lit in((-900,-150,210,3,24,.62),(-640,-120,220,3,30,.74),(-370,-84,226,3,36,.86),(-90,-40,232,3,44,.98)): tier(h0,sag,H1,rows,sz,lit)
    # the ceiling: ribs running to one great light
    top=np.clip((-V-930+150*((X-cx)/1000)**2*-1)/60,0,1); a=np.arctan2(V+1500,U); d=np.hypot(U,(V+1500)*1.5); cei=grad(d/900,[(0,255,226,150),(.35,206,120,60),(.8,120,40,36),(1.4,60,12,24)]); rib=np.abs(np.sin(a*24)); cei*=(.55+.45*sm(rib,.10,.26))[...,None]; ring=np.abs(((d/92)%1)-.5)*2; cei*=(.62+.38*sm(ring,.06,.18))[...,None]; im=mix(fl(im),cei,top)
    # stalls: heads up to the edge of the stage
    st=np.clip(im,0,255).astype(np.uint8); m=mask((H,W),[(0,H/2+30),(W,H/2+30),(W,H),(0,H)]); st=np.clip(mix(fl(st),grad(V,[(0,70,14,22),(500,34,6,16),(1200,16,2,10)]),m),0,255).astype(np.uint8)
    for rr in range(13):
        q=rr/12; y0=H/2+62+q**1.5*620; z=11+q*34
        for k in range(int(W/(z*2.7))+2):
            hx=k*z*2.7+(rr%2)*z*1.3+r.uniform(-4,4); hy=y0+r.uniform(-5,5)+30*q*((hx-cx)/1000)**2; L=(.95-.45*q)*r.uniform(.8,1.1); co=tuple(int(v*L) for v in[(52,34,110),(70,48,46),(48,30,36),(40,44,130)][r.integers(0,4)]); hc=tuple(int(v*L) for v in[(30,20,30),(46,58,96),(24,20,24)][r.integers(0,3)])
            cv2.ellipse(st,(int(hx),int(hy+z*2.5)),(int(z*1.6),int(z*1.9)),0,180,360,co,-1,cv2.LINE_AA); cv2.ellipse(st,(int(hx),int(hy+z*2.5)),(int(z*1.6),int(z*1.9)),0,180,360,(10,5,16),2,cv2.LINE_AA)
            if r.random()<.5:
                for s in(-1,1): e=(hx+s*z*r.uniform(1.5,2.1),hy-z*r.uniform(1.2,2.4)); line(st,[(hx+s*z*1.3,hy+z*1.5),(hx+s*z*2.1,hy+z*.2),e],z*.4,co); cv2.circle(st,(int(e[0]),int(e[1])),int(z*.32)+1,tuple(int(v*L) for v in(120,170,236)),-1,cv2.LINE_AA)
            cv2.ellipse(st,(int(hx),int(hy)),(int(z*.86),int(z)),0,0,360,hc,-1,cv2.LINE_AA); cv2.ellipse(st,(int(hx),int(hy)),(int(z*.86),int(z)),0,200,330,tuple(int(v*L) for v in(120,190,250)),2,cv2.LINE_AA)
    c=fl(st); g=np.zeros((H,W),f32); [cv2.circle(g,(int(a),int(b)),5,float(k),-1) for a,b,k in GL]; c+=(cv2.GaussianBlur(g,(0,0),16)*26+cv2.GaussianBlur(g,(0,0),60)*90)[...,None]*rgb(255,196,110)/255*40
    # the chandelier
    ch=np.zeros((H,W,3),np.uint8); G=np.zeros((H,W),f32); gx0,gy0=cx-330,H/2-930
    line(ch,[(gx0,0),(gx0,gy0-150)],7,(90,170,230))
    for q,(rx,yy,nn) in enumerate(((300,60,26),(214,-24,20),(128,-96,13),(56,-150,7))):
        cv2.ellipse(ch,(int(gx0),int(gy0+yy)),(rx,int(rx*.23)),0,0,360,(60,130,206),9,cv2.LINE_AA); cv2.ellipse(ch,(int(gx0),int(gy0+yy)),(rx,int(rx*.23)),0,0,360,(170,230,255),3,cv2.LINE_AA)
        for k in range(nn):
            a=2*pi*k/nn; px,py=gx0+rx*math.cos(a),gy0+yy+rx*.23*math.sin(a); line(ch,[(px,py),(px,py-26)],5,(200,236,250)); cv2.ellipse(ch,(int(px),int(py-36)),(5,11),0,0,360,(220,250,255),-1,cv2.LINE_AA); cv2.circle(G,(int(px),int(py-36)),6,1.,-1)
            for j in range(4): cv2.ellipse(ch,(int(px),int(py+14+j*15)),(4,7),0,0,360,((236,214,190),(190,226,255),(246,236,214),(150,206,255))[(j+k)%4],-1,cv2.LINE_AA)
        if q<3: r2,y2=((214,-24),(128,-96),(56,-150))[q]; [line(ch,curve([(gx0+rx*math.cos(a),gy0+yy+rx*.23*math.sin(a)),(gx0+(rx+r2)*.42*math.cos(a),gy0+(yy+y2)*.5+16),(gx0+r2*math.cos(a),gy0+y2+r2*.23*math.sin(a))],10,False),3,(150,210,246)) for a in np.linspace(0,2*pi,nn,endpoint=False)]
    m=(ch.max(2)>0).astype(f32); m=cv2.GaussianBlur(m,(0,0),.8); c=mix(c,fl(ch),m); c+=(np.clip(G,0,1)*200+cv2.GaussianBlur(G,(0,0),12)*900+cv2.GaussianBlur(G,(0,0),90)*3400)[...,None]*rgb(255,214,140)/255
    return np.clip(c*1.06,0,330)
def deep_sky():
    c=grad(V,[(-1250,8,4,36),(-700,22,10,74),(-300,66,26,128),(-60,176,74,168),(0,255,170,170),(400,120,50,140),(1250,30,12,70)]); n=swirl(61,520,4); m=swirl(91,240,3)
    gx0,gy0=-380,-560; a=.62; ux=(U-gx0)*math.cos(a)+(V-gy0)*math.sin(a); uy=(-(U-gx0)*math.sin(a)+(V-gy0)*math.cos(a))*1.95; r=np.hypot(ux,uy)+1; th=np.arctan2(uy,ux); arm=.5+.5*np.cos(2*th-6.2*np.log(r/60)+.9*m); arm=arm**1.7; fall=np.exp(-r/430); dust=.62+.5*nz(H,W,60,95)+.3*nz(H,W,22,96)
    g=arm*fall*np.clip(dust,0,1.4)*1.7; col=grad(r/900,[(0,255,244,214),(.16,255,196,170),(.40,226,110,206),(.75,96,96,240),(1.2,40,60,170)]); c+=col*np.clip(g,0,1.5)[...,None]+(np.exp(-r/64)*300)[...,None]*rgb(255,240,210)/255; ink=contour(arm*.5+n*.22,5,.13)*np.clip(fall*2.2,0,1)*sm(r,80,200); c*=(1-.45*ink)[...,None]
    neb=.55*sm(n,.02,.9)*sm(-V,40,420)*(1-np.clip(fall*1.7,0,1)); nc=grad(m,[(-.6,58,18,120),(0,150,48,170),(.5,250,120,180),(.9,255,214,190)]); c=mix(c,nc,neb*.72); c*=(1-.52*contour(n+.2*m,6,.15)*neb)[...,None]
    c+=stars(66,6800,120,(1.,.94,.92))*(sm(-V,20,300)*(1-.5*neb))[...,None]
    def planet(px,py,R,S,seed,tilt,ring=None,lx=-.55,ly=-.6):
        nonlocal c
        dx,dy=U-px,V-py; d=np.hypot(dx,dy)/R; z=np.sqrt(np.clip(1-d*d,0,1)); q=dy*math.cos(tilt)-dx*math.sin(tilt); band=np.sin(q/R*11+1.6*nz(H,W,R*.8,seed)+.6*nz(H,W,R*.2,seed+1)); L=np.clip(dx/R*lx+dy/R*ly+z*.58,0,1); s=grad(.5+.5*band,S)*(.08+1.15*L)[...,None]; hat=np.abs(np.sin((dx+dy)/5.2+z*7)); s*=(1-.55*(1-sm(hat,.10,.55))*sm(-L,-.55,-.10))[...,None]; disc=1-sm(d,1-1.6/R,1+1.6/R)
        if ring:
            e=np.hypot((dx*math.cos(tilt)+dy*math.sin(tilt)),(q)/.24)/R; rb=sm(e,1.35,1.40)*(1-sm(e,2.25,2.32))*(.45+.55*np.abs(np.sin(e*31))*(1-np.exp(-((e-1.86)/.03)**2))); rc=grad(e/2.3,[(.5,255,226,190),(.8,240,150,150),(1,150,90,190)]); back=(q<0); c=mix(c,rc*1.05,rb*back*.86)
        c=mix(c,s,disc); c+=(np.exp(-np.maximum(d-1,0)*7)*(1-disc)*70)[...,None]*f32(S[2][3:0:-1])/255
        if ring: c=mix(c,rc*1.1,rb*(~back)*.92)
    planet(470,-610,176,[(0,96,40,120),(.35,214,96,120),(.65,255,176,130),(1,255,236,196)],101,-.38,ring=True); planet(840,-250,58,[(0,20,70,140),(.4,40,150,200),(.7,130,226,230),(1,240,255,255)],111,.3); planet(-960,-240,84,[(0,70,22,92),(.4,150,50,150),(.7,238,120,170),(1,255,210,200)],121,.5)
    return np.clip(c,0,330)
if __name__=='__main__':
    import sys
    for n,f in(('sea',sea_sky),('stage',stage_hall),('deep',deep_sky)):
        if len(sys.argv)<2 or n in sys.argv[1:]: np.save(f'build_{n}.npy',f().astype(np.float16))
    cv2.imwrite('/tmp/sc.jpg',np.hstack([cv2.resize(np.clip(np.load(f'build_{n}.npy').astype(f32),0,255).astype(np.uint8),(972,900),interpolation=cv2.INTER_AREA) for n in('sea','stage','deep')]),[1,92])
