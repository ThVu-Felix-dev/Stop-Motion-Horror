import ctypes as C, numpy as np, cv2, math, os
D=os.path.dirname(os.path.abspath(__file__)); L=C.CDLL(D+'/libroom.so'); q_=lambda a:a.ctypes.data_as(C.c_void_p)
KEYS="SPIN DX DZ SWAY ASH WINDX FACE NOW FALL LAMP HER ROOM LIFT ARMA ARMB FLARE MOON EMPTY GRAMO".split(); BASE=dict(DX=.72,DZ=.95,LAMP=.55,HER=1,ROOM=1,ARMA=1,ARMB=.5,FLARE=1,MOON=1,WINDX=1)
def basis(yaw,pitch,roll):
    cy,sy,cp,sp,cr,sr=math.cos(yaw),math.sin(yaw),math.cos(pitch),math.sin(pitch),math.cos(roll),math.sin(roll); F=np.array([sy*cp,sp,cy*cp]); X=np.array([cy,0,-sy]); U=np.cross(F,X); return X*cr+U*sr,U*cr-X*sr,F
class Cam:
    """fov is the angle of the shorter side, so the same shot works lying down and standing up."""
    def __init__(s,W,H,pos,yaw=0,pitch=0,roll=0,fov=40): s.W,s.H,s.c,s.B=W,H,np.array(pos,float),basis(yaw,pitch,roll); s.f=min(W,H)/2/math.tan(math.radians(fov)/2)
    def at(s,p): d=np.array(p,float)-s.c; X,U,F=s.B; q=d@F; return s.W/2+s.f*(d@X)/q,s.H/2-s.f*(d@U)/q,s.f/q
def room(cam,**k):
    P=np.zeros(32,np.float32)
    for a,b in {**BASE,**k}.items(): P[KEYS.index(a)]=b
    L.setp(q_(P)); W,H=cam.W,cam.H; o=np.empty((H,W,4),np.uint8); m=np.empty((H,W),np.uint8); d=np.empty((H,W),np.float32); L.render(W,H,q_(cam.c.astype(np.float32)),q_(np.concatenate(cam.B).astype(np.float32)),C.c_float(cam.f),C.c_float(1.0),q_(o),q_(m),q_(d)); return o,m,d
