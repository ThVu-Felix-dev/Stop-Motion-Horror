"""Everything that was missing from the pictures, drawn here in the same ink: the doorway, dolphins, railway carriages."""
import numpy as np,cv2,math
f32=np.float32; sm=lambda x,a,b:(lambda v:v*v*(3-2*v))(np.clip((x-a)/(b-a),0,1)); R=np.random.default_rng(4)
def nz(h,w,s,seed):
    r=np.random.default_rng(seed); a=cv2.resize(r.random((max(3,int(h/s)+2),max(3,int(w/s)+2))).astype(f32),(w,h),interpolation=cv2.INTER_CUBIC); return (a-.5)*2
def hatch(T,k=1.,seed=0,u=None,v=None,paper=(196,204,212),ink=(22,22,25)):
    """T: how light it should be. Darker places get more pen lines, laid across each other."""
    h,w=T.shape; y,x=np.mgrid[0:h,0:w].astype(f32); u=x if u is None else u; v=y if v is None else v; n=nz(h,w,60*k,seed); n2=nz(h,w,14*k,seed+1); fine=cv2.GaussianBlur(np.random.default_rng(seed+2).random((h,w)).astype(f32),(0,0),1.); fine=(fine-.5)*4; I=np.zeros((h,w),f32)
    for i,(a,p,lo,hi) in enumerate(((.75,7.0,.25,.95),(-.55,8.2,.10,.66),(1.45,7.4,.02,.44),(.12,6.4,-.06,.28))):
        q=(u*math.cos(a)+v*math.sin(a))/(p*k)+n*1.1+n2*.18; l=np.abs((q%1)-.5)*2; d=1-sm(T,lo,hi); th=.62*d*(1+.5*n2+.25*fine); I=np.maximum(I,sm(l,1-th-.12,1-th+.12)*sm(d,.02,.18)*(.62+.38*d))
    base=(.40+.60*np.clip(T,0,1))*(1+.05*n+.035*fine); c=f32(paper)*base[...,None]; return c*(1-I[...,None]*.90)+f32(ink)*I[...,None]*.90
def line(im,P,w,col=(16,16,18),closed=False):
    """A pen line: never quite the same width twice."""
    P=np.asarray(P,float); 
    if closed: P=np.vstack([P,P[:1]])
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; n=max(8,int(d[-1]/7)); q=np.linspace(0,d[-1],n); X=np.interp(q,d,P[:,0]); Y=np.interp(q,d,P[:,1]); r=np.random.default_rng(int(d[-1]*7)%99991); wo=np.convolve(r.normal(0,1,n+8),np.ones(9)/9,'valid')
    for i in range(n-1): cv2.line(im,(int(X[i]*16),int((Y[i]+wo[i]*.8)*16)),(int(X[i+1]*16),int((Y[i+1]+wo[i+1]*.8)*16)),col,max(1,int(round(w*(1+.45*wo[i])))),cv2.LINE_AA,4)
def curve(P,n=24,closed=True):
    P=np.asarray(P,float); m=len(P); o=[]
    for i in range(m if closed else m-1):
        a,b,c,d=(P[(i-1)%m],P[i],P[(i+1)%m],P[(i+2)%m]) if closed else (P[max(i-1,0)],P[i],P[i+1],P[min(i+2,m-1)])
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array(o)
def mask(shape,P,b=.8): m=np.zeros(shape,np.uint8); cv2.fillPoly(m,[np.int32(np.asarray(P)*16)],255,cv2.LINE_AA,4); return cv2.GaussianBlur(m,(0,0),b).astype(f32)/255
def doorway():
    """Seen from the dark hall: 850x1512 at double size, with the doorway itself left open."""
    H,W=3024,1700; y,x=np.mgrid[0:H,0:W].astype(f32); X,Y=x/2,y/2; dl,dr,dt,db=205.,640.,330.,1236.
    d=np.maximum(np.maximum(dl-X,X-dr),np.maximum(dt-Y,0)); T=.30-.26*sm(d,0,330)-.10*sm(np.abs(X-425),200,460); st=np.abs(((X+4*np.sin(Y*.01))/46)%1-.5)*2; T=T-.07*sm(st,.80,.96)
    o=hatch(T,1.25,11,paper=(150,158,168)); 
    fl=Y>1262+0*X; vx,vy=422.,760.; k=(1512-vy)/np.maximum(Y-vy,1); u=(X-vx)*k; vv=k*900; lit=sm(-np.abs((X-vx)/np.maximum(Y-vy,1)*476-0)+ (240+ (Y-1236)*.12),-26,26)*np.exp(-np.clip(Y-1236,0,None)/330)
    FT=.10+.62*lit; fo=hatch(FT,1.1,13,u=u*2*.9,v=vv*2,paper=(176,190,206)); pl=np.abs((u/118+50)%1-.5)*2; fo*=(1-.75*sm(pl,.955,.985))[...,None]; o=np.where(fl[...,None],fo,o)
    # skirting, frame, door
    def panel(P,T0,seed,kk=1.1): 
        m=mask((H,W),np.array(P)*2.); t=np.full((H,W),T0,f32)+.05*nz(H,W,220,seed); return m,hatch(t,kk,seed,paper=(178,186,196))
    for P,t0,s in(([(0,1196),(150,1196),(150,1264),(0,1264)],.22,21),([(695,1196),(850,1196),(850,1264),(695,1264)],.22,22),([(150,275),(205,330),(205,1262),(150,1262)],.50,23),([(695,275),(640,330),(640,1262),(695,1262)],.62,24),([(150,275),(695,275),(640,330),(205,330)],.40,25)): m,c=panel(P,t0,s); o=o*(1-m[...,None])+c*m[...,None]
    im=np.clip(o,0,255).astype(np.uint8)
    for a in((150,275,695,275),(150,275,150,1262),(695,275,695,1262),(205,330,640,330),(205,330,205,1262),(640,330,640,1262),(150,275,205,330),(695,275,640,330),(166,291,166,1262),(679,291,679,1262),(166,291,679,291),(0,1196,150,1196),(695,1196,850,1196),(0,1264,205,1264),(640,1264,850,1264),(0,1208,150,1208),(695,1208,850,1208)): line(im,[(a[0]*2,a[1]*2),(a[2]*2,a[3]*2)],4.2 if a[1]!=291 else 2.4)
    # the open leaf, swung into the room, on the left
    A=np.ones((H,W),f32); m=mask((H,W),np.array([(dl,dt),(dr,dt),(dr,1258),(dl,1258)])*2.); A-=m
    Q=np.array([(205,330),(292,392),(292,1158),(205,1258)])*2.; m=mask((H,W),Q); s=sm(X,205,292); c=hatch(.36+.30*s,1.0,31,paper=(182,190,198)); o2=im.astype(f32); o2=o2*(1-m[...,None])+c*m[...,None]; A=np.maximum(A,m); im=np.clip(o2,0,255).astype(np.uint8); line(im,Q,4.5,closed=True)
    def L(a,b): return ((205+87*a)*2,((330+62*a)+((928-162*a)*b))*2)
    for b0,b1 in((.05,.34),(.39,.52),(.57,.95)):
        line(im,[L(.18,b0),L(.82,b0),L(.82,b1),L(.18,b1)],3.2,closed=True); line(im,[L(.28,b0+.018),L(.72,b0+.018),L(.72,b1-.018),L(.28,b1-.018)],2.0,(40,40,44),closed=True)
    cv2.circle(im,(int(L(.88,.56)[0]),int(L(.88,.56)[1])),13,(150,186,214),-1,cv2.LINE_AA); cv2.circle(im,(int(L(.88,.56)[0]),int(L(.88,.56)[1])),13,(16,16,18),3,cv2.LINE_AA)
    return np.dstack([im,np.clip(A*255,0,255).astype(np.uint8)])
def dolphin():
    W,H=1500,820; S=[(60,452),(150,424),(214,404),(262,346),(360,280),(520,226),(700,214),(900,250),(1080,318),(1230,392),(1330,440),(1322,470),(1210,466),(1040,470),(840,486),(640,498),(440,494),(300,478),(214,464),(140,470)]
    F=[(650,226),(716,150),(800,92),(846,84),(828,142),(842,206),(872,248)]; P1=[(500,480),(548,560),(612,640),(700,700),(716,684),(690,596),(676,494)]; TL=[(1296,444),(1372,392),(1452,330),(1478,322),(1452,398),(1428,452),(1466,520),(1486,596),(1460,590),(1390,526),(1318,470)]
    y,x=np.mgrid[0:H,0:W].astype(f32); B=curve(S); top=np.interp(x[0],[60,214,360,520,700,900,1080,1330],[452,404,280,226,214,250,318,440]); bot=np.interp(x[0],[60,214,440,640,840,1040,1210,1330],[462,464,494,498,486,470,466,460]); v=(y-top)/np.maximum(bot-top,8)
    T=.30+.62*sm(v+.10*np.sin(x*.006+.5),.42,.80)+.22*np.exp(-((v-.14)/.07)**2)-.10*sm(v,.90,1.02)-.18*np.exp(-((v-.50)/.10)**2)*np.exp(-((x-700)/330)**2)
    o=hatch(np.clip(T,0,1),.95,51,u=x,v=(v*260),paper=(214,218,222)); a=np.zeros((H,W),f32); im=np.zeros((H,W,3),f32)
    def add(P,t,s):
        nonlocal im,a; m=mask((H,W),P); c=hatch(np.full((H,W),t,f32)+.12*nz(H,W,90,s),.95,s,paper=(206,210,216)); im=im*(1-m[...,None])+c*m[...,None]; a=np.maximum(a,m)
    fin,pec,tail=curve(F),curve(P1),curve(TL); add(tail,.42,52); add(fin,.36,53); q0=np.clip(im,0,255).astype(np.uint8).copy(); line(q0,tail,5,closed=True); line(q0,fin,5,closed=True); im=q0.astype(f32); a=np.maximum(a,(q0.max(2)>0)*1.); m=mask((H,W),B); im=im*(1-m[...,None])+o*m[...,None]; a=np.maximum(a,m); m=mask((H,W),pec)*sm(y,470,520); c=hatch(np.full((H,W),.34,f32)+.12*nz(H,W,90,54),.95,54,paper=(206,210,216)); im=im*(1-m[...,None])+c*m[...,None]; a=np.maximum(a,mask((H,W),pec)); q=np.clip(im,0,255).astype(np.uint8).copy()
    line(q,B,6,closed=True); line(q,pec[12:-24],5)
    q2=q; line(q2,curve([(70,456),(150,446),(214,440),(262,444),(300,430)],closed=False),3.4); line(q2,curve([(214,404),(232,392),(262,346)],closed=False),2.6); cv2.ellipse(q2,(322,398),(13,10),0,0,360,(14,14,16),-1,cv2.LINE_AA); cv2.circle(q2,(326,394),3,(250,250,250),-1,cv2.LINE_AA); line(q2,curve([(300,384),(322,378),(346,388)],closed=False),2.6); line(q2,curve([(440,250),(446,240),(456,246)],closed=False),3)
    a=np.maximum(a,(cv2.GaussianBlur((q.max(2)>0).astype(f32),(0,0),.8)>.5)*1.); a=cv2.GaussianBlur(a.astype(f32),(0,0),.8); return np.dstack([q,np.clip(a*255,0,255).astype(np.uint8)])
def carriage():
    """The side of one carriage: warm windows, and somebody going somewhere in each."""
    W,H=1600,560; y,x=np.mgrid[0:H,0:W].astype(f32); T=.62-.30*sm(y,300,540)+.18*np.exp(-((y-96)/26)**2)-.35*sm(-y,-46,0); im=np.clip(hatch(T,1.,61,paper=(200,204,210)),0,255).astype(np.uint8); G=np.zeros((H,W),f32); r=np.random.default_rng(8)
    for i in range(9):
        x0=70+i*166; q=np.array([(x0,150),(x0+126,150),(x0+126,316),(x0,316)],float); m=mask((H,W),q); g=1.-.35*np.abs((x-x0-63)/63)**2-.25*(y-150)/166; c=np.dstack([92*g,186*g,252*g]); im=np.clip(im*(1-m[...,None])+c*m[...,None],0,255).astype(np.uint8); G=np.maximum(G,m)
        if r.random()<.75: hx=x0+r.uniform(36,90); cv2.ellipse(im,(int(hx),246),(17,22),0,0,360,(34,44,60),-1,cv2.LINE_AA); cv2.ellipse(im,(int(hx),322),(36,56),0,180,360,(34,44,60),-1,cv2.LINE_AA)
        line(im,q,6,closed=True); line(im,q+np.array([(-9,-9),(9,-9),(9,9),(-9,9)]),2.6,closed=True); line(im,[(x0+63,150),(x0+63,200)],3); line(im,[(x0,200),(x0+126,200)],3)
    for yy,w in((20,8),(62,4),(118,4),(346,4),(362,3),(470,4),(544,8)): line(im,[(0,yy),(W,yy)],w)
    for i in range(80): cv2.circle(im,(10+i*20,90),2,(30,30,34),-1,cv2.LINE_AA); cv2.circle(im,(10+i*20,486),2,(30,30,34),-1,cv2.LINE_AA)
    line(im,[(4,0),(4,H)],8); line(im,[(W-5,0),(W-5,H)],8); return np.dstack([im,np.clip(G*255,0,255).astype(np.uint8)])
if __name__=='__main__':
    a,b,c=doorway(),dolphin(),carriage(); cv2.imwrite('img/door.png',a); cv2.imwrite('img/dolphin.png',b); cv2.imwrite('img/car.png',c); g=lambda i,bg:(i[...,:3]*(i[...,3:]/255.)+np.array(bg)*(1-i[...,3:]/255.)).astype(np.uint8)
    A=cv2.resize(g(a,(120,60,120)),(675,1200),interpolation=cv2.INTER_AREA); B=cv2.resize(g(b,(120,80,30)),(1170,640),interpolation=cv2.INTER_AREA); C=cv2.resize(c[...,:3],(1170,410),interpolation=cv2.INTER_AREA); D=np.zeros((1200,1170,3),np.uint8); D[:640]=B; D[700:1110]=C; cv2.imwrite('/tmp/pr.jpg',np.hstack([A,D]))
