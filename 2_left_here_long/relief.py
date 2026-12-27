"""Pressed people: placing them, lighting them, turning tone into pen lines."""
import ctypes as C, numpy as np, cv2, math, os; import library as LB
D=os.path.dirname(os.path.abspath(__file__)); _L=C.CDLL(D+'/librelief.so'); f32=np.float32; ptr=lambda a:a.ctypes.data_as(C.c_void_p); cf=C.c_float; LIB,DRK,ID=LB.load(); FH,FW=LIB.shape[1:]; ss=LB.ss
def noise(w,h,sx,sy,o=4,seed=0,dx=0.,dy=0.):
    """Value noise; dx, dy slide through it in pixels."""
    z=np.zeros((h,w),f32); a=1.; g=np.random.default_rng(seed); X=None
    for k in range(o):
        cx,cy=sx/2**k,sy/2**k; n=g.normal(0,1,(64,64)).astype(f32); mx=((np.arange(w)+dx*(1+.35*k))/cx)[None].repeat(h,0).astype(f32)%64; my=((np.arange(h)+dy*(1+.35*k))/cy)[:,None].repeat(w,1).astype(f32)%64; z+=a*cv2.remap(cv2.copyMakeBorder(n,2,2,2,2,cv2.BORDER_WRAP),mx+2,my+2,cv2.INTER_CUBIC); a*=.5
    return z/1.15
class Field:
    """One picture. u is the size of a pen stroke: everything is measured in it, so any format works."""
    def __init__(s,W,H): s.W,s.H=W,H; s.u=math.sqrt(W*H)/2880.; s.Y,s.X=np.mgrid[:H,:W].astype(f32)
    def B(s,a,r):
        r=r*s.u
        if r<6: return cv2.GaussianBlur(a,(0,0),max(.3,r))
        k=4 if r<24 else 8; return cv2.resize(cv2.GaussianBlur(cv2.resize(a,(s.W//k,s.H//k),interpolation=cv2.INTER_AREA),(0,0),r/k),(s.W,s.H),interpolation=cv2.INTER_LINEAR)
    def n(s,sx,sy,o=4,seed=0,dx=0.,dy=0.): return noise(s.W,s.H,sx*s.u,sy*s.u,o,seed,dx*s.u,dy*s.u)
    def splat(s,base,inst,depth=1.):
        H,W=s.H,s.W; base=np.ascontiguousarray(base,f32); s.Z=base.copy(); s.U,s.V,s.S,s.K,s.T=[np.zeros((H,W),f32) for _ in range(5)]; s.I=np.full((H,W),-1,np.int32); a=np.ascontiguousarray(np.array(inst,f32).reshape(-1,12)); _L.splat(W,H,ptr(s.Z),ptr(s.U),ptr(s.V),ptr(s.S),ptr(s.I),ptr(s.K),ptr(s.T),ptr(base),ptr(LIB),ptr(DRK),FW,FH,ptr(a),len(a),cf(depth)); s.base=base; return s
    def light(s,Z,l,sh=60,st=3.,shadow=True):
        gx=cv2.Sobel(Z,cv2.CV_32F,1,0,scale=1/8); gy=cv2.Sobel(Z,cv2.CV_32F,0,1,scale=1/8); n=1/np.sqrt(gx*gx+gy*gy+1); l=np.array(l,float); l/=np.linalg.norm(l); d=np.clip((-gx*l[0]-gy*l[1]+l[2])*n,0,1)
        if not shadow: return d,n
        O=np.empty((s.H,s.W),f32); _L.shadow(s.W,s.H,ptr(np.ascontiguousarray(Z,f32)),*[cf(v) for v in l],sh,cf(st*max(.6,s.u*1.4)),ptr(O)); return d,n,O
    def ao(s,Z,rs=(5,16,60,200),k=.42):
        o=np.ones((s.H,s.W),f32)
        for r in rs: o*=1-k*np.clip((s.B(Z,r)-Z)/(r*s.u*1.1),0,1)
        return o
    def bones(s,L_): o=np.full((s.H,s.W),-1e4,f32); a=np.ascontiguousarray(np.array(L_,f32)); _L.bones(s.W,s.H,ptr(a),len(a),ptr(o)); return o
    def ink(s,T,p1,p2): o=np.empty((s.H,s.W),f32); _L.ink(s.W,s.H,*[ptr(np.ascontiguousarray(q,f32)) for q in (T,p1,p2)],ptr(o)); return o
    def flesh(s,T,lo=3.4,hi=11.):
        """Pen lines that follow a face. Small ones are only tone."""
        S=np.maximum(s.S,1); lh=(s.Z-s.base)/S; per=np.clip(S/12.5,lo*s.u*1.0+1.2,hi*s.u); a=s.I>=0; p1=np.where(a,(s.V*S*.9+lh*S*.75)/per,(s.Y+.4*s.Z)/(8*s.u)); p2=(s.U*S*.8+s.V*S*.55)/per; k=s.ink(T,p1,p2); sm=ss(34*s.u,20*s.u,s.S); k=k*(1-sm)+ss(.12,.62,T)*sm; k*=1-.75*np.clip((s.B(s.Z,3)-s.Z)/(5*s.u),0,1); return k*(.68+.32*np.clip(T,0,1))*238+8
def inst(x,y,s,a=0.,sq=1.,sd=0.,i=0,j=None,w=0.,fl=1,lift=0.,tag=0): return (x,y,s,a,sq,sd,i,i if j is None else j,w,fl,lift,tag)
