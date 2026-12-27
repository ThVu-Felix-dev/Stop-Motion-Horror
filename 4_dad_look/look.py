import ctypes as C, numpy as np, cv2, math, os
D=os.path.dirname(os.path.abspath(__file__)); L=C.CDLL(D+'/liblook.so'); q_=lambda a:a.ctypes.data_as(C.c_void_p)
KEYS="NOW AGE ROOF PHONE LAMP MOONL DHEAD DYAW GON GX GY GZ GROT GAGE GLX GLY GLZ GRX GRY GRZ GHP GHY GSM PAPER WON WX WY WZ WYAW WPIT WROL WS WT DEB SKY THUMB FILL THEA SPOT TRAIN TRX STEP SUIT EYE PAP PPX PPY PPZ PPT OPENR CLAP GRIN".split()
BASE=dict(PHONE=1,LAMP=.5,DHEAD=.42,GAGE=5,GLX=-.35,GLY=-.85,GLZ=-.15,GRX=.35,GRY=-.85,GRZ=-.15,GSM=1,SKY=1,FILL=.27,WS=16)
def basis(yaw,pitch,roll):
    cy,sy,cp,sp,cr,sr=math.cos(yaw),math.sin(yaw),math.cos(pitch),math.sin(pitch),math.cos(roll),math.sin(roll); F=np.array([sy*cp,sp,cy*cp]); X=np.array([cy,0,-sy]); U=np.cross(F,X); return X*cr+U*sr,U*cr-X*sr,F
class Cam:
    def __init__(s,W,H,pos,at,roll=0,fov=40):
        d=np.array(at,float)-pos; s.W,s.H,s.c=W,H,np.array(pos,float); s.B=basis(math.atan2(d[0],d[2]),math.atan2(d[1],math.hypot(d[0],d[2])),roll); s.f=min(W,H)/2/math.tan(math.radians(fov)/2)
def at(cam,p):
    d=np.asarray(p,float)-cam.c; X,U,F=cam.B; q=d@F; q=np.where(q<.05,.05,q); return cam.W/2+cam.f*(d@X)/q,cam.H/2-cam.f*(d@U)/q,np.where(d@F<.06,1e9,np.linalg.norm(d,axis=-1)),cam.f/q
def look(cam,**k):
    P=np.zeros(64,np.float32)
    for a,b in {**BASE,**k}.items(): P[KEYS.index(a)]=b
    L.setp(q_(P)); W,H=cam.W,cam.H; o=np.empty((H,W,4),np.uint8); m=np.empty((H,W),np.uint8); d=np.empty((H,W),np.float32); L.render(W,H,q_(cam.c.astype(np.float32)),q_(np.concatenate(cam.B).astype(np.float32)),C.c_float(cam.f),C.c_float(1.0),q_(o),q_(m),q_(d)); return o[...,:3].copy(),m,d

def whale_at(k,u,ax=0.,lift=0.):
    """World point on the whale's back, u: 0 nose, 1 tail."""
    a,b,r=k['WYAW'],k['WPIT'],k['WROL']; ca,sa,cb,sb,cr,sr=math.cos(a),math.sin(a),math.cos(b),math.sin(b),math.cos(r),math.sin(r); F=np.array([-sa*cb,sb,-ca*cb]); X0=np.array([ca,0,-sa]); U0=np.cross(F,X0); U0=U0 if U0[1]>0 else -U0; X=X0*cr+U0*sr; U=U0*cr-X0*sr
    R=.128*min(1,(u/.33))**.44*(1-.91*max(0,(u-.33)/.65)**1.12)+.004; y=R*(.96 if u>.3 else .62+.34*u/.3)*math.cos(ax)+.050*math.sin(k['WT']-u*2.6)*u*u*1.6-.010; x=math.sin(ax)*R; return np.array([k['WX'],k['WY'],k['WZ']])+k.get('WS',16)*(X*x+U*y-F*(u-.5))+np.array([0,lift,0])
