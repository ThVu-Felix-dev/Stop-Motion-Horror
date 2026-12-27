// LEFT HERE, the room. A ray-marched parlour, and a woman made of light who is always turning in it.
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define C static inline
typedef struct{float x,y,z;} V;
C V v3(float x,float y,float z){V a={x,y,z};return a;}
C V sub(V a,V b){return v3(a.x-b.x,a.y-b.y,a.z-b.z);} C V add(V a,V b){return v3(a.x+b.x,a.y+b.y,a.z+b.z);} C V mul(V a,float s){return v3(a.x*s,a.y*s,a.z*s);}
C float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} C float len(V a){return sqrtf(dot(a,a));} C V nrm(V a){return mul(a,1/(len(a)+1e-9f));}
C float cl(float x,float a,float b){return x<a?a:x>b?b:x;} C float mixf(float a,float b,float t){return a+(b-a)*t;} C float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
C float smin(float a,float b,float k){float h=cl(.5f+.5f*(b-a)/k,0,1);return mixf(b,a,h)-k*h*(1-h);}
C float box(V p,float a,float b,float c,float r){float x=fabsf(p.x)-a+r,y=fabsf(p.y)-b+r,z=fabsf(p.z)-c+r;float o=sqrtf(fmaxf(x,0)*fmaxf(x,0)+fmaxf(y,0)*fmaxf(y,0)+fmaxf(z,0)*fmaxf(z,0));return o+fminf(fmaxf(x,fmaxf(y,z)),0)-r;}
C float caps(V p,V a,V b,float ra,float rb){V pa=sub(p,a),ba=sub(b,a);float h=cl(dot(pa,ba)/dot(ba,ba),0,1);return len(sub(pa,mul(ba,h)))-mixf(ra,rb,h);}
C float cyl(V p,float r,float h){float d=hypotf(p.x,p.z)-r,e=fabsf(p.y)-h;return fminf(fmaxf(d,e),0)+hypotf(fmaxf(d,0),fmaxf(e,0));}
C float ell(V p,float a,float b,float c){V q=v3(p.x/a,p.y/b,p.z/c);float k=len(q);return (k-1)*fminf(a,fminf(b,c));}
C V ry(V p,float a){float c=cosf(a),s=sinf(a);return v3(p.x*c-p.z*s,p.y,p.x*s+p.z*c);} C V rx(V p,float a){float c=cosf(a),s=sinf(a);return v3(p.x,p.y*c-p.z*s,p.y*s+p.z*c);} C V rz(V p,float a){float c=cosf(a),s=sinf(a);return v3(p.x*c-p.y*s,p.x*s+p.y*c,p.z);}
C float hs(int n){n=(n<<13)^n;return ((n*(n*n*15731+789221)+1376312589)&0x7fffffff)/2147483648.f;}
C float vn(V p){int x=(int)floorf(p.x),y=(int)floorf(p.y),z=(int)floorf(p.z);float a=p.x-x,b=p.y-y,c=p.z-z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);float r[2][2][2];for(int i=0;i<2;i++)for(int j=0;j<2;j++)for(int k=0;k<2;k++)r[i][j][k]=hs((x+i)*127+(y+j)*311+(z+k)*741);float o=0;for(int i=0;i<2;i++)for(int j=0;j<2;j++)for(int k=0;k<2;k++)o+=r[i][j][k]*(i?a:1-a)*(j?b:1-b)*(k?c:1-c);return o;}
C float fbm(V p,int o){float s=0,a=.5f;for(int i=0;i<o;i++){s+=a*vn(p);p=mul(p,2.03f);a*=.5f;}return s;}
enum{NOW,AGE,ROOF,PHONE,LAMP,MOONL,DHEAD,DYAW,GON,GX,GY,GZ,GROT,GAGE,GLX,GLY,GLZ,GRX,GRY,GRZ,GHP,GHY,GSM,PAPER,WON,WX,WY,WZ,WYAW,WPIT,WROL,WS_,WT,DEB,SKY,THUMB,FILL,THEA,SPOT,TRAIN,TRX,STEP,SUIT,EYE,PAP,PPX,PPY,PPZ,PPT,OPENR,CLAP,GRIN,NP};
static float P[64];static __thread V LP;static __thread int WS;
static const V SEAT={0,0,.60f};static const V PH={0,.900f,-.300f}; // the phone, in the chair's own space
C float smax(float a,float b,float k){return -smin(-a,-b,k);}
// ---------------------------------------------------------------- him
C V dhead(V p){p=sub(p,v3(0,1.175f,.085f));p=rx(p,P[DHEAD]);p=sub(p,v3(0,.125f,-.035f));return ry(p,P[DYAW]);} // chair space to face space, looking down -z
C float strands(V h){float a=atan2f(h.x,h.y+.02f);return .0022f*sinf(a*46+h.z*60+4*sinf(h.z*40))+.0016f*sinf(a*97+h.z*22);}
C float dface(V h,int*m){float ax=fabsf(h.x);V q=v3(ax,h.y,h.z);
 float d=ell(sub(h,v3(0,.030f,.012f)),.088f,.100f,.104f);d=smin(d,ell(sub(h,v3(0,-.046f,-.018f)),.063f,.070f,.070f),.045f);d=smin(d,ell(sub(q,v3(.046f,-.014f,-.058f)),.026f,.022f,.024f),.030f);
 d=smin(d,caps(q,v3(.012f,.034f,-.089f),v3(.052f,.036f,-.070f),.0100f,.0085f),.018f);d=smax(d,-(len(sub(q,v3(.034f,.008f,-.112f)))-.024f),.018f);d=smin(d,ell(sub(q,v3(.034f,.0065f,-.078f)),.0175f,.0145f,.0145f),.006f);
 float nz=caps(h,v3(0,.020f,-.093f),v3(0,-.022f,-.121f),.0085f,.0135f);nz=smin(nz,len(sub(q,v3(.0125f,-.027f,-.104f)))-.0090f,.009f);d=smin(d,nz,.012f);
 d=smin(d,len(sub(h,v3(0,-.094f,-.064f)))-.021f,.028f);d=smin(d,caps(q,v3(0,-.0615f,-.093f),v3(.020f,-.0600f,-.083f),.0062f,.0035f),.007f);d=smin(d,caps(q,v3(0,-.0715f,-.091f),v3(.017f,-.0690f,-.083f),.0070f,.0035f),.007f);
 float age=P[AGE];if(age>.1f){d+=age*.0022f*sinf(h.y*330+2.5f*cosf(h.x*40))*ss(.045f,.058f,h.y)*ss(.10f,.075f,h.y)*(h.z<-.03f);float nl=fabsf(ax-.030f-.35f*fmaxf(0,-.028f-h.y)-.0f);d+=age*.0040f*ss(.006f,.0f,nl)*ss(-.026f,-.034f,h.y)*ss(-.085f,-.070f,h.y)*(h.z<-.04f);d+=age*.0030f*ss(.004f,0,fabsf(h.y+.010f+(ax-.034f)*(ax-.034f)*-9.f))*ss(.055f,.045f,ax)*ss(.012f,.02f,ax)*(h.z<-.05f);}
 *m=20;
 V e=sub(q,v3(.093f,-.002f,.014f));e=rz(e,-.16f);float ear=ell(e,.0105f,.034f,.021f);ear=smax(ear,-ell(sub(e,v3(.008f,.004f,-.003f)),.008f,.022f,.012f),.004f);ear=smin(ear,len(sub(e,v3(-.002f,-.026f,-.006f)))-.0085f,.006f);d=smin(d,ear,.006f);
 // hair: thins and climbs with the years
 float line=.058f+.022f*age+.012f*cosf(h.x*60);float hr=ell(sub(h,v3(0,.036f,.018f)),.0945f-.002f*age,.1055f-.006f*age,.109f)+strands(h);float cut=(h.z<.0f)?(line+.55f*(h.z+.07f)*0-h.y+fmaxf(0,ax-.055f)*-1.5f+fmaxf(0,h.z+.055f)*-1.15f):(-.072f-h.y);cut=fmaxf(cut,-(h.y+.075f));float s=fmaxf(hr,cut*.7f);s=fmaxf(s,-(len(sub(q,v3(.105f,-.004f,.004f)))-.030f));if(s<d){d=s;*m=21;}
 for(int i=0;i<1;i++){float br=caps(q,v3(.014f,.0385f,-.1005f),v3(.054f,.0420f,-.0790f),.0062f,.0036f)+.0012f*sinf(ax*900+h.y*500);if(br<d){d=br;*m=21;}}
 float mo=caps(q,v3(.002f,-.0445f,-.1080f),v3(.033f,-.0560f,-.0860f),.0098f,.0050f)+.0013f*sinf(ax*640+h.y*260);if(mo<d){d=mo;*m=21;}
 // round glasses, slid a little down the nose
 V g=sub(q,v3(.0345f,.0010f,-.1135f));g=rx(g,.10f);float ri=hypotf(hypotf(g.x,g.y)-.0265f,g.z)-.0026f;ri=fminf(ri,caps(q,v3(0,.0055f,-.1215f),v3(.0095f,.0045f,-.1150f),.0024f,.0024f));ri=fminf(ri,caps(q,v3(.0605f,.0050f,-.1110f),v3(.0935f,.0120f,.0050f),.0022f,.0022f));if(ri<d){d=ri;*m=22;}
 return d;}
C float hand(V p,V wr,V palm,V fdir,V nrm_,float side,int thumb){ // four fingers folded round the back, a thumb on the glass
 float d=caps(p,wr,palm,.0215f,.027f);V ac=nrm(v3(0,1,-.45f));for(int f=0;f<4;f++){V k=add(palm,mul(ac,(f-1.45f)*.0205f));k=add(k,mul(fdir,.014f));V a=add(k,add(mul(fdir,.030f),mul(nrm_,.012f)));V b=add(a,add(mul(fdir,.024f),mul(nrm_,-.012f)));V c=add(b,add(mul(fdir,.012f),mul(nrm_,-.014f)));float q=smin(caps(p,k,a,.0108f,.0098f),smin(caps(p,a,b,.0098f,.0090f),caps(p,b,c,.0090f,.0078f),.003f),.003f);d=smin(d,q,.0055f);}
 (void)side;(void)thumb;return d;}
C float dad(V w,int*m){V p=sub(w,SEAT);float bb=box(sub(p,v3(0,.72f,-.12f)),.50f,.78f,.62f,0);if(bb>.22f){*m=23;return bb;}
 float ax=fabsf(p.x),d;V q=v3(ax,p.y,p.z);int id=23;float br=.004f*sinf(P[NOW]*1.7f);
 // jumper: ribbed, heavy, a little too big
 float to=ell(sub(p,v3(0,.70f,.115f)),.190f+br,.185f,.150f);to=smin(to,ell(sub(p,v3(0,.93f,.120f)),.195f+br,.175f,.130f+br),.08f);to=smin(to,caps(q,v3(.09f,1.055f,.110f),v3(.190f,1.015f,.095f),.062f,.066f),.06f);
 V E=v3(.330f,.715f,-.015f),Wr=v3(.088f,.835f,-.262f);float ar=caps(q,v3(.205f,1.005f,.090f),E,.070f,.058f);ar=smin(ar,caps(q,E,v3(.115f,.822f,-.232f),.056f,.040f),.035f);float fold=.0055f*sinf(q.y*62+q.x*30+3*sinf(q.z*20))*ss(.25f,.0f,len(sub(q,E)));to=smin(to,ar-fold,.035f);
 float kn=p.y>.62f||ax>.2f?.0021f*fabsf(sinf(atan2f(p.x,-p.z+.12f)*34))*(.55f+.45f*fabsf(sinf(p.y*165))):0;float fr=.007f*sinf(p.y*44+5*sinf(p.x*7)+2*p.x)*ss(.9f,.62f,p.y);d=to-kn-fr;
 float cu=caps(q,v3(.122f,.819f,-.226f),v3(.108f,.825f,-.240f),.0435f,.0425f)-.0018f*sinf(atan2f(q.y-.82f,q.x-.115f)*30);if(cu<d){d=cu;id=24;}
 float cb=fmaxf(hypotf(hypotf(p.x,(p.z-.085f)*1.05f)-.072f,p.y-1.095f+.22f*(p.z-.085f))-.0165f,-9)-.0016f*sinf(atan2f(p.x,p.z-.085f)*40);if(cb<d){d=cb;id=24;}
 // shirt collar, two real points
 V c0=sub(q,v3(.040f,1.108f,.004f));c0=rz(rx(c0,.55f),.55f);float co=box(c0,.030f,.021f,.0040f,.002f);if(co<d){d=co;id=25;}
 // trousers, knees apart, creases falling from the knee
 float tr=caps(q,v3(.095f,.575f,.090f),v3(.165f,.590f,-.375f),.098f,.076f);tr=smin(tr,ell(sub(p,v3(0,.575f,.12f)),.20f,.105f,.16f),.05f);tr=smin(tr,caps(q,v3(.165f,.585f,-.380f),v3(.170f,.150f,-.400f),.074f,.066f),.035f);tr=smin(tr,fmaxf(hypotf(q.x-.170f,q.z+.400f)-.072f,fabsf(q.y-.125f)-.040f),.02f);
 float kf=len(sub(q,v3(.165f,.60f,-.36f)));tr-=.0060f*sinf(q.x*46-q.z*58+q.y*25)*ss(.30f,.05f,kf)+.0050f*sinf(q.y*52+3*sinf(q.x*24))*ss(.36f,.12f,q.y)+.0035f*ss(.010f,.0f,fabsf(q.x-.168f))*(q.y<.52f&&q.z<-.42f);if(tr<d){d=tr;id=26;}
 float an=caps(q,v3(.170f,.13f,-.398f),v3(.170f,.06f,-.400f),.040f,.040f)-.0015f*sinf(atan2f(q.x-.17f,q.z+.4f)*26);if(an<d){d=an;id=25;}
 // slippers
 float sl=smin(ell(sub(q,v3(.172f,.050f,-.480f)),.054f,.046f,.105f),ell(sub(q,v3(.170f,.045f,-.400f)),.048f,.040f,.075f),.03f);sl=fmaxf(sl,-(q.y-.004f));sl=fmaxf(sl,-(ell(sub(q,v3(.170f,.090f,-.385f)),.038f,.050f,.060f)));float so=fmaxf(fabsf(q.y-.010f)-.010f,hypotf((q.x-.171f)/.056f,(q.z+.452f)/.140f)*.056f-.056f);sl=fminf(sl,so);if(sl<d){d=sl;id=27;}
 // neck and head
 float ne=caps(p,v3(0,1.06f,.10f),v3(0,1.20f,.070f),.052f,.049f);if(ne<d&&P[GRIN]<1.5f){d=ne;id=20;}
 V h=dhead(p);if(len(h)<.26f&&P[GRIN]<1.5f){int k;float f=dface(h,&k);if(f<d){d=smin(f,k==20&&id==20?d:9,.02f);id=k;}}
 // hands and the phone
 if(len(sub(p,PH))<.34f){V a=q;a=v3(q.x,q.y,q.z);V pa=v3(.060f,.868f,-.292f);float ha=hand(a,v3(.100f,.832f,-.248f),pa,v3(-.93f,.16f,-.20f),v3(.15f,-.35f,-.92f),1,0);
  float sc=p.x>0?.010f*sinf(P[THUMB]):0;V t0=v3(.060f,.862f,-.268f),t1=v3(.044f,.888f+sc*.6f,-.272f),t2=v3(.021f,.905f+sc,-.279f);float th=smin(caps(a,t0,t1,.0135f,.0108f),caps(a,t1,t2,.0104f,.0082f),.005f);ha=smin(ha,th,.008f);if(ha<d){d=ha;id=28;}
  V f=rx(sub(p,PH),-.42f);float ph=box(f,.0410f,.0830f,.0055f,.004f);if(ph<d){d=ph;id=29;}
  float wa=fabsf(caps(p,v3(-.108f,.826f,-.240f),v3(-.101f,.831f,-.247f),.0285f,.0285f))-.003f;(void)wa;}
 *m=id;return d*.80f;}
// ---------------------------------------------------------------- her
static struct{float h,sy,sw,hipy,hem,hs;V hc;float cs,sn;}Gg;
static void gsetup(void){float a=P[GAGE];float k=a<10?(a-5)/5:1,j=a<10?0:(a-10)/8;
 Gg.h=mixf(mixf(1.08f,1.37f,k),1.64f,j);Gg.sy=mixf(mixf(.775f,1.045f,k),1.315f,j);Gg.sw=mixf(mixf(.098f,.118f,k),.142f,j);Gg.hipy=mixf(mixf(.47f,.66f,k),.86f,j);Gg.hem=mixf(mixf(.36f,.50f,k),.62f,j);Gg.hs=mixf(mixf(1.06f,1.06f,k),1.0f,j);Gg.hc=v3(0,Gg.h-.128f*Gg.hs,-.004f);Gg.cs=cosf(P[GROT]);Gg.sn=sinf(P[GROT]);}
C V gl(V w){w=sub(w,v3(P[GX],P[GY],P[GZ]));return v3(w.x*Gg.cs-w.z*Gg.sn,w.y,w.x*Gg.sn+w.z*Gg.cs);}
C V ghead(V p){V h=mul(sub(p,Gg.hc),1/Gg.hs);h=rx(h,P[GHP]);return ry(h,P[GHY]);}
C float garm(V p,int s,int*sk,float*sl){float g=s?1:-1;V a=v3(g*Gg.sw,Gg.sy,0),t=s?v3(P[GRX],P[GRY],P[GRZ]):v3(P[GLX],P[GLY],P[GLZ]);float L=(Gg.sy-.02f)*.60f;t=mul(t,L);V b=add(a,t);V mid=add(a,mul(t,.52f));float sl2=dot(t,t)/(L*L);mid=add(mid,mul(v3(g*.35f,-.75f,.35f),.42f*L*sqrtf(fmaxf(0,1-cl(sl2,0,1)))));
 float r0=.036f,r1=.021f;*sl=smin(caps(p,a,mid,.047f,.043f),caps(p,mid,add(mid,mul(sub(b,mid),.80f)),.042f,.036f),.02f);float d=caps(p,mid,b,r0*.8f,r1);V dr=nrm(sub(b,mid));V pm=add(b,mul(dr,.026f));d=smin(d,caps(p,b,pm,.020f,.024f),.01f);V u=fabsf(dr.y)>.85f?v3(1,0,0):v3(0,1,0);V sd=nrm(v3(dr.y*u.z-dr.z*u.y,dr.z*u.x-dr.x*u.z,dr.x*u.y-dr.y*u.x));for(int f=0;f<4;f++){V q0=add(pm,mul(sd,(f-1.5f)*.0125f)),q1=add(q0,add(mul(dr,.042f-.004f*fabsf(f-1.5f)),mul(sd,(f-1.5f)*.007f)));d=smin(d,caps(p,q0,q1,.0078f,.0062f),.005f);}d=smin(d,caps(p,add(b,mul(sd,-.016f)),add(add(b,mul(dr,.036f)),mul(sd,-.044f)),.0085f,.0065f),.006f);*sk=1;return d;}
C float girl(V w,int*m){V p=gl(w);float bb=hypotf(p.x,p.z)-.62f;bb=fmaxf(bb,fmaxf(p.y-Gg.h-.55f,-p.y-.05f));if(bb>.2f){*m=40;return bb;}
 float t=P[NOW],a=P[GAGE],ax=fabsf(p.x);V q=v3(ax,p.y,p.z);float th=atan2f(p.z,p.x);int id=40;float k=cl((Gg.sy-p.y)/(Gg.sy-Gg.hem),0,1);
 // yellow dress: pleats, a round collar, a wind in it
 float R=Gg.sw*(.80f+.12f*sinf(k*3.1f)*0)+.012f+.165f*powf(k,1.6f)*(a>14?.75f:1);R*=1+(.020f+.085f*k)*sinf(13*th+1.2f*sinf(2*th+t*2)+k*2)*ss(.25f,.6f,k)+.05f*k*sinf(3*th-t*3.f);float bd=hypotf(p.x,p.z*1.18f);float hy=Gg.hem+.018f*sinf(3*th-t*3)+.007f*sinf(13*th);float dr=fmaxf((bd-R)*.62f,fmaxf(p.y-Gg.sy-.035f,hy-p.y));dr=smin(dr,caps(p,v3(-Gg.sw*.85f,Gg.sy,0),v3(Gg.sw*.85f,Gg.sy,0),.046f,.046f),.03f);float d=dr;
 for(int s=0;s<2;s++){int sk;float sl,h=garm(p,s,&sk,&sl);sl-=.0035f*sinf(p.y*90+p.x*70);if(sl<d){d=smin(sl,d,.015f);id=40;}if(h<d){d=h;id=41;}}
 float cl_=hypotf(hypotf(p.x,p.z*1.1f)-.046f,(p.y-Gg.sy-.052f)*1.0f)-.016f;{V z=sub(q,v3(.034f,Gg.sy+.030f,-.055f));z=rz(rx(z,.9f),.4f);cl_=fminf(cl_,ell(z,.036f,.020f,.006f));}if(cl_<d){d=cl_;id=42;}
 // legs, socks, shoes
 float st=.10f*sinf(t*0);(void)st;float lx=Gg.sw*.52f;float sg=p.x>0?1:-1;q.z-=sg*P[STEP]*cl((Gg.hipy-p.y)/Gg.hipy,0,1)*.30f;float lg=caps(q,v3(lx,Gg.hipy,0),v3(lx,Gg.hipy*.53f,-.012f),.056f,.043f);lg=smin(lg,caps(q,v3(lx,Gg.hipy*.53f,-.012f),v3(lx,.075f,.004f),.042f,.029f),.02f);if(lg<d){d=lg;id=41;}float so=fmaxf(caps(q,v3(lx,Gg.hipy*.53f,-.012f),v3(lx,.06f,.004f),.047f,.034f)-.0016f*sinf(p.y*300),p.y-Gg.hipy*.36f);if(so<d){d=so;id=42;}
 float sh=smin(ell(sub(q,v3(lx,.040f,-.052f)),.040f,.034f,.070f),ell(sub(q,v3(lx,.042f,.004f)),.036f,.040f,.045f),.02f);sh=fmaxf(sh,-p.y);sh=fmaxf(sh,-(ell(sub(q,v3(lx,.085f,-.022f)),.026f,.036f,.040f)));sh=fminf(sh,caps(q,v3(lx-.036f,.062f,-.030f),v3(lx+.036f,.062f,-.030f),.006f,.006f));if(sh<d){d=sh;id=43;}
 if(P[SUIT]>0){V z=sub(p,v3(Gg.sw+.10f,.27f,0));float bx=box(z,.085f,.20f,.29f,.03f);bx=fminf(bx,box(sub(z,v3(0,0,0)),.092f,.206f,.018f,.004f)+0);bx=fminf(bx,hypotf(hypotf(z.z,fmaxf(z.y-.20f,0)*1.3f)-.055f,z.x)-.011f);if(bx<d){d=bx;id=48;}}
 float nk=caps(p,v3(0,Gg.sy+.02f,.004f),Gg.hc,.034f,.034f);if(nk<d){d=nk;id=41;}
 V h=ghead(p);if(len(h)<.42f){float hx=fabsf(h.x);V g=v3(hx,h.y,h.z);float f=ell(sub(h,v3(0,.018f,.006f)),.092f,.100f,.096f);f=smin(f,ell(sub(h,v3(0,-.040f,-.020f)),.066f,.062f,.068f),.05f);f=smin(f,ell(sub(g,v3(.042f,-.030f,-.055f)),.030f,.026f,.026f),.03f);f=smin(f,len(sub(h,v3(0,-.020f,-.098f)))-.0095f,.014f);f=smin(f,ell(sub(g,v3(.093f,-.004f,.012f)),.010f,.024f,.016f),.006f);if(f*Gg.hs<d){d=f*Gg.hs;id=44;}
  float an=atan2f(h.x,h.y);float gr=.0026f*sinf(an*40+h.z*50+3*sinf(h.z*30))+.0016f*sinf(an*88);float hr=ell(sub(h,v3(0,.026f,.014f)),.104f,.111f,.110f)+gr;float fringe=.030f+.010f*sinf(h.x*70+1)*sinf(h.x*31);float cut=h.z<-.020f?fringe-h.y-fmaxf(0,hx-.066f)*2.6f:-.078f-h.y;hr=fmaxf(hr,cut*.7f);
  if(a<7.5f){V c=sub(g,v3(.108f,.030f,.030f));float tl=caps(g,v3(.118f,.036f,.034f),v3(.172f+.010f*sinf(t*3+h.x*9),-.046f,.040f+.012f*sinf(t*2.3f)),.030f,.009f)+.0032f*sinf(c.x*150+c.y*60);hr=fminf(hr,tl);float bw=fminf(ell(sub(g,v3(.112f,.058f,.030f)),.017f,.010f,.007f),len(sub(g,v3(.104f,.040f,.032f)))-.013f);if(bw*Gg.hs<d){d=bw*Gg.hs;id=45;}}
  else if(a<14){V z0=v3(0,.050f,.112f),z1=v3(.05f*sinf(t*2.6f),-.02f,.185f),z2=v3(.09f*sinf(t*2.6f-.6f),-.150f,.170f);float tl=smin(caps(h,z0,z1,.027f,.033f),caps(h,z1,z2,.033f,.008f),.02f)+.0032f*sinf(h.x*170+h.y*40);hr=fminf(hr,tl);float bw=hypotf(hypotf(h.x,h.y-.050f)-.022f,h.z-.114f)-.010f;if(bw*Gg.hs<d){d=bw*Gg.hs;id=45;}}
  else{float ln=smin(caps(h,v3(0,.0f,.058f),v3(.02f*sinf(t*1.5f),-.265f,.075f+.02f*sinf(t*1.1f)),.082f,.050f),caps(g,v3(.082f,.01f,-.004f),v3(.088f,-.205f,-.020f),.022f,.010f),.03f)+.0045f*sinf(atan2f(h.x,h.z-.02f)*22+h.y*14)+.002f*sinf(atan2f(h.x,h.z-.02f)*53);ln=fmaxf(ln,-(ell(sub(h,v3(0,-.02f,-.050f)),.085f,.105f,.070f)));hr=smin(hr,ln,.012f);}
  if(hr*Gg.hs<d){d=hr*Gg.hs;id=46;}}
 if(P[PAPER]>0){V t0=v3(P[GRX],P[GRY],P[GRZ]);V b=add(v3(Gg.sw,Gg.sy,0),mul(t0,(Gg.sy-.02f)*.60f+.05f));V z=sub(p,add(b,v3(.02f,.085f,-.012f)));z=rz(z,.12f);float pa=box(v3(z.x,z.y,z.z+.012f*sinf(z.x*14+t)),.150f,.108f,.0022f,.001f);if(pa<d){d=pa;id=47;}}
 *m=id;return d*.80f;}
// ---------------------------------------------------------------- the whale out of the drawing
static float wB[9];static void wsetup(void){float a=P[WYAW],b=P[WPIT],r=P[WROL],ca=cosf(a),sa=sinf(a),cb=cosf(b),sb=sinf(b),cr=cosf(r),sr=sinf(r);V F=v3(-sa*cb,sb,-ca*cb),X0=v3(ca,0,-sa),U0=v3(F.y*X0.z-F.z*X0.y,F.z*X0.x-F.x*X0.z,F.x*X0.y-F.y*X0.x);if(U0.y<0)U0=mul(U0,-1);V X=add(mul(X0,cr),mul(U0,sr)),U=sub(mul(U0,cr),mul(X0,sr));wB[0]=X.x;wB[1]=X.y;wB[2]=X.z;wB[3]=U.x;wB[4]=U.y;wB[5]=U.z;wB[6]=-F.x;wB[7]=-F.y;wB[8]=-F.z;}
C V wl(V w){w=mul(sub(w,v3(P[WX],P[WY],P[WZ])),1/P[WS_]);return v3(w.x*wB[0]+w.y*wB[1]+w.z*wB[2],w.x*wB[3]+w.y*wB[4]+w.z*wB[5],w.x*wB[6]+w.y*wB[7]+w.z*wB[8]);}
C V wbend(V p){float u=p.z+.5f;p.y-=.050f*sinf(P[WT]-u*2.6f)*u*u*1.6f-.010f;p.x-=.030f*sinf(P[WT]*.5f+1-u*2)*u*u;return p;}
C float wrad(float u){float a=.128f*powf(cl(u/.33f,0,1),.44f);float b=1-.91f*powf(cl((u-.33f)/.65f,0,1),1.12f);return a*b+.004f;}
C float wmouth(float u){return .012f-.055f*ss(.10f,.275f,u)+.020f*ss(.0f,.08f,u);}
C float whale(V w,int*m){V p=wl(w);float bb=box(p,.42f,.24f,.60f,0);if(bb>.06f){*m=60;return bb*P[WS_]*.9f;}V o=p;p=wbend(p);float u=p.z+.5f,ax=fabsf(p.x);V q=v3(ax,p.y,p.z);float uc=cl(u,0,1);float R=wrad(uc);float head=ss(.30f,.05f,uc);
 float sy=p.y>0?mixf(.96f,.62f,head):mixf(1.05f,1.10f,head);float sx=mixf(1.0f,.92f,head)*mixf(1,.62f,ss(.7f,.98f,uc));float an=atan2f(ax,-p.y);
 float gro=ss(1.38f,1.20f,an)*ss(.015f,.06f,uc)*ss(.60f,.46f,uc);float pl=.0026f*(1-powf(fabsf(sinf(an*21)),.45f))*gro;
 float dz=u<0?-u:u>1?u-1:0;float d=(hypotf(hypotf(p.x/sx,p.y/sy)-0,0)-R)*.62f;d=hypotf(fmaxf(d,0),dz)+fminf(d,0)+pl;
 float my=wmouth(uc);float ml=fabsf(p.y-my*1.f);d+=.0036f*ss(.0042f,.0f,ml)*ss(.285f,.27f,uc)*(ax>.012f);d-=.0040f*ss(.010f,.003f,fabsf(p.y-my+.008f))*ss(.28f,.25f,uc); // the lip
 // knuckles along the jaw and the crown
 if(uc<.27f){float cu=uc*30,cv=an*7;float fu=cu-floorf(cu)-.5f,fv=cv-floorf(cv)-.5f;int id=(int)floorf(cu)*17+(int)floorf(cv)*31;float r=hypotf(fu,fv);float on=hs(id)>.52f&&(p.y>my+.010f||fabsf(p.y-my+.022f)<.010f);d-=on*.0050f*ss(.34f,.05f,r)*ss(.02f,.05f,uc);}
 V ey=sub(q,v3(.1150f,wmouth(.285f)+.010f,-.5f+.292f));float el=len(ey);d-=.0050f*ss(.022f,.008f,el);d+=.0016f*sinf(el*900)*ss(.030f,.012f,el);*m=60;float eb=len(sub(ey,v3(.0000f,0,0)))-.0082f;if(eb<d){d=eb;*m=61;}
 d-=.0014f*(vn(mul(p,70))-.5f);
 // back fin, small and proud
 {V f=sub(p,v3(0,R*.86f+.006f,.175f));f=rx(f,.65f);d=smin(d,ell(f,.0055f,.034f,.020f),.014f);}
 // arms: a third of her, scalloped on the leading edge
 {V s0=v3(.095f,-.045f,-.150f),s1=v3(.205f,-.105f-.020f*sinf(P[WT]*.9f),-.085f),s2=v3(.325f,-.120f-.055f*sinf(P[WT]*.9f-.5f),.030f);V n=nrm(v3(.35f,.93f,-.10f));float hN=dot(sub(q,s0),n);V z=add(q,mul(n,hN*1.9f));V z0=s0,z1=add(s1,mul(n,dot(sub(s1,s0),n)*1.9f)),z2=add(s2,mul(n,dot(sub(s2,s0),n)*1.9f));float f=smin(caps(z,z0,z1,.034f,.031f),caps(z,z1,z2,.031f,.009f),.02f);float al=dot(sub(q,s0),nrm(sub(s2,s0)));f-=.0045f*powf(fabsf(sinf(al*62)),2)*(1);f*=.42f;if(f<d+.02f){d=smin(d,f,.016f);}}
 // flukes
 {V f=sub(q,v3(.0f,0,.478f));f=rx(f,.10f*cosf(P[WT]-2.6f)*2);float x=f.x/.205f;float le=.010f+.105f*powf(cl(x,0,1),1.25f),te=.050f+.060f*powf(cl(x,0,1),1.5f)+.012f*sinf(x*24)*x-.030f*expf(-x*x*160);float t=.0085f*(1-x*.8f);float dx=fmaxf(f.x-.205f,0);float dd=fmaxf(fmaxf(le-f.z,f.z-te)*.6f,fabsf(f.y+.030f*x*x)-t);dd=hypotf(fmaxf(dd,0),dx)+fminf(dd,0);d=smin(d,dd,.010f);}
 (void)o;return d*P[WS_]*.80f;}
// ---------------------------------------------------------------- a thousand people who did look
C float crowd(V p,int*m){float ang=atan2f(p.x,-p.z),rr=hypotf(p.x,p.z),d=1e9f;int i0=(int)floorf((rr-6.2f)/1.35f+.5f);*m=70;if(rr<4.2f)return 5.0f-rr;for(int j=-1;j<2;j++){int i=i0+j;if(i<0)i=0;if(i>17)i=17;float R=6.2f+1.35f*i,Y=-.55f+1.42f*i;
  float a=rr-(R-.55f),c=p.y-Y;float st=fmaxf(-a,c);st=fmaxf(st,-(p.y-Y+1.6f));float rail=fmaxf(fabsf(rr-(R-.50f))-.05f,fabsf(p.y-Y-.34f)-.36f)-.012f*fabsf(sinf(ang*R*4.f));st=fminf(st,rail);if(st<d){d=st;*m=70;}
  if(p.y>Y-.4f&&p.y<Y+2.6f){float n=floorf(6.28318f*R/.66f),w=6.28318f/n;float k=floorf(ang/w+.5f);int id=(int)k*31+i*977;float t=(ang-k*w)*R-.10f*(hs(id)-.5f),y=p.y-Y-.10f*fabsf(sinf(P[NOW]*(5+2*hs(id+1))+hs(id+2)*6))*P[CLAP],z=rr-R-.12f*(hs(id+3)-.5f);float s=.86f+.2f*hs(id+4);V q=v3(fabsf(t)/s,y/s,z/s);
   float bo=caps(q,v3(0,.2f,0),v3(0,1.02f,0),.20f,.15f);bo=smin(bo,ell(sub(q,v3(0,1.14f,0)),.215f,.12f,.13f),.08f);float he=ell(sub(q,v3(0,1.47f,-.02f)),.095f,.125f,.105f);float cl2=.5f+.5f*sinf(P[NOW]*(11+3*hs(id+5))+hs(id+6)*6);V el=v3(.27f,1.02f+.18f*P[CLAP],-.10f),ha=v3(.025f+.10f*cl2,1.16f+(hs(id+7)>.62f?.62f:.10f)*P[CLAP],-.27f);float ar=smin(caps(q,v3(.20f,1.15f,0),el,.060f,.050f),caps(q,el,ha,.048f,.035f),.03f);bo=smin(bo,ar,.03f);float e=fminf(bo,he)*s*.8f;if(e<d){d=e;*m=he<bo?72:71;}float hd=(len(sub(q,ha))-.050f)*s;if(hd<d){d=hd;*m=72;}float hr=ell(sub(q,v3(0,1.51f,.015f)),.104f,.122f,.108f);hr=fmaxf(hr,-(q.z+.045f))*s*.8f;if(hr<d){d=hr;*m=73;}}}
 return d*.72f;}
// ---------------------------------------------------------------- the train that takes her
C float train(V p,int*m){V q=v3(p.x-P[TRX],p.y,p.z-.55f);*m=80;float d=1e9f;float aw=fabsf(q.z);
 float dk=fmaxf(fabsf(p.y+.95f)-.16f,aw-1.55f);dk=fminf(dk,fmaxf(fabsf(p.y+.74f)-.05f,fabsf(aw-.72f)-.04f));{float sl=fmodf(p.x+800,.7f)-.35f;dk=fminf(dk,box(v3(sl,p.y+.79f,q.z),.11f,.04f,1.25f,.01f));}{float ax=fmodf(p.x+800,9.f)-4.5f;float ar=fmaxf(aw-1.25f,p.y+1.0f);ar=fmaxf(ar,-(hypotf(ax,fmaxf(p.y+5.6f,0))-3.55f));ar=fmaxf(ar,-(-1.0f-p.y>4.6f?3.55f-fabsf(ax):-9));dk=fminf(dk,ar);dk=fminf(dk,fmaxf(fabsf(fabsf(ax)-0)-4.5f,fmaxf(fabsf(p.y+1.16f)-.06f,aw-1.62f)));}dk=fmaxf(dk,3.7f-p.x);if(dk<d){d=dk;*m=80;}
 if(q.x>-2.5f&&q.x<92&&p.y>-1.2f){float c=floorf(q.x/9.6f);c=cl(c,0,8);float u=q.x-c*9.6f-4.55f;V b=v3(u,q.y-1.52f,q.z);float bo=box(b,4.45f,1.62f,1.32f,.12f);float ro=fmaxf(hypotf((q.y-2.55f)*1.25f,q.z*.92f)-1.32f,fabsf(u)-4.6f);bo=smin(bo,fmaxf(ro,2.4f-q.y),.05f);
  float wu=fmodf(u+45.f,1.18f)-.59f;V w=v3(wu,q.y-1.75f,aw-1.32f);float win=box(w,.40f,.55f,.10f,.06f);if(fabsf(u)<4.1f){bo=fmaxf(bo,-win);float fr=fmaxf(box(w,.455f,.605f,.030f,.05f),-box(w,.40f,.55f,.2f,.05f));bo=fminf(bo,fr);}bo=fminf(bo,fmaxf(fabsf(q.y-1.02f)-.035f,fmaxf(aw-1.36f,fabsf(u)-4.45f)));bo=fminf(bo,fmaxf(fabsf(q.y-.12f)-.05f,fmaxf(aw-1.38f,fabsf(u)-4.5f)));if(bo<d){d=bo;*m=81;}
  float gl=box(sub(b,v3(0,.23f,0)),4.1f,.60f,1.25f,0);if(gl<d){d=gl;*m=82;}
  float wh=1e9f;for(int s=-1;s<2;s+=2)for(int k=-1;k<2;k+=2){V z=v3(u-s*3.1f-k*.62f,q.y+.34f,aw-.78f);float o=fmaxf(fabsf(hypotf(z.x,z.y)-.33f)-.035f,fabsf(z.z)-.05f);float sp=fmaxf(fabsf(sinf(atan2f(z.y,z.x)*4+P[TRX]*3))*.09f-.02f,fmaxf(hypotf(z.x,z.y)-.33f,fabsf(z.z)-.02f));wh=fminf(wh,fminf(o,sp*.7f));}wh=fminf(wh,box(v3(fabsf(u)-3.1f,q.y+.12f,q.z),1.1f,.09f,.85f,.02f));if(wh<d){d=wh;*m=80;}
  // the little balcony at the very end, where people stand to wave
  V z=v3(q.x+.62f,q.y,q.z);float ba=box(sub(z,v3(0,-.07f,0)),.66f,.06f,1.28f,.01f);float rl=fmaxf(fabsf(q.y-.98f)-.028f,fmaxf(fabsf(fabsf(z.x+.0f)-.62f*(z.x<0))-.03f-(z.x<0?0:9)*0,aw-1.26f));rl=fminf(hypotf(z.x+.62f,q.y-.98f)-.028f,hypotf(z.x+.62f,q.y-.12f)-.02f);rl=fmaxf(rl,aw-1.26f);float bz=fmodf(q.z+12.6f,.14f)-.07f;rl=fminf(rl,fmaxf(hypotf(z.x+.62f,bz)-.011f,fmaxf(fabsf(q.y-.52f)-.46f,aw-1.26f)));rl=fminf(rl,fmaxf(hypotf(q.y-.98f,aw-1.25f)-.026f,fabsf(z.x)-.62f));rl=fminf(rl,fmaxf(hypotf(z.x+.60f,aw-1.24f)-.035f,fabsf(q.y-1.5f)-1.5f));float rf=box(sub(z,v3(-.02f,3.02f-.10f*q.z*q.z*.5f,0)),.72f,.05f,1.30f,.02f);ba=fminf(ba,fminf(rl,rf));if(ba<d){d=ba;*m=81;}float la=ell(sub(z,v3(-.35f,2.66f,0)),.10f,.15f,.10f);if(la<d){d=la;*m=83;}}
 else if(p.y>-1.2f){float g=q.x<=-2.5f?-2.4f-q.x:q.x-91;g=fmaxf(g,.4f);if(q.x<0||q.x>92)d=fminf(d,fmaxf(g,box(v3(q.x-45.f,q.y-1.5f,q.z),46.5f,2.f,1.5f,0)));}
 return d*.85f;}
C float chair(V p){p=sub(p,SEAT);if(len(sub(p,v3(0,.6f,0)))>1.15f)return len(sub(p,v3(0,.6f,0)))-1.0f;float tuft=.010f*(cosf(p.x*22)*cosf(p.y*22));float d=box(sub(p,v3(0,.24f,-.02f)),.36f,.13f,.36f,.05f);d=smin(d,box(sub(p,v3(0,.42f,-.06f)),.30f,.075f,.32f,.06f),.02f);V b=rx(sub(p,v3(0,.42f,.36f)),.16f);float hh=.42f+.10f*cosf(b.x*3.6f);d=smin(d,box(sub(b,v3(0,hh*.9f,0)),.36f,hh,.085f,.07f)-tuft*(b.z<0),.03f);
 for(int s=-1;s<2;s+=2){d=smin(d,box(sub(p,v3(s*.385f,.38f,-.02f)),.065f,.24f,.36f,.05f),.02f);V r=sub(p,v3(s*.395f,.63f,-.02f));d=smin(d,fmaxf(hypotf(r.x,r.y)-.085f,fabsf(r.z)-.38f)-.004f*sinf(r.z*60),.02f);V w=rx(sub(p,v3(s*.33f,.93f,.24f)),.16f);d=smin(d,box(w,.055f,.22f,.16f,.05f),.03f);for(int z=-1;z<2;z+=2)d=fminf(d,caps(p,v3(s*.32f,.12f,z*.31f),v3(s*.34f,0,z*.33f),.032f,.016f));}return d*.85f;}
C float lampd(V p,int*m){p=sub(p,v3(-1.25f,0,1.75f));if(hypotf(p.x,p.z)>.6f)return hypotf(p.x,p.z)-.5f;float d=cyl(sub(p,v3(0,.02f,0)),.16f,.02f)-.01f;d=fminf(d,fmaxf(hypotf(p.x,p.z)-.014f-.012f*ss(.03f,0,fabsf(fmodf(p.y+.2f,.5f)-.25f)),p.y-1.62f));*m=6;float R=.30f-.34f*(p.y-1.42f)-.05f*sinf((p.y-1.42f)*9);float s=fabsf(hypotf(p.x,p.z)*(1+.012f*sinf(atan2f(p.x,p.z)*24))-R)-.004f;s=fmaxf(s,fabsf(p.y-1.62f)-.20f);float fr=fmaxf(fabsf(hypotf(p.x,p.z)-.367f)-.004f,fabsf(p.y-1.39f)-.035f-.008f*sinf(atan2f(p.x,p.z)*50));s=fminf(s,fr);if(s<d){d=s;*m=9;}return d*.85f;}
C float clockd(V p,int*m){p=sub(p,v3(-.70f,0,2.80f));float bb=box(sub(p,v3(0,1.05f,0)),.38f,1.15f,.3f,0);if(bb>.3f)return bb;float d=box(sub(p,v3(0,.20f,0)),.26f,.20f,.17f,.01f);d=fminf(d,box(sub(p,v3(0,.93f,0)),.19f,.56f,.13f,.008f));d=fminf(d,box(sub(p,v3(0,1.66f,0)),.25f,.24f,.16f,.01f));d=fminf(d,fmaxf(hypotf(p.x,p.y-1.80f)-.26f,fabsf(p.z)-.16f));for(int s=-1;s<2;s+=2)d=fminf(d,len(sub(p,v3(s*.21f,2.02f,-.1f)))-.04f);d=fmaxf(d,-box(sub(p,v3(0,.93f,-.14f)),.125f,.44f,.05f,.004f));*m=5;float f=fmaxf(hypotf(p.x,p.y-1.68f)-.175f,fabsf(p.z+.165f)-.008f);if(f<d){d=f;*m=10;}float an=.16f*sinf(P[NOW]*3.1f);V q=rz(sub(p,v3(0,1.40f,-.10f)),an);float pe=fminf(fmaxf(hypotf(q.x,q.z)-.007f,fabsf(q.y+.32f)-.32f),fmaxf(hypotf(q.x,q.y+.66f)-.062f,fabsf(q.z)-.012f));if(pe<d){d=pe;*m=8;}return d;}
C float frame1(V p,float a,float b){float d=box(p,a,b,.026f,.006f);d=fmaxf(d,-box(sub(p,v3(0,0,-.03f)),a-.045f,b-.045f,.03f,.002f));float r=fmaxf(fabsf(p.x)-a,fabsf(p.y)-b);return d-.004f*sinf((p.x+p.y)*90)*(r>-.05f);}
C float wallback(V p,int*m){ // local: wall is the plane z=3.0, base at y=0
 float d=3.0f-p.z;*m=1;if(d>.75f)return d-.55f;
 // tall window with a night outside
 V w=sub(p,v3(.78f,1.62f,3.0f));float o=box(w,.62f,1.02f,.20f,0);d=fmaxf(d,-o);float fr=fmaxf(box(w,.70f,1.10f,.055f,.01f),-box(w,.60f,1.00f,.3f,0));fr=fminf(fr,box(w,.022f,1.0f,.03f,.004f));for(int i=-1;i<2;i++)fr=fminf(fr,box(sub(w,v3(0,i*.50f+.0f,0)),.6f,.018f,.028f,.004f));fr=fminf(fr,box(sub(p,v3(.78f,.55f,2.93f)),.80f,.035f,.12f,.01f));if(fr<d){d=fr;*m=2;}float gl=3.16f-p.z;if(gl<d&&o<.02f){d=gl;*m=3;}
 for(int s=-1;s<2;s+=2){V c=sub(p,v3(.78f+s*.86f,1.52f,2.88f));float k=ss(1.2f,-1.2f,c.y);float wd=.19f+.05f*k-.10f*expf(-(c.y+.35f)*(c.y+.35f)*18);float off=s*.06f*expf(-(c.y+.35f)*(c.y+.35f)*18);float q=box(v3(c.x-off,c.y,c.z+.028f*sinf((c.x-off)/wd*11+.4f*sinf(c.y*3+P[NOW]*.6f))),wd,1.42f,.035f,.02f)*.6f;if(q<d){d=q;*m=4;}}
 V rd=sub(p,v3(.78f,2.92f,2.86f));float q=fmaxf(hypotf(rd.y,rd.z)-.022f,fabsf(rd.x)-1.22f);for(int s=-1;s<2;s+=2)q=fminf(q,len(sub(rd,v3(s*1.25f,0,0)))-.05f);if(q<d){d=q;*m=8;}
 // panels, dado rail, skirting
 float wa=fabsf(p.y-.92f)-.03f;wa=fmaxf(wa,2.955f-p.z)*1.f;q=fmaxf(fabsf(p.y-.92f)-.032f,2.945f-p.z);q=fminf(q,fmaxf(fabsf(p.y-.09f)-.09f,2.955f-p.z));q=fminf(q,fmaxf(fabsf(p.y-3.12f)-.07f,2.90f-p.z));(void)wa;if(fabsf(p.x-.78f)>.72f||p.y>2.8f||p.y<.5f){if(q<d){d=q;*m=2;}}
 float px=fmodf(p.x+20.3f,.82f)-.41f;q=box(v3(px,p.y-.50f,p.z-2.985f),.33f,.26f,.012f,.004f);q=fmaxf(q,-box(v3(px,p.y-.50f,p.z-2.97f),.295f,.225f,.02f,.002f));if(q<d){d=q;*m=2;}
 // photographs: the two of them, everywhere
 static const float F[7][4]={{-2.55f,2.12f,.20f,.27f},{-2.02f,2.26f,.15f,.19f},{-1.98f,1.70f,.19f,.15f},{-2.60f,1.52f,.15f,.12f},{-1.45f,2.05f,.17f,.23f},{2.18f,2.10f,.24f,.31f},{2.78f,2.02f,.16f,.21f}};for(int i=0;i<7;i++){q=frame1(sub(p,v3(F[i][0],F[i][1],2.975f)),F[i][2],F[i][3]);if(q<d){d=q;*m=11;}q=box(sub(p,v3(F[i][0],F[i][1],2.972f)),F[i][2]-.044f,F[i][3]-.044f,.006f,0);if(q<d){d=q;*m=12;}}return d;}
C float wallside(V p,float s,int*m){float d=3.45f-s*p.x;*m=1;if(d>.6f)return d-.45f;float q=fmaxf(fabsf(p.y-.92f)-.032f,3.395f-s*p.x);q=fminf(q,fmaxf(fabsf(p.y-.09f)-.09f,3.405f-s*p.x));q=fminf(q,fmaxf(fabsf(p.y-3.12f)-.07f,3.35f-s*p.x));if(q<d){d=q;*m=2;}float pz=fmodf(p.z+20.1f,.82f)-.41f;q=box(v3(s*p.x-3.435f,p.y-.50f,pz),.012f,.26f,.33f,.004f);q=fmaxf(q,-box(v3(s*p.x-3.42f,p.y-.50f,pz),.02f,.225f,.295f,.002f));if(q<d){d=q;*m=2;}if(s>0){V c=v3(s*p.x-3.40f,p.y-1.05f,p.z-.55f);q=fmaxf(box(c,.05f,1.10f,.55f,.01f),-box(c,.2f,1.02f,.46f,0));q=fminf(q,box(v3(c.x-.02f,c.y,c.z),.025f,1.03f,.47f,.004f)+.006f*(fabsf(fabsf(c.y)-.5f)<.38f&&fabsf(c.z)<.34f));if(q<d){d=q;*m=5;}}return d;}

// ---------------------------------------------------------------- small things that know what year it is
C float things(V p,int*m){float d=1e9f,e;*m=32;float age=P[AGE];
 // a table for the tea he forgets
 V t=sub(p,v3(.86f,0,.62f));float bb=hypotf(t.x,t.z)-.34f;if(bb>.35f||p.y>1.3f)d=fmaxf(bb-.1f,p.y-1.2f);else{d=cyl(sub(t,v3(0,.565f,0)),.235f,.014f)-.006f;float lg=hypotf(t.x,t.z)-.020f-.014f*sinf(t.y*38)*ss(.08f,.16f,t.y)*ss(.52f,.44f,t.y);d=fminf(d,fmaxf(lg,fabsf(t.y-.30f)-.27f));for(int k=0;k<3;k++){float a=k*2.094f+.4f;d=fminf(d,caps(t,v3(0,.12f,0),v3(.17f*cosf(a),.012f,.17f*sinf(a)),.017f,.013f));}
  V c=sub(t,v3(-.07f,.632f,-.06f));float mg=fmaxf(fabsf(hypotf(c.x,c.z)-.040f-.004f*c.y*20*.1f)-.0035f,fabsf(c.y)-.046f);mg=fminf(mg,fmaxf(hypotf(c.x,c.z)-.040f,fabsf(c.y+.040f)-.005f));mg=fminf(mg,fmaxf(hypotf(hypotf(c.x+.052f,c.y)-.022f,c.z)-.0055f,c.x+.038f));e=fmaxf(hypotf(c.x,c.z)-.037f,fabsf(c.y-.018f)-.003f);if(e<mg&&e<d){d=e;*m=37;}if(mg<d){d=mg;*m=33;}
  for(int k=0;k<3;k++){V z=ry(sub(t,v3(.075f,.590f+.030f*k,.065f)),.3f+.5f*hs(k*9+3));e=box(z,.074f-.006f*k,.0135f,.100f-.008f*k,.003f);e=e;if(e<d){d=e;*m=38;}}}
 // a plant somebody else used to water
 V q=sub(p,v3(2.05f,0,2.25f));bb=hypotf(q.x,q.z)-.62f;if(bb>.3f||p.y>2.f)d=fminf(d,fmaxf(bb-.05f,p.y-1.8f));else{float R=.135f+.10f*q.y;e=fmaxf(fabsf(hypotf(q.x,q.z)-R)-.012f,fabsf(q.y-.17f)-.17f);e=fminf(e,fmaxf(hypotf(q.x,q.z)-R,fabsf(q.y-.29f)-.01f));e=fminf(e,hypotf(hypotf(q.x,q.z)-.172f,q.y-.335f)-.018f);if(e<d){d=e;*m=33;}for(int k=0;k<11;k++){float a=k*2.4f+.3f,L=(.62f+.30f*hs(k*5))*(1-.25f*age),dr=.10f+.35f*hs(k*3)+1.15f*age;V u=v3(cosf(a),0,sinf(a));V a0=v3(0,.29f,0),a1=add(add(a0,mul(u,.12f)),v3(0,L*.62f,0)),a2=add(add(a1,mul(u,.20f)),v3(0,L*.30f-dr*.34f,0)),a3=add(add(a2,mul(u,.10f)),v3(0,-dr*.30f,0));V z=q;float fl=1;float w=smin(caps(z,a0,a1,.010f,.020f),smin(caps(z,a1,a2,.022f,.026f),caps(z,a2,a3,.026f,.003f),.01f),.01f)*fl;if(w<d){d=w;*m=36;}}}
 // the floor of a five-year-old
 if(age<.2f){V b=sub(p,v3(1.12f,0,-.62f));b=ry(b,.55f);float bl=len(sub(b,v3(0,.2f,0)))-.36f;if(bl>.25f)d=fminf(d,bl);else{float ax=fabsf(b.x);V s=v3(ax,b.y,b.z);e=ell(sub(b,v3(0,.135f,0)),.100f,.125f,.090f);e=smin(e,ell(sub(b,v3(0,.300f,-.010f)),.090f,.082f,.080f),.02f);e=smin(e,len(sub(s,v3(.070f,.370f,.0f)))-.032f,.012f);e=smin(e,caps(s,v3(.080f,.190f,-.02f),v3(.128f,.085f,-.070f),.034f,.030f),.015f);e=smin(e,caps(s,v3(.055f,.050f,-.04f),v3(.085f,.040f,-.150f),.042f,.040f),.015f);e-=.0022f*sinf(b.x*210)*sinf(b.y*200)*sinf(b.z*205);if(e<d){d=e;*m=34;}e=ell(sub(b,v3(0,.282f,-.082f)),.036f,.028f,.022f);if(e<d){d=e;*m=33;}for(int k=0;k<2;k++){e=len(sub(b,v3((k-.5f)*.062f,.322f,-.078f)))-.0085f;if(e<d){d=e;*m=39;}}e=len(sub(b,v3(0,.294f,-.103f)))-.009f;if(e<d){d=e;*m=39;}}
  static const float BL[6][5]={{-1.15f,.06f,-1.05f,.3f,0},{-1.02f,.06f,-1.12f,-.2f,1},{-1.08f,.18f,-1.08f,.6f,2},{.62f,.06f,-1.28f,.9f,3},{1.45f,.06f,-1.02f,.1f,4},{-1.62f,.06f,-.62f,1.1f,5}};for(int k=0;k<6;k++){V z=sub(p,v3(BL[k][0],BL[k][1],BL[k][2]));float l=len(z)-.11f;if(l>.15f){d=fminf(d,l);continue;}z=ry(z,BL[k][3]);e=box(z,.058f,.058f,.058f,.006f);e=fmaxf(e,-fmaxf(box(z,.044f,.044f,.07f,.002f),.054f-fabsf(z.z)));if(e<d){d=e;*m=40+0*k-5;}}}
 return d*.85f;}
C float torn(float a,float b){return 2.35f+.95f*vn(v3(a*1.3f+7,b,2.f))+.22f*vn(v3(a*7.f,b+3,5.f))+.08f*vn(v3(a*24.f,b,9.f));}
static V DC[22];static float DM[22][9];
static void dsetup(void){float t=P[DEB];for(int i=0;i<22;i++){float a=hs(i*7+1)*6.283f,r=1.6f+2.4f*hs(i*7+2);DC[i]=v3(r*cosf(a)*(1+.35f*t),2.9f+4.2f*hs(i*7+3)*(.35f+t)+.25f*sinf(P[NOW]*.8f+i),1.0f+r*sinf(a)*.8f);float A=hs(i*7+4)*6+t*(1+hs(i))+P[NOW]*.15f,B=hs(i*7+5)*6+t;for(int k=0;k<3;k++){V e=v3(k==0,k==1,k==2);e=ry(rx(e,A),B);DM[i][k]=e.x;DM[i][3+k]=e.y;DM[i][6+k]=e.z;}}}
C float debris(V p,int*m){float d=1e9f;for(int i=0;i<22;i++){V q=sub(p,DC[i]);if(DC[i].z<-.6f)continue;float l2=dot(q,q);if(l2>.5625f){float w=d+.6f;if(l2<w*w)d=sqrtf(l2)-.6f;continue;}const float*M=DM[i];q=v3(M[0]*q.x+M[1]*q.y+M[2]*q.z,M[3]*q.x+M[4]*q.y+M[5]*q.z,M[6]*q.x+M[7]*q.y+M[8]*q.z);float e=i%3?box(q,.07f+.05f*hs(i*3),.018f,.30f+.22f*hs(i*5),.004f)+.010f*vn(mul(q,18)):box(q,.16f+.1f*hs(i*3),.14f,.022f,.01f)+.05f*vn(mul(q,7))-.02f;if(e<d){d=e;*m=i%3?17:18;}}return d*.8f;}
C float map(V p,int*m,int lit){float d=1e9f;int k=0,q=0;float e;LP=p;WS=0;
 if(P[ROOF]>0&&p.y<-1.15f){if(P[WON]>0){d=whale(p,&q);k=q;}if(P[TRAIN]>0){e=train(p,&q);if(e<d){d=e;k=q;}}e=-1.0f-p.y;if(e<d){d=e;k=14;}*m=k;return d;}
 e=dad(p,&q);if(e<d){d=e;k=q;}
 if(P[GON]>0){e=girl(p,&q);if(e<d){d=e;k=q;}}
 if(P[WON]>0){e=whale(p,&q);if(e<d){d=e;k=q;}}
 if(P[TRAIN]>0){e=train(p,&q);if(e<d){d=e;k=q;}}
 if(P[PAP]>0){V z=sub(p,v3(P[PPX],P[PPY],P[PPZ]));z=rx(z,P[PPT]);e=box(v3(z.x,z.y-.010f*sinf(z.x*16+1),z.z),.150f,.0022f,.108f,.001f);if(e<d){d=e;k=30;}}
 e=chair(p);if(e<d){d=e;k=13;}if(P[THEA]<=0&&p.y<2.f){e=things(p,&q);if(e<d){d=e;k=q;}}if(P[THEA]<=0){e=lampd(p,&q);if(e<d){d=e;k=q;}}
 float R=P[ROOF];if(P[THEA]>0){e=crowd(p,&q);if(e<d){d=e;k=q;}e=fmaxf(p.y,hypotf(p.x,p.z)-4.6f);e=fmaxf(e,-p.y-.55f);if(e<d){d=e;k=14;}float r=hypotf(p.x,(p.z-.35f)*1.15f);e=fmaxf(r-1.65f,p.y-.014f-.003f*sinf(r*40))*.8f;if(e<d){d=e;k=15;}*m=k;return d;}
 if(p.y<4.2f){e=wallback(p,&q);{int q2;float e2=clockd(p,&q2);if(e2<e){e=e2;q=q2;}}if(e<d){float hy=R>0?mixf(3.3f,torn(p.x,1),ss(0,.5f,R)):3.3f;e=fmaxf(e,fmaxf(fabsf(p.x)-3.6f,p.z-3.25f));e=fmaxf(e,(p.y-hy)*.6f);if(R>0)e=fmaxf(e,(-.25f-.5f*vn(v3(p.x*1.7f,3,1))-.12f*vn(v3(p.x*9,3,1))-p.y)*.6f);if(e<d){d=e;k=q;WS=0;}}
  for(int s=-1;s<(P[OPENR]>0?1:2);s+=2){e=wallside(p,s,&q);if(e>=d)continue;float hy=R>0?mixf(3.3f,torn(p.z,5+s),ss(0,.5f,R)):3.3f;e=fmaxf(e,fmaxf((p.y-hy)*.6f,s*p.x-3.65f));if(R>0){e=fmaxf(e,(-.25f-.5f*vn(v3(p.z*1.7f,s*4,1))-.12f*vn(v3(p.z*9,3,1))-p.y)*.6f);}e=fmaxf(e,fabsf(p.z+.3f)-(R>0?3.55f:4.6f)+(R>0?.5f*vn(v3(1,p.y*2.2f,s)):0));if(e<d){d=e;k=q;WS=1;}}
  if(R<=0){e=3.2f-p.y;if(e<d){d=e;k=16;}e=p.z+4.4f;e=fminf(e,fmaxf(fabsf(p.y-.92f)-.032f,p.z+4.36f));e=fminf(e,fmaxf(fabsf(p.y-.09f)-.09f,p.z+4.36f));if(e<d){d=e;k=1;WS=0;}float bs=box(sub(p,v3(-1.5f,1.05f,-4.25f)),.62f,1.05f,.16f,.01f);bs=fmaxf(bs,-box(v3(p.x+1.5f,fmodf(p.y+9.92f,.40f)-.20f,p.z+4.08f),.57f,.175f,.16f,.002f));float bk=1e9f;if(bs<.35f&&fabsf(p.x+1.5f)<.57f&&p.y<2.05f){float bu=(p.x+40)/.052f;int bi=(int)floorf(bu);float yy=fmodf(p.y+9.92f,.40f);int sh=(int)floorf((p.y+9.92f)/.40f);float hh=.25f+.10f*hs(bi*7+sh*91);bk=fmaxf(fabsf(bu-bi-.5f)*.052f-.023f,fmaxf(yy-hh,p.z+4.14f+.02f*hs(bi*5+sh)));bk=fmaxf(bk,-(p.z+4.35f));}if(bs<d){d=bs;k=5;}if(bk<d){d=bk;k=31;}}}else if(p.y-3.4f<d&&p.y<9){d=fminf(d,p.y-3.3f);}
 if(R>0){float bx=box(sub(p,v3(0,5.2f,1.0f)),6.f,4.6f,4.6f,0);if(bx>.6f)d=fminf(d,bx+.05f);else{e=debris(p,&q);if(e<d){d=e;k=q;}}}
 e=box(sub(p,v3(0,-.06f,-.5f)),3.55f,.06f,4.0f,.01f);if(R>0){float bd=floorf((p.x+40)/.145f);e=fmaxf(e,(-3.9f+.9f*hs((int)bd*5+2)-p.z)*.8f);float j=box(v3(fmodf(p.x+40,.9f)-.45f,p.y+.22f,p.z+.2f),.045f,.10f,3.5f,.005f);j=fmaxf(j,fabsf(p.x)-3.45f);e=fminf(e,j);}if(e<d){d=e;k=14;}float r=hypotf(p.x,(p.z-.35f)*1.15f);e=fmaxf(r-1.65f,p.y-.014f-.003f*sinf(r*40))*.8f;if(e<d){d=e;k=15;}
 *m=k;return d;}
// ---- pen
C float line(float c,float w,float aa){float f=c-floorf(c);f=fabsf(f-.5f)*2;return ss(w+aa,w-aa,f);} // ink where near 0
static float SCL=1; // the pen keeps its width on bigger paper
C float pen(float c,float foot,float tone,float per){foot*=SCL;float L=log2f(1/(per*foot));float l0=floorf(L),w=L-l0;float f=exp2f(l0);float dk=cl(1.02f-tone,0,1);float wd=dk*1.05f-.04f;if(wd<=0)return 0;float a=line(c*f,wd,.42f/per*1.6f/SCL),b=line(c*f*2,wd,.42f/per*2.6f/SCL);return mixf(a,b,ss(.25f,.75f,w));}
C float seg(float x,float y,float ax,float ay,float bx,float by){float px=x-ax,py=y-ay,dx=bx-ax,dy=by-ay;float h=cl((px*dx+py*dy)/(dx*dx+dy*dy),0,1);return hypotf(px-dx*h,py-dy*h);}
C float arcq(float x,float y,float x0,float y0,float x1,float y1,float x2,float y2){float d=9;float a=x0,b=y0;for(int i=1;i<=10;i++){float t=i/10.f;float u=1-t;float X=u*u*x0+2*u*t*x1+t*t*x2,Y=u*u*y0+2*u*t*y1+t*t*y2;d=fminf(d,seg(x,y,a,b,X,Y));a=X;b=Y;}return d;}

C float shad(V p,V n,V L,float mx,float k0){float k=1,t=.02f;int mm;for(int a=0;a<36&&t<mx;a++){float h=map(add(p,add(mul(n,.004f),mul(L,t))),&mm,1);k=fminf(k,k0*h/t);if(k<.02f)return 0;t+=cl(h,.012f,1.2f);}return cl(k,0,1);}
C float cden(V p){float h=(p.y-9)/26;if(h<0||h>1)return 0;V q=v3(p.x*.060f+P[NOW]*.010f,p.y*.085f,p.z*.060f);float b=fbm(q,3);V z=add(q,v3(b*1.4f,b*.8f,7));float d=fbm(mul(z,1.25f),5);d=d*1.35f+.22f*b;return cl((d-.70f+.20f*fabsf(h-.25f))*6.5f,0,1);}
static V MO;
C float sea(V p,V c){ // the clouds far under the floor, lit from the side
 float f=fbm(v3(p.x*.045f+P[NOW]*.01f,2,p.z*.045f),5);float g=fbm(v3((p.x-1.8f)*.045f+P[NOW]*.01f,2,(p.z-.9f)*.045f),5);float far=ss(170,40,hypotf(p.x-c.x,p.z-c.z));float h=ss(.36f,.66f,f);return .035f+far*(h*.42f+h*cl((f-g)*9.f+.25f,0,1)*1.1f)*.85f+(1-far)*.20f;}
static void skyc(V c,V r,float*T,float*wh){if(r.y<.0f){float t=(-16-c.y)/fminf(r.y,-.02f);*T=sea(add(c,mul(r,t)),c);return;}if(r.y<.12f){*T=.20f;return;}float t0=(9-c.y)/r.y,t1=fminf((35-c.y)/r.y,130);float tr=1,L=0;int N=34;float st=(t1-t0)/N;if(t0>125){*T=.10f;return;}for(int i=0;i<N&&tr>.03f;i++){V p=add(c,mul(r,t0+st*(i+.5f)));float d=cden(p);if(d>.01f){float s1=cden(add(p,mul(MO,1.6f))),s2=cden(add(p,mul(MO,4.5f)));float li=expf(-1.5f*s1-1.1f*s2);float a=1-expf(-d*st*.42f);L+=tr*a*(.030f+1.5f*li);tr*=1-a;}}
 float mm=cl(dot(r,MO),0,1);float back=.055f+.35f*powf(mm,7)+.9f*powf(mm,60);*T=mixf(.20f,L+tr*back,ss(.12f,.34f,r.y));if(0){V s=mul(r,190);int id=(int)floorf(s.x)*73+(int)floorf(s.y)*179+(int)floorf(s.z)*283;if(hs(id)>.9972f)*T+=tr*.8f*hs(id*3+1);}(void)wh;}
C float childwhale(float x,float y,float*yel){ // what she drew
 float k=0;*yel=0;float b=fabsf(hypotf(x/1.15f,(y+.05f)/.62f)-.62f)*.62f;k=fmaxf(k,ss(.040f,.018f,b));k=fmaxf(k,ss(.036f,.014f,seg(x,y,.62f,.05f,.95f,.36f)));k=fmaxf(k,ss(.036f,.014f,seg(x,y,.95f,.36f,1.10f,.10f)));k=fmaxf(k,ss(.036f,.014f,seg(x,y,.62f,.05f,1.08f,.10f)));k=fmaxf(k,ss(.055f,.03f,hypotf(x+.40f,y-.02f)));k=fmaxf(k,ss(.032f,.012f,arcq(x,y,-.62f,-.16f,-.45f,-.30f,-.22f,-.18f)));k=fmaxf(k,ss(.03f,.012f,arcq(x,y,-.15f,.36f,-.22f,.62f,-.42f,.58f)));k=fmaxf(k,ss(.03f,.012f,arcq(x,y,-.15f,.36f,-.08f,.62f,.12f,.58f)));
 float h=hypotf(x-.12f,y-.60f);*yel=fmaxf(ss(.10f,.08f,h)*0,ss(.03f,.0f,fmaxf(fabsf(x-.16f)-.10f*(1-(y-.36f)*2.5f),fabsf(y-.47f)-.11f)));k=fmaxf(k,ss(.026f,.010f,fabsf(hypotf(x-.16f,y-.64f)-.065f)));return k;}
void setp(const float*q){memcpy(P,q,sizeof(P));gsetup();wsetup();dsetup();MO=nrm(v3(-.74f,.56f,-.36f));}
void render(int W,int H,const float*cam,const float*B,float foc,float per,unsigned char*o,unsigned char*mask,float*dep){
 V c=v3(cam[0],cam[1],cam[2]),X=v3(B[0],B[1],B[2]),U=v3(B[3],B[4],B[5]),F=v3(B[6],B[7],B[8]);float px=1/foc;SCL=fmaxf(1,(W<H?W:H)/1080.f);V LA=v3(-1.25f,1.55f,1.75f);V PW=add(SEAT,add(PH,v3(0,.012f,.035f)));V PN=nrm(v3(0,.42f,.91f));int SW=W/3+2,SH=H/3+2;float*SM=NULL;
 if(P[THEA]<=0&&P[ROOF]>0){SM=malloc(sizeof(float)*SW*SH);
 #pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<SH;y++)for(int x=0;x<SW;x++){V r=nrm(add(F,add(mul(X,(x*3+.5f-W*.5f)*px),mul(U,-(y*3+.5f-H*.5f)*px))));float w;skyc(c,r,&SM[y*SW+x],&w);}}
 #pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){size_t i=(size_t)y*W+x;V r=nrm(add(F,add(mul(X,(x+.5f-W*.5f)*px),mul(U,-(y+.5f-H*.5f)*px))));float s=.05f;int m=0,hit=0;for(int k=0;k<260;k++){float d=map(add(c,mul(r,s)),&m,0);if(d<.00045f*s+.00015f){hit=1;break;}s+=d*.90f;if(s>75)break;}
  mask[i]=0;dep[i]=99;o[i*4+3]=255;
  if(!hit){float T,w=0;if(P[THEA]>0){T=.03f+.12f*ss(.5f,1,r.y);}else if(SM){float fx=x/3.f,fy=y/3.f;int ix=(int)fx,iy=(int)fy;fx-=ix;fy-=iy;const float*q=SM+iy*SW+ix;T=(q[0]*(1-fx)+q[1]*fx)*(1-fy)+(q[SW]*(1-fx)+q[SW+1]*fx)*fy;if(r.y>.15f){V z=mul(r,190);int id=(int)floorf(z.x)*73+(int)floorf(z.y)*179+(int)floorf(z.z)*283;if(hs(id)>.9972f)T+=.7f*hs(id*3+1)*ss(.16f,.05f,T);}}else skyc(c,r,&T,&w);T*=P[SKY];float tn=1-expf(-T*1.7f);float ang=r.x*1.2f+r.y*.9f+.42f*tn;float ink=pen(ang,px*1.8f,tn*1.05f+.10f,4.6f)*.60f;float v=cl(tn*(1-ink*.6f)*.96f,0,1);o[i*4]=(unsigned char)(240*v+7);o[i*4+1]=(unsigned char)(238*v+8);o[i*4+2]=(unsigned char)(232*v+10);continue;}
  V p=add(c,mul(r,s));float e=fmaxf(.0008f*s,.0005f);int mm;V n;{float a=map(add(p,v3(e,-e,-e)),&mm,0),b=map(add(p,v3(-e,-e,e)),&mm,0),g=map(add(p,v3(-e,e,-e)),&mm,0),h=map(add(p,v3(e,e,e)),&mm,0);n=nrm(v3(a-b-g+h,-a-b+g+h,-a+b-g+h));}
  float foot=s*px,fc=cl(-dot(n,r),0,1);float sc=m>=60&&m<70?P[WS_]*.045f:1;float ao=1;{float oc=0,w=1;for(int k=1;k<6;k++){float h=(.012f+.035f*k*k*.35f)*sc;oc+=(h-map(add(p,mul(n,h)),&mm,1))*w/sc;w*=.72f;}ao=cl(1-2.4f*oc,0,1);}
  dep[i]=s;map(p,&mm,0);
  // light: the phone (cold), the lamp (warm), whatever comes in when the roof is gone
  float Tb=0,Tw=0,Tk=.060f*ao;
  if(P[PHONE]>0&&s<30){V l=sub(PW,p);float dl=len(l);l=mul(l,1/dl);float em=cl(-dot(l,PN)*0+dot(mul(l,-1),PN),0,1);float nd=cl(dot(n,l)*.85f+.15f,0,1);if(em*nd>.01f&&dl<5){float q=shad(p,n,l,dl-.05f,14);Tb=P[PHONE]*.30f*em*nd*(.12f+.88f*q)/(.085f+dl*dl);}}
  if(P[LAMP]>0&&s<30){V a=sub(LA,p);float da=len(a);a=mul(a,1/da);float nd=cl(dot(n,a)*.82f+.18f,0,1);float q=m==9?1:(.25f+.75f*shad(p,n,a,da-.42f,9));Tw=P[LAMP]*nd*q*1.7f/(.6f+da*da*.8f)*(m==9?1.6f:1);}
  float Tm=0;if(P[MOONL]>0){float nd=cl(dot(n,MO),0,1);float q=nd>0?shad(p,n,MO,m>=60&&m<70?9:22,m>=60?5:9):0;Tm=P[MOONL]*(1.15f*nd*q+.16f*(.5f+.5f*n.y)*ao+.10f*cl(dot(n,nrm(v3(.6f,.1f,-.7f))),0,1)*ao+(m>=60&&m<70?.34f*cl(-n.y*.8f+.2f,0,1)*ao:0));}
  {V fl=nrm(add(mul(r,-.75f),v3(-.35f,.55f,-.25f)));float q=cl(dot(n,fl)*.7f+.3f,0,1);Tw+=P[FILL]*q*ao*(m>=60&&m<70?.6f:1)*(m>=20&&m<50?1.25f:1);}
  if(P[SPOT]>0){V Ls=v3(P[GX]+2.5f,15,P[GZ]-5.f);V l=sub(Ls,p);l=nrm(l);V ax=nrm(sub(Ls,v3(P[GX],.6f,P[GZ])));float co=dot(l,ax);float cn=ss(.9945f,.9965f,co);float nd=cl(dot(n,l)*.85f+.15f,0,1);if(cn>0)Tm+=P[SPOT]*(m==14||m==15?.62f:1.15f)*cn*nd*shad(p,n,l,9,12);if(m>=70&&m<=73)Tm+=P[SPOT]*(.30f*cl(-dot(n,nrm(v3(p.x,p.y*.35f-1,p.z)))*.8f+.3f,0,1)+.42f*powf(1-fc,3))*ao;V l2=nrm(sub(v3(P[GX],1.0f,P[GZ]),p));float d2=len(sub(v3(P[GX],1.0f,P[GZ]),p));Tm+=P[SPOT]*2.6f*cl(dot(n,l2)*.7f+.3f,0,1)/(1.2f+d2*d2*.16f)*(.4f+.6f*ao);}
  if(P[TRAIN]>0&&m!=82&&m!=83){V L3=v3(P[TRX]-.9f,2.5f,.55f);V l=sub(L3,p);float dl=len(l);l=mul(l,1/dl);Tw+=P[TRAIN]*2.2f*cl(dot(n,l)*.75f+.25f,0,1)/(1+dl*dl*.30f);}
  if(P[ROOF]<=0&&P[THEA]<=0&&m>=13&&m<=30){V wd=sub(v3(.78f,1.9f,2.9f),p);float dl=len(wd);wd=mul(wd,1/dl);Tm+=.9f*powf(1-fc,2.2f)*cl(dot(n,wd)*.9f+.1f,0,1)*ao/(.5f+dl*.35f);}
  float T=Tk+Tb+Tw+Tm,al=.5f,a1=p.y,a2=p.x+p.z,extra=0,ink2=0,sharp=1;float Cr=1,Cg=.985f,Cb=.94f;int soft=0;V hv=nrm(sub(MO,r));float sp=P[MOONL]*powf(cl(dot(n,hv),0,1),40)*.5f;
  V dp=sub(p,SEAT);
  if(m>=20&&m<=29){mask[i]=128;float age=P[AGE];
   if(m==20){V h=dhead(dp);al=.92f;soft=1;a1=h.y+.3f*fabsf(h.x);a2=h.x+h.z;float hx=fabsf(h.x);if(len(h)<.2f&&h.z<-.02f){float k=0;k=fmaxf(k,.95f*ss(.0028f,.0012f,fabsf(h.y-(-.0005f-.0045f+30*(hx-.034f)*(hx-.034f)*.22f)))*ss(.0195f,.0165f,fabsf(hx-.034f)));k=fmaxf(k,.6f*ss(.0018f,.0006f,fabsf(h.y-.0165f+7*(hx-.034f)*(hx-.034f)))*ss(.019f,.015f,fabsf(hx-.034f)));k=fmaxf(k,.85f*ss(.0020f,.0008f,fabsf(h.y+.0665f))*ss(.021f,.017f,hx));
      float stub=(h.y<-.030f&&h.y>-.125f)?.40f*ss(.62f,.80f,vn(v3(h.x*620,h.y*620,h.z*620)))*ss(-.028f,-.05f,h.y):0;k=fmaxf(k,stub*(1-.5f*age));k=fmaxf(k,age*.6f*ss(.0016f,.0006f,fabsf(fmodf(fabsf(h.y-.0f+1),.0165f)-.008f+1.2f*(hx-.034f)*.1f))*ss(.056f,.062f,hx)*ss(.074f,.068f,hx)*ss(.022f,.012f,fabsf(h.y-.004f)));if(P[EYE]>0){float ex=(hx-.034f)/.0165f,ey=(h.y-.0075f)/(.0098f*P[EYE]+.0005f);float er=hypotf(ex,ey);if(er<1){float gx=(h.x>0?1:-1);(void)gx;float ir=hypotf(hx-.0335f,h.y-.0080f);k=ss(.0074f,.0064f,ir);k*=1-ss(.0026f,.0016f,hypotf(hx-.0355f,h.y-.0110f));T+=.25f;}k=fmaxf(k,.95f*ss(.20f,.06f,fabsf(er-1))*(ey>-.2f?1:.45f));}ink2=k;}}
   else if(m==21){V h=dhead(dp);al=mixf(.20f,.95f,age);if(age>.3f&&h.y<-.03f&&h.z<-.05f)ink2=.35f+.4f*ss(.2f,.7f,sinf(fabsf(h.x)*640+h.y*260));a1=atan2f(h.x,h.y+.02f)*.055f;a2=h.z;sp*=1.6f;}
   else if(m==22){al=.10f;sp*=3;extra=.05f;}
   else if(m==23||m==24){al=m==24?.60f:.66f;float an=atan2f(dp.x,-dp.z+.12f);a1=dp.y+.010f*fabsf(sinf(an*34));a2=an*.12f;}
   else if(m==25)al=1.0f;
   else if(m==26){al=.50f;a1=dp.y*.8f+dp.z*.5f+.02f*sinf(dp.x*30);a2=dp.x;}
   else if(m==27){al=.75f;a1=dp.z;}
   else if(m==28){al=.90f;{float g=expf(-len(sub(dp,add(PH,v3(0,.02f,.02f))))*13);Tb+=P[PHONE]*.9f*g;T+=P[PHONE]*.9f*g;}soft=1;a1=dp.x+dp.y*.4f;a2=dp.y;}
   else if(m==29){al=.07f;sp*=2;V f=rx(sub(dp,PH),-.42f);if(f.z>.004f&&fabsf(f.x)<.0365f&&fabsf(f.y)<.0775f){float yy=f.y+fmodf(P[THUMB]*.012f,.11f);float cy=fmodf(yy+1,.055f);float v=.72f;if(cy<.040f&&fabsf(f.x)<.031f)v=.45f+.35f*hs((int)floorf((yy+1)/.055f)*7);if(cy>.043f&&cy<.047f&&f.x<.012f)v=.25f;v*=P[PHONE]>0?1:.06f;if(P[GRIN]>0&&P[PHONE]>0){float a=hypotf(f.x,f.y-.018f);v=.16f;if(a<.020f)v=.9f;float R9=v*.8f,G9=v*.98f,B9=v*1.18f;if(a<.020f){R9=1;G9=.76f;B9=.16f;if(hypotf(f.x,f.y-.022f)<.0065f||hypotf(f.x*.8f,f.y-.006f)<.0095f){R9*=.25f;G9*=.25f;B9*=.3f;}}if(hypotf(f.x,f.y+.045f)<.0085f){R9=.95f;G9=.3f;B9=.25f;}if(fabsf(f.y+.016f)<.0022f&&fabsf(f.x)<.016f)R9=G9=B9=.85f;o[i*4]=(unsigned char)(cl(R9,0,1)*255);o[i*4+1]=(unsigned char)(cl(G9,0,1)*255);o[i*4+2]=(unsigned char)(cl(B9,0,1)*255);mask[i]=250;continue;}o[i*4]=(unsigned char)(cl(v*.80f,0,1)*255);o[i*4+1]=(unsigned char)(cl(v*.98f,0,1)*255);o[i*4+2]=(unsigned char)(cl(v*1.18f,0,1)*255);mask[i]=250;continue;}}
  }else if(m>=40&&m<=48){mask[i]=255;V q=gl(p);T+=.34f*(.45f+.55f*cl(dot(n,nrm(add(mul(r,-1),v3(-.25f,.5f,0)))),0,1))*(.4f+.6f*ao);a1=q.y+.2f*q.x;a2=q.x+q.z;
   if(m==40){al=1.0f;soft=1;Cr=1.02f;Cg=.76f;Cb=.12f;float th=atan2f(q.z,q.x);a1=th*.10f;a2=q.y;if(fabsf(q.y-Gg.hem-.035f)<.006f)al=.7f;T+=.05f;}
   else if(m==41){al=1.0f;soft=1;}else if(m==48){al=.42f;Cg=.80f;Cb=.55f;a1=q.y;if(fabsf(q.z)<.03f)al=.8f;}else if(m==42){al=1.05f;}else if(m==43){al=.16f;sp*=2;}else if(m==45){al=1.0f;Cr=1.02f;Cg=.76f;Cb=.12f;}
   else if(m==46){V h=ghead(q);al=.17f;a1=atan2f(h.x,h.y)*.05f;a2=h.z;sp*=2.2f;}
   else if(m==44){V h=ghead(q);al=1.0f;soft=1;float hx=fabsf(h.x),yy=h.y;if(h.z<-.01f){float k=0,sm=P[GSM];float ex=(hx-.037f)/.0125f,ey=(yy+.002f)/.0175f;float er=hypotf(ex,ey);float iris=ss(1.05f,.92f,er);float hl=ss(.0046f,.0032f,hypotf(h.x-(h.x>0?.041f:-.033f),yy-.0045f));k=fmaxf(k,iris*(1-hl));k=fmaxf(k,ss(.0030f,.0013f,arcq(hx,yy,.0200f,.0090f,.0360f,.0225f,.0560f,.0060f)));k=fmaxf(k,.8f*ss(.0026f,.0010f,arcq(hx,yy,.0210f,.0400f,.0380f,.0490f,.0560f,.0390f)));k=fmaxf(k,.6f*ss(.0020f,.0008f,arcq(h.x,yy,-.006f,-.0300f,0,-.0345f,.006f,-.0300f)));
      if(sm>.3f){float top=-.0500f+8*h.x*h.x,bot=-.0500f-.030f*sm*sqrtf(fmaxf(0,1-(h.x/.0290f)*(h.x/.0290f)));if(hx<.029f&&yy<top&&yy>bot){k=fmaxf(k,.92f);if(yy<bot+.0095f&&hx<.018f)k=.45f;}k=fmaxf(k,ss(.0024f,.0010f,fabsf(yy-top))*(hx<.031f));}
      else k=fmaxf(k,ss(.0026f,.0011f,arcq(h.x,yy,-.0190f,-.0570f+.006f*sm,0,-.0585f-.012f*sm,.0190f,-.0570f+.006f*sm)));k=fmaxf(k,.35f*ss(.35f,.65f,sinf((hx+yy*.5f)*900))*ss(.016f,.006f,hypotf(hx-.055f,yy+.030f)));ink2=k;}}
   else if(m==47){V t0=v3(P[GRX],P[GRY],P[GRZ]);V b=add(v3(Gg.sw,Gg.sy,0),mul(t0,(Gg.sy-.02f)*.60f+.05f));V z=rz(sub(q,add(b,v3(.02f,.085f,-.012f))),.12f);float ye;float kk=childwhale(z.x/.112f,z.y/.100f-.10f,&ye);al=1.15f;T+=.10f;ink2=.9f*kk;if(ye>.2f){Cg=.76f;Cb=.12f;}soft=1;}
  }else if(m>=60&&m<70){mask[i]=64;V q=wbend(wl(p));float u=q.z+.5f,ax=fabsf(q.x),an=atan2f(ax,-q.y);if(m==61){al=.05f;sp=0;float g=ss(.004f,.002f,len(sub(sub(v3(ax,q.y,q.z),v3(.1150f,wmouth(.285f)+.010f,-.208f)),v3(.0045f,.0045f,-.0030f))));extra=g*1.4f;Cg=.86f;Cb=.45f;}
   else{float nz=fbm(mul(q,26),4);float bel=ss(1.62f,1.18f,an+.9f*(nz-.5f))*ss(.80f,.5f,u);float arm=ax>.12f&&u<.62f?1:0;al=mixf(.30f,.95f,fmaxf(bel,arm*.75f*ss(.42f,.6f,nz+(q.y<-.08f)*.15f)));float gro=ss(1.38f,1.20f,an)*ss(.015f,.06f,u)*ss(.60f,.46f,u);if(!arm)al*=1-.72f*gro*powf(1-fabsf(sinf(an*21)),3);
     float sca=ss(.82f,.90f,vn(v3(q.x*30,q.y*160,q.z*40)));al+=.16f*sca*(al<.4f);float ba=vn(mul(q,240));float pt=ss(.60f,.72f,fbm(mul(q,15),3))*(u<.35f||arm);if(pt>0&&ba>.62f)al=mixf(al,.85f,pt);
     float ca=0;{V z=v3(p.x*.42f+P[NOW]*.12f,p.y*.2f,p.z*.42f);float w1=fabsf(vn(z)-.5f),w2=fabsf(vn(add(mul(z,1.9f),v3(4,P[NOW]*.2f,1)))-.5f);ca=powf(1-fminf(1,3.2f*w1),7)+.7f*powf(1-fminf(1,3.2f*w2),7);}T+=P[MOONL]*.50f*ca*cl(n.y,0,1);if(fabsf(q.y-wmouth(u))<.0022f&&u<.28f&&ax>.012f)al*=.15f;
     a1=an*P[WS_]*.030f;a2=u*P[WS_]*.25f;sp*=.9f;}
  }else switch(m){
   case 1:{float u=WS?p.z:p.x;float d1=sinf(u*15.3f)*.5f+.5f;float gx=fmodf(u+30,.41f)-.205f,gy=fmodf(p.y+30+(fmodf(floorf((u+30)/.41f),2)>0?.205f:0),.41f)-.205f;float rr=hypotf(gx,gy*.72f),an=atan2f(gy,gx);float dm=ss(.018f,.006f,fabsf(rr-.085f-.030f*cosf(6*an)))+ss(.012f,.004f,fabsf(rr-.030f));al=p.y>.95f?(.86f+.14f*d1)*(1-.42f*cl(dm,0,1)):.72f;if(P[ROOF]>0&&(fabsf(n.y)>.35f))al=.95f;if(P[ROOF]>0&&(p.z>3.06f||fabsf(p.x)>3.52f)){float u2=WS?p.z:p.x;int ro=(int)floorf(p.y/.085f+60);float bx=(u2+40)/.24f+.5f*(ro&1);float fx=bx-floorf(bx),fy=p.y/.085f+60-ro;al=.30f+.26f*hs(ro*37+(int)floorf(bx)*11);if(fx<.05f||fy<.10f)al=.10f;al*=.7f+.6f*fbm(v3(p.x*2,p.y*2,p.z*2),3);}a1=p.y;a2=u;break;}
   case 2:al=.95f;a1=fabsf(n.y)>.6f?p.z+p.x:p.y+p.x*.15f;break;
   case 3:{V sk=add(p,mul(r,8));T=.10f+.16f*ss(.4f,.62f,fbm(v3(sk.x*.35f,sk.y*.6f,P[NOW]*.05f),4))+.35f*P[MOONL];al=1;ao=1;break;}
   case 4:al=.55f;a1=p.x*2.2f+.05f*p.y;a2=p.y;break;
   case 5:al=.50f+.12f*sinf(p.y*60+6*fbm(v3(p.x*5,p.y*1.5f,p.z*5),3));a1=p.y*.6f+.05f*sinf(p.x*20);break;
   case 6:al=.60f;a1=p.y+p.x*.3f;break;
   case 8:al=1.05f;sp*=2;a1=(p.y+p.z+p.x*.4f)*1.2f;a2=p.x-p.y;break;
   case 9:al=1.05f;extra=.55f*P[LAMP];Cg=.95f;Cb=.82f;a1=atan2f(p.x+1.25f,p.z-1.75f)*.3f;a2=p.y;break;
   case 10:{float gx=p.x+.70f,gy=p.y-1.68f,rr=hypotf(gx,gy),an=atan2f(gx,gy);al=1.2f;T+=.10f;float t=fmodf(an/6.28318f*12+12.5f,1)-.5f;if(fabsf(rr-.140f)<.018f&&fabsf(t)<.10f)al=.05f;if(fabsf(rr-.165f)<.003f)al=.1f;float hb=P[NOW]*.02f+1.2f*P[AGE]*9,ha=hb/12+2;if(seg(gx,gy,0,0,.075f*sinf(ha),.075f*cosf(ha))<.006f||seg(gx,gy,0,0,.12f*sinf(hb),.12f*cosf(hb))<.004f)al=.02f;break;}
   case 11:al=.80f;a1=p.x+p.y;a2=p.x-p.y;break;
   case 12:{static const float F[7][4]={{-2.55f,2.12f,.20f,.27f},{-2.02f,2.26f,.15f,.19f},{-1.98f,1.70f,.19f,.15f},{-2.60f,1.52f,.15f,.12f},{-1.45f,2.05f,.17f,.23f},{2.18f,2.10f,.24f,.31f},{2.78f,2.02f,.16f,.21f}};int b=0;float bd=9;for(int a=0;a<7;a++){float d=hypotf(p.x-F[a][0],p.y-F[a][1]);if(d<bd){bd=d;b=a;}}float k=F[b][3];float gx=(p.x-F[b][0])/k,gy=(p.y-F[b][1])/k;float A=fminf(hypotf(gx+.18f,gy-.28f)-.165f,hypotf((gx+.20f)*.90f,(gy+.60f)*.60f)-.42f),D=fminf(hypotf(gx-.22f,gy+.10f)-.120f,hypotf((gx-.24f)*1.15f,(gy+.72f)*.72f)-.30f);al=.95f;T+=.05f;if(A<0)al=.22f;if(D<0){al=1.3f;Cg=.78f;Cb=.2f;}if(fabsf(D)<.02f||fabsf(A)<.02f)al=.1f;a1=p.y;a2=p.x;break;}
   case 13:{V k=dp;al=.78f;a1=k.y+.06f*sinf(k.x*22)*cosf(k.y*22)+.3f*k.z;a2=k.x+k.z*.6f;float bt=cosf(k.x*22)*cosf(k.y*22);if(bt>.96f&&k.z>.2f)al=.10f;float pt=fbm(v3(k.x*9,k.y*9,k.z*9),3);al*=.85f+.5f*(pt-.4f);break;}
   case 14:{float w=.145f;int b=(int)floorf((p.x+40)/w);float gx=(p.x+40)/w-b;float zz=p.z+hs(b*7)*2.f;float g2=fmodf(zz+40,1.5f);float gr=fbm(v3(p.x*16+b*9,3,p.z*1.1f),4);al=.58f+.28f*hs(b*13+(int)floorf((zz+40)/1.5f))+.35f*(gr-.45f);if(gx<.035f||gx>.965f||g2<.008f)al*=.15f;sp*=1.5f;a1=p.x+.012f*sinf(p.z*4+b);a2=p.z;break;}
   case 15:{float gx=p.x,gz=(p.z-.35f)*1.15f,rr=hypotf(gx,gz),an=atan2f(gz,gx);al=.62f+.25f*sinf(rr*16);float pt=ss(.05f,.02f,fabsf(rr-1.05f-.12f*cosf(12*an)))+ss(.04f,.015f,fabsf(rr-.55f-.10f*cosf(8*an)))+ss(.03f,.012f,fabsf(rr-1.50f))+ss(.05f,.02f,fabsf(rr-1.30f))*(sinf(an*40)>0);al*=1-.62f*cl(pt,0,1);a1=rr;a2=an*.7f;break;}
   case 16:al=.30f;a1=p.x;a2=p.z;break;
   case 17:al=.55f;a1=p.x+p.y;a2=p.z;break;case 18:al=.85f;break;
   case 30:{V z=rx(sub(p,v3(P[PPX],P[PPY],P[PPZ])),P[PPT]);float ye;float kk=childwhale(-z.x/.112f,-z.z/.100f-.10f,&ye);al=1.1f;T+=.14f;ink2=.9f*kk*(n.y>-.2f);if(ye>.2f){Cg=.76f;Cb=.12f;T+=.4f;}soft=1;break;}
   case 32:al=.50f;a1=p.y*.7f+p.x*.4f;a2=p.z;break;case 33:al=1.0f;soft=1;a1=p.y;sp*=2;if(fabsf(p.y-.20f)<.008f||fabsf(p.y-.225f)<.004f)al=.3f;break;case 34:al=.52f;a1=p.y+p.x*.5f;soft=1;break;
   case 35:{al=.88f;soft=1;int id=(int)floorf(p.x*3.1f+40);if(hs(id*5)>.62f){Cg=.78f;Cb=.2f;}break;}
   case 36:al=mixf(.42f,.62f,P[AGE]);a1=p.y+p.x*.3f;a2=p.z;break;case 37:al=.12f;sp*=4;break;case 38:{int id=(int)floorf((p.y-.576f)/.030f);al=.25f+.5f*hs(id*7+4);a1=p.y;break;}case 39:al=.05f;sp*=5;break;
   case 31:{int bi=(int)floorf((p.x+40)/.052f),sh=(int)floorf((p.y+9.92f)/.40f);al=.18f+.65f*hs(bi*13+sh*57);float yy=fmodf(p.y+9.92f,.40f);if(fabsf(yy-.05f)<.006f||fabsf(yy-.20f)<.005f)al=.9f;a1=p.y*.6f;a2=p.x;break;}
   case 70:al=.42f;a1=p.y*.8f;a2=atan2f(p.x,-p.z)*2.f;{float g=atan2f(p.x,-p.z)*hypotf(p.x,p.z);al*=.75f+.5f*ss(.2f,.9f,fabsf(sinf(g*4)));}break;
   case 71:{float a=atan2f(p.x,-p.z);int id=(int)floorf(a*37)+(int)floorf(p.y/1.42f)*53;al=.22f+.40f*hs(id);a1=p.y*.7f;a2=a*3;break;}
   case 72:al=1.05f;soft=1;a1=p.y;a2=p.x;break;case 73:al=.16f;a1=p.y;a2=p.x;break;
   case 80:al=.32f;a1=p.x*.4f+p.y*.6f;a2=p.z+p.y;break;
   case 81:{al=.34f;sp*=2;a1=p.y*.6f;a2=p.x*.3f+p.z;V q=v3(p.x-P[TRX],p.y,0);if(fabsf(q.y-.72f)<.012f||fabsf(q.y-.40f)<.012f)al=.9f;break;}
   case 82:{float u=p.x-P[TRX];int w=(int)floorf((u+45)/1.18f);extra=.95f+.25f*hs(w*7);T=.1f;Cg=.93f;Cb=.74f;al=1;soft=1;float gu=(u+45)/1.18f-w-.5f;float hd=hypotf(gu*1.18f-.10f*(hs(w)-.5f),p.y-1.62f),bd=hypotf((gu*1.18f-.10f*(hs(w)-.5f))*.62f,p.y-1.20f);if(hs(w*13+2)>.35f&&(hd<.13f||bd<.24f))extra*=.16f;if(fabsf(p.y-2.20f)<.05f)extra*=.5f;a1=p.y;break;}
   case 83:extra=2.2f;Cg=.95f;Cb=.75f;al=1;soft=1;break;
   default:al=.5f;}
  if(m==20&&0)sharp=0;(void)sharp;
  // the phone, twice, in his glasses
  float gls=0;if(P[PHONE]>0&&P[DHEAD]>.15f&&(m>=20&&m<=22)){V h0=dhead(sub(c,SEAT)),h1=dhead(dp);V dr=nrm(sub(h1,h0));for(int g=-1;g<2;g+=2){float t=(-.1135f-h0.z)/dr.z;V q=add(h0,mul(dr,t));float gx=q.x-g*.0345f,gy=q.y-.001f;if(t>0&&t<len(sub(h1,h0))+.004f&&hypotf(gx,gy)<.0245f&&dr.z>0){gls=.10f;float a=gx*.95f+gy*.12f,b=gy-gx*.12f;if(fabsf(a+.002f)<.0095f&&fabsf(b+.004f)<.0150f)gls=.95f-.25f*(fmodf(b+1,.008f)<.003f);}}}
  float t2=T*al*(.30f+.70f*ao)+sp*.5f+extra;float tn=1-expf(-t2*1.55f);float cold=Tb/(T+1e-4f);
  float sil=ss(.24f,.07f,fc)*(m!=14&&m!=15&&m!=16&&m!=3&&m!=47);float k1=pen(a1,foot*1.05f*(m>=60&&m<70?.03f*3.2f*1.f:1),tn*1.22f+(soft?.16f:.02f),5.6f),k2=pen(a2*.9f+a1*.25f,foot*1.2f*(m>=60&&m<70?.25f:1),tn*2.3f+(soft?.25f:.05f),6.8f);
  float ink=1-(1-k1*(soft?.55f:1))*(1-k2*(soft?.5f:1));ink=fmaxf(ink,sil*.9f);ink=fmaxf(ink,ink2);float wash=.06f+.92f*tn;float val=mixf((1-ink)*(.50f+.50f*tn)*cl(tn*3.2f+.10f,0,1),wash,soft?.68f:.58f);val*=1-ink2*.86f;val=cl(val,0,1);
  float R=val*Cr,G=val*Cg,Bb=val*Cb;float cc=cl(cold*1.05f,0,1)*.62f;R=mixf(R,val*.66f*(.5f+.5f*Cr),cc);G=mixf(G,val*.93f*(.4f+.6f*Cg),cc);Bb=mixf(Bb,val*1.20f*(.35f+.65f*fminf(1,Cb)),cc);
  if(gls>0){R=mixf(R,.72f,gls);G=mixf(G,.93f,gls);Bb=mixf(Bb,1.0f,gls);}
  if(s>14&&(P[TRAIN]>0||P[THEA]>0)){float h=(1-expf(-(s-14)*(P[TRAIN]>0?.016f:.018f)))*(m==82?.35f:1);float hz=P[TRAIN]>0?.30f:.055f;R=mixf(R,hz,h);G=mixf(G,hz,h);Bb=mixf(Bb,hz*1.02f,h);}
  o[i*4]=(unsigned char)(cl(R,0,1)*244+8);o[i*4+1]=(unsigned char)(cl(G,0,1)*244+8);o[i*4+2]=(unsigned char)(cl(Bb,0,1)*244+9);}free(SM);}
