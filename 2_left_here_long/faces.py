"""A library of faces that are only slightly wrong. Pure height, sculpted with sums of soft shapes."""
import numpy as np, cv2, math
FW,FH=660,960; u0,v0=np.meshgrid(np.linspace(-1.1,1.1,FW),np.linspace(-1.6,1.6,FH)); u0=u0.astype(np.float32); v0=v0.astype(np.float32)
g2=lambda x,y,a,b,p=1.0: np.exp(-((x/a)**2+(y/b)**2)**p)
ss=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def smooth(s,r,sh=(FH,FW)):
    n=cv2.GaussianBlur(r.normal(0,1,(sh[0]//4,sh[1]//4)).astype(np.float32),(0,0),s/4); return cv2.resize(n/n.std(),(sh[1],sh[0]),interpolation=cv2.INTER_CUBIC)
def face(seed,mo=1.0,eye='hollow',giant=False,**o):
    r=np.random.default_rng(seed); P=lambda k,d,s: o.get(k,d+s*r.normal()) if not giant else o.get(k,d)
    wx,wy=smooth(120,r),smooth(120,r); w=0 if giant else P('warp',.045,.015); u=u0+wx*w; v=v0+wy*w; u=u+P('lean',0,.05)*(v-.0)+.04*np.sin(v*2+seed)*(not giant)
    mh=P('mh',.10+.34*mo,.03); mw=P('mw',.25-.05*mo,.025); mv=.60+.20*mo; chin=mv+mh+.26; top=-1.22
    vw=np.where(v>0,v/chin,v/top*-1); wd=np.where(v>0,.80-.40*np.abs(np.clip(v/chin,0,1.3))**1.9,.80-.16*np.abs(np.clip(v/top,0,1.3))**2.4); q=1-(np.abs(u)/wd)**2.3-np.abs(np.where(v>0,v/chin,v/top))**2.7; h=.62*np.sqrt(np.clip(q,0,1)); a=np.abs(u); sg=np.sign(u)
    ey=-.13+P('dy',0,.045)*sg; ex=.335+P('dx',0,.02); ang=P('ang',.30,.10)                                        # brows pulled up in the middle: grief, not anger
    bl=-.36+ey+.13+ang*(a-.30)*.9; h+=.135*np.exp(-((v-bl)/.075)**2)*ss(.02,.16,a)*ss(.72,.48,a); h+=.05*g2(u,v+.42,.10,.12)
    sock=g2(a-ex,v-ey,.205,.165,1.35); h-=P('sock',.27,.03)*sock
    if eye=='hollow': h-=.34*g2(a-ex,v-ey-.01,.125,.098,2.2)
    elif eye=='shut': h+=.17*g2(a-ex,v-ey-.01,.145,.105,1.2); L=v-ey-.055+.10*((a-ex)/.14)**2; h-=.075*np.exp(-(L/.014)**2)*ss(.17,.11,np.abs(a-ex)); h-=.03*np.exp(-((v-ey+.075-.10*((a-ex)/.14)**2)/.013)**2)*ss(.18,.10,np.abs(a-ex))
    elif eye=='open': h+=.165*g2(a-ex,v-ey-.01,.135,.110,1.4); d=np.hypot(a-ex,(v-ey-.01)); h-=.10*np.exp(-(d/.040)**4); h+=.05*np.exp(-((v-ey+.085-.12*((a-ex)/.14)**2)/.022)**2)*ss(.18,.11,np.abs(a-ex)); h+=.04*np.exp(-((v-ey-.105+.10*((a-ex)/.14)**2)/.02)**2)*ss(.18,.11,np.abs(a-ex))
    elif eye=='none': h+=.22*sock
    SF=o.get('soft',0)
    if SF: h-=.075*SF*np.exp(-((v-bl)/.075)**2)*ss(.02,.16,a)*ss(.72,.48,a); br=np.exp(-((v-bl-.01+.10*np.clip(a-.36,0,1)**2*3)/.018)**2)*ss(.10,.17,a)*ss(.62,.50,a); h+=.028*SF*br*(1+.15*np.sin(a*170+v*60)); la=v-ey-.055+.10*((a-ex)/.14)**2; h+=.030*SF*np.exp(-((la-.016)/.012)**2)*ss(.19,.12,np.abs(a-ex))*(1+.6*np.sin(a*210))*(eye=='shut')
    for k in (0,1,2): L=v-ey-.17-.055*k+(.18+.05*k)*((a-ex)/.2)**2; h-=(1-SF)*(.032-.007*k)*np.exp(-(L/.013)**2)*ss(.24,.12,np.abs(a-ex))   # bags under the eyes
    nl=P('nl',.27,.03); nr=ss(-.34,-.05,v)*ss(nl+.075,nl-.03,v); h+=(1-.28*SF)*(.12+.19*ss(-.3,nl,v))*nr*np.exp(-(a/((1-.22*SF)*(.060+.055*ss(-.2,nl,v))))**2.2); h+=(1-.5*SF)*.11*g2(a-.105+.02*SF,v-nl+.01,.055,.060); h-=.14*g2(a-.062,v-nl-.052,.036,.022)
    h+=.145*g2(a-.50,v-.10-.12*(a-.5),.17,.115); h-=P('gaunt',.15,.03)*g2(a-.47,v-.52,.135,.27)*(.5+.6*mo)
    mu=u-P('mx',0,.03); md=((np.abs(mu)/mw)**2.3+(np.abs(v-mv)/mh)**2.3)**(1/2.3); h+=.085*np.exp(-((md-1.13)/.12)**2)*(1-.3*mo)*(0 if 'lips' in o else 1); cav=ss(1.02,.86,md)*(0 if 'lips' in o else 1); 
    th=np.where(np.abs(((mu/.052)%1)-.5)>.40,-.05,0); upt=(v<mv-mh*.52)&(md<.98); lot=(v>mv+mh*.60)&(md<.98)&(mo>.4); dep=np.full_like(h,-.55); dep[upt]=(.02+th-.35*mu**2/mw**2*.3)[upt]; dep[lot]=(-.10+th)[lot]
    h=h*(1-cav)+(h.max()*.0+.30+dep)*cav
    if 'lips' in o: # a mouth that is closed, and may be smiling
        s_=o['lips']; lw=.185+.045*s_; my=v-(mv-.02)+s_*.60*np.clip(np.abs(mu),0,.3)**1.7*1.0; e_=ss(lw,lw*.55,np.abs(mu)); up_=my+.030-.016*np.exp(-(mu/.035)**2)+.020*np.exp(-((np.abs(mu)-.055)/.035)**2)*-1; h+=.052*np.exp(-(up_/.026)**2)*e_+.066*np.exp(-((my-.040)/.032)**2)*ss(lw*.95,lw*.35,np.abs(mu)); h-=.060*np.exp(-(my/.0085)**2)*ss(lw*1.12,lw*.9,np.abs(mu)); h-=.035*np.exp(-(((np.abs(mu)-lw*1.10)/.022)**2+((my)/.03)**2))*(.4+s_); h+=.045*s_*np.exp(-(((a-.42)/.13)**2+((v-.27)/.12)**2))
    f=np.abs(a-(.135+.30*(v-nl+.02)-.10*(v-nl)**2)); h-=max(0,1-1.0*SF-1.0*('lips' in o))*.050*np.exp(-(f/.018)**2)*ss(nl-.05,nl+.05,v)*ss(mv+mh*.7,mv,v); h+=max(0,1-SF-('lips' in o))*.05*np.exp(-((a-(.21+.30*(v-nl+.02)))/.055)**2)*ss(nl-.05,nl+.08,v)*ss(mv+mh*.6,mv,v)*(1-cav)
    wr=np.sin((v+.10*np.cos(u*3.2)-.22*a*ang+.02*wx)*62); h+=(1-SF)*.013*wr*ss(-.40,-.55,v)*ss(-1.05,-.85,v)*ss(.62,.35,a)
    th_=np.arctan2(v-mv,mu); rd=np.hypot(mu/mw,(v-mv)/mh); h+=(1-.6*SF)*(0 if 'lips' in o else 1)*.016*np.sin(th_*26+3*wx+2*rd)*ss(1.15,1.35,rd)*ss(2.6,1.6,rd)*mo*(1-cav); h+=(1-SF)*.012*np.sin(np.arctan2(v-ey,a-ex)*20+wx*2)*ss(.20,.26,np.hypot(a-ex,v-ey))*ss(.44,.30,np.hypot(a-ex,v-ey))*(a>ex)
    h+=.055*np.exp(-((v-chin+.13)/.085)**2)*np.exp(-(a/.17)**2)
    if o.get('drip'): 
        for k in range(o['drip']): x=r.choice([-1,1])*(ex+r.normal(0,.05)); y1=r.uniform(.4,1.0); h+=.045*np.exp(-((u-x-.03*np.sin(v*5+k))/.018)**2)*ss(ey,ey+.12,v)*ss(y1,y1-.06,v)*(1-cav)
    if o.get('third'): h-=.30*g2(u-.02,v+.66,.10,.085,2); h+=.06*np.exp(-((np.hypot(u-.02,(v+.66)*1.1)-.135)/.03)**2)
    h+=(1-.8*SF)*(.0035*smooth(5,r)+.006*smooth(14,r)+.006*smooth(34,r)); h=cv2.GaussianBlur(h.astype(np.float32),(0,0),1.1); h[q<=.004]=-9
    if o.get('hair'): # parted, waved, pinned back
        hw=1-(np.abs(u)/.98)**2.4-(np.abs(np.where(v>0,v/.80,v/1.44)))**2.4; line=v+.62-.55*np.abs(u)**1.0*0-.95*np.clip(np.abs(u)-.30,0,1)**1.25*1.15+.10*np.exp(-(u/.05)**2); hm=(hw>0)&((line<0)|(np.abs(u)>.70)); hz=.30+.36*np.sqrt(np.clip(hw,0,1)); fl=np.abs(u)*9+2.2*np.sin(v*5.2+np.abs(u)*3)+.6*np.sin(v*11); hz=hz+.020*np.sin(fl*2)+.014*np.sin(fl*5.3+1)+.012*np.sin(fl*11+2)+.007*np.sin(fl*19)+.045*np.sin(v*6.0-np.abs(u)*4)*ss(.1,.5,np.abs(u)); hz-=.05*np.exp(-(u/.012)**2)*(v<-.6); h=np.where(hm,np.maximum(hz.astype(np.float32),np.where(h>-5,h,-9)),h)
    dk=cav.copy(); dk[upt|lot]*=np.where(th[upt|lot]<0,.8,.12) if not np.isscalar(th) else 1; dk=np.maximum(dk,(1.0 if eye=='hollow' else 0)*g2(a-ex,v-ey-.0,.15,.105,2.0)); dk=np.maximum(dk,.8*g2(a-.062,v-nl-.052,.034,.020,1.5)); dk=np.maximum(dk,.50*(hm&(h>-5)&(hz>=h-1e-4))) if o.get('hair') else dk; return h,cv2.GaussianBlur(dk.astype(np.float32),(0,0),1.5)
def library():
    L=[]; r=np.random.default_rng(1); E=['hollow','shut','open','hollow','shut','none','hollow','open']
    for i in range(26): L.append(face(100+i,mo=float(np.clip(r.choice([.05,.5,1.0,1.25,.8,1.0])+r.normal(0,.08),0,1.5)),eye=E[i%8],drip=int(r.integers(0,4)),third=False))
    return np.stack([a for a,_ in L]),np.stack([b for _,b in L])
if __name__=='__main__':
    L,K=library(); np.save('lib.npy',L.astype(np.float32)); np.save('dark.npy',K); o=[]
    for h in L[:12]:
        b=h<-5; z=np.where(b,0,h)*300; gy,gx=np.gradient(z); n=1/np.sqrt(gx**2+gy**2+1); s=(-gx*-.5-gy*-.62+.6)*n; o.append(np.where(b,30,np.clip(s*235,0,255)).astype(np.uint8)[::2,::2])
    cv2.imwrite('/tmp/faces.jpg',np.vstack([np.hstack(o[:6]),np.hstack(o[6:])]))
