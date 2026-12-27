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
// ---- parameters
enum{SPIN,DX,DZ,SWAY,ASH,WINDX,FACE,NOW,FALL,LAMP,HER,ROOM,LIFT,ARMA,ARMB,FLARE,MOON,EMPTY,GRAMO,NP};
static float P[32]; 
static V J[10]; static float cS,sS; // her joints
static void pose(void){float a=P[ARMA],b=P[ARMB],w=P[SWAY];cS=cosf(P[SPIN]);sS=sinf(P[SPIN]);
 // left arm: up and curved over her head; right arm: held out, palm down, to somebody who is not there
 J[0]=v3(-.155f,1.405f,0);J[1]=v3(-.30f-.06f*a,1.42f+.20f*a,.03f);J[2]=v3(-.30f+.10f*a-.12f*(1-a),1.36f+.50f*a,.08f+.05f*(1-a));
 J[3]=v3(.155f,1.405f,0);J[4]=v3(.36f,1.33f+.10f*b,.05f);J[5]=v3(.575f,1.34f+.20f*b,.12f);(void)w;}
C V her(V p){p.x-=P[DX];p.z-=P[DZ];p.y-=P[LIFT];float k=ss(.2f,1.7f,p.y);p.x-=P[SWAY]*k*k*.16f;return v3(p.x*cS-p.z*sS,p.y,p.x*sS+p.z*cS);}
C float hem(float th,float y){float t=P[NOW];float k=cl((1.03f-y)/1.03f,0,1);float R=.108f+.10f*k+(.30f+.24f*P[FLARE])*powf(k,1.35f);float tw=th+k*k*1.05f*P[FLARE];
 R*=1+(.045f+.075f*k)*sinf(11*tw+1.3f*sinf(2*tw+t*.8f)+k*2.2f)*ss(.02f,.35f,k)+.050f*k*sinf(3*tw-t*2.1f)+.018f*k*sinf(29*tw+3*k);return R;}
C float woman(V w,int*m){V p=her(w);float bd=hypotf(p.x,p.z);float bb=fmaxf(bd-.95f,fmaxf(p.y-2.1f,-p.y-.1f));if(bb>.25f){*m=20;return bb;}
 float th=atan2f(p.z,p.x),d;float R=hem(th,p.y),lift=.035f+.030f*sinf(3*th-P[NOW]*2.1f)+.012f*sinf(11*th);
 float sk=(bd-R)*.52f;sk=fmaxf(sk,fmaxf(p.y-1.05f,lift-p.y));float in=(R-.012f-bd);sk=fmaxf(sk,p.y<.12f?-(-in)*.0f+sk:sk);d=sk;int id=20;
 // bodice, waist, bust, shoulders
 float to=ell(sub(p,v3(0,1.10f,0)),.112f,.17f,.088f);to=smin(to,ell(sub(p,v3(0,1.275f,.006f)),.135f,.13f,.100f),.06f);to=smin(to,ell(sub(p,v3(-.058f,1.262f,-.070f)),.062f,.062f,.055f),.035f);to=smin(to,ell(sub(p,v3(.058f,1.262f,-.070f)),.062f,.062f,.055f),.035f);d=smin(d,to,.035f);
 float sh=caps(p,J[0],J[3],.046f,.046f);sh=smin(sh,ell(sub(p,v3(0,1.375f,.008f)),.125f,.060f,.062f),.05f);float sk2=sh;
 sk2=smin(sk2,caps(p,v3(0,1.40f,.012f),v3(0,1.525f,-.004f),.043f,.038f),.035f);
 for(int s=0;s<2;s++){V a=J[s*3],b=J[s*3+1],c=J[s*3+2];sk2=smin(sk2,caps(p,a,b,.041f,.032f),.02f);sk2=smin(sk2,caps(p,b,c,.032f,.020f),.012f);V dr=nrm(sub(c,b));V up=s?v3(0,-.35f,-.2f):v3(.5f,.3f,-.1f);dr=nrm(add(dr,mul(up,.45f)));V pm=add(c,mul(dr,.055f));sk2=smin(sk2,caps(p,c,pm,.020f,.024f),.012f);V sd=nrm(v3(-dr.z*.3f,.25f*(s?1:-1),1));for(int f=0;f<4;f++){V q0=add(pm,mul(sd,(f-1.5f)*.0125f));V q1=add(q0,mul(dr,.040f));V q2=add(q1,mul(nrm(add(dr,mul(up,.55f+.12f*f))),.036f));sk2=smin(sk2,fminf(caps(p,q0,q1,.0085f,.0075f),caps(p,q1,q2,.0075f,.0055f)),.006f);}V t1=add(c,mul(sd,-.022f));sk2=smin(sk2,caps(p,t1,add(add(t1,mul(dr,.045f)),mul(sd,-.02f)),.009f,.006f),.008f);}
 if(sk2<d){d=smin(sk2,d,.006f);if(sk2<to&&p.y>1.0f)id=21;}
 // head, slightly lowered, and a real 1930s set of hair
 V h=sub(p,v3(0,1.615f,-.012f));h=rx(h,-.10f);h=rz(h,.10f*sinf(P[NOW]*.9f));float hd=ell(h,.0800f,.108f,.093f);hd=smin(hd,ell(sub(h,v3(0,-.058f,-.022f)),.050f,.055f,.060f),.04f);hd=smin(hd,ell(sub(h,v3(0,-.012f,-.092f)),.0095f,.024f,.013f),.018f);if(hd<d){d=hd;id=22;}
 V g=sub(h,v3(0,.028f,.022f));float wv=.0045f*sinf(h.y*95+5*sinf(h.x*22)+h.z*30)+.003f*sinf(atan2f(h.x,h.y)*22);float ha=ell(g,.094f,.112f,.099f)+wv;ha=fmaxf(ha,-(h.z+.030f+.35f*fmaxf(0,-(h.y-.052f))+.55f*fmaxf(0,(h.y-.075f))*-1.f));float bun=len(sub(h,v3(0,-.020f,.118f)))-.052f+.0035f*sinf(26*atan2f(h.x,h.y+.02f)+60*hypotf(h.x,h.y+.02f));ha=smin(ha,bun,.014f);for(int s=-1;s<2;s+=2)ha=smin(ha,caps(h,v3(s*.079f,.01f,-.015f),v3(s*.073f,-.060f,-.022f),.012f,.004f)+.002f*sinf(h.y*160),.01f);if(ha<d){d=ha;id=23;}
 for(int s=-1;s<2;s+=2){float e=len(sub(h,v3(s*.083f,-.047f,.002f)))-.0075f;if(e<d){d=e;id=24;}}
 float pr=fabsf(hypotf(p.x*1.0f,(p.z+.005f)*1.1f)-.062f-.35f*(1.455f-p.y));pr=hypotf(pr,p.y-1.445f+.35f*fmaxf(0,-p.z))-.0050f;pr+=.0022f*(.5f+.5f*sinf(th*70));if(pr<d){d=pr;id=24;}
 // the wind takes her from the fingers inward
 if(P[ASH]>0){float e=P[ASH]*1.55f-.12f;float q=fbm(add(mul(w,7),v3(0,0,3)),4)*.62f+.30f*cl((P[DX]+.75f-w.x)/1.5f,0,1)*(P[WINDX]>0?1:-1)+.15f;q+=.18f*vn(mul(w,38));float cut=(e-q)*.10f;d=fmaxf(d,cut);}
 *m=id;return d*.80f;}
// ---- the furniture of a happy evening
static __thread V LP;static __thread int WS; // where a falling wall used to be
static V SEAT={-1.62f,0,.55f};
C float chair(V p){p=sub(p,SEAT);p=ry(p,-.62f);if(len(sub(p,v3(0,.6f,0)))>1.15f)return len(sub(p,v3(0,.6f,0)))-1.0f;float tuft=.010f*(cosf(p.x*22)*cosf(p.y*22));float d=box(sub(p,v3(0,.24f,-.02f)),.36f,.13f,.36f,.05f);d=smin(d,box(sub(p,v3(0,.42f,-.06f)),.30f,.075f,.32f,.06f),.02f);V b=rx(sub(p,v3(0,.42f,.36f)),.16f);float hh=.42f+.10f*cosf(b.x*3.6f);d=smin(d,box(sub(b,v3(0,hh*.9f,0)),.36f,hh,.085f,.07f)-tuft*(b.z<0),.03f);
 for(int s=-1;s<2;s+=2){d=smin(d,box(sub(p,v3(s*.385f,.38f,-.02f)),.065f,.24f,.36f,.05f),.02f);V r=sub(p,v3(s*.395f,.63f,-.02f));d=smin(d,fmaxf(hypotf(r.x,r.y)-.085f,fabsf(r.z)-.38f)-.004f*sinf(r.z*60),.02f);V w=rx(sub(p,v3(s*.33f,.93f,.24f)),.16f);d=smin(d,box(w,.055f,.22f,.16f,.05f),.03f);for(int z=-1;z<2;z+=2)d=fminf(d,caps(p,v3(s*.32f,.12f,z*.31f),v3(s*.34f,0,z*.33f),.032f,.016f));}return d*.85f;}
C float gramo(V p,int*m){p=sub(p,v3(2.35f,0,1.75f));if(hypotf(p.x,p.z)>.95f)return hypotf(p.x,p.z)-.85f;float d=box(sub(p,v3(0,.72f,0)),.40f,.022f,.32f,.008f);d=fminf(d,box(sub(p,v3(0,.655f,0)),.36f,.05f,.28f,.004f));for(int s=-1;s<2;s+=2)for(int z=-1;z<2;z+=2){float y=p.y;d=fminf(d,hypotf(p.x-s*.33f,p.z-z*.25f)-.024f-.010f*sinf(y*34)*ss(.05f,.12f,y)*ss(.62f,.5f,y)>0?fmaxf(hypotf(p.x-s*.33f,p.z-z*.25f)-.024f-.010f*sinf(y*34)*ss(.05f,.12f,y)*ss(.62f,.5f,y),p.y-.66f):fmaxf(-.001f,p.y-.66f));}
 *m=5;float b=box(sub(p,v3(0,.835f,0)),.235f,.095f,.215f,.008f);b=fminf(b,box(sub(p,v3(0,.755f,0)),.26f,.018f,.24f,.006f));if(b<d){d=b;*m=6;}V r=sub(p,v3(-.02f,.945f,-.02f));float dk=cyl(r,.175f,.007f);if(dk<d){d=dk;*m=7;}
 V h0=sub(p,v3(.08f,.98f,.13f)),ax=nrm(v3(-.62f,.62f,-.50f)),sx=nrm(v3(.63f,0,-.78f)),ux=v3(ax.y*sx.z-ax.z*sx.y,ax.z*sx.x-ax.x*sx.z,ax.x*sx.y-ax.y*sx.x);V hn=v3(dot(h0,sx),dot(h0,ux),-dot(h0,ax));float L=cl(-hn.z,0,.66f)/.66f;float th=atan2f(hn.y,hn.x);float R=.024f+.05f*L+.24f*powf(L,3.0f);R*=1+.05f*L*L*fabsf(sinf(th*4.5f));float q=fabsf(hypotf(hn.x,hn.y)-R)-.006f;q=fmaxf(q,fmaxf(-hn.z-.66f,hn.z));q*=.6f;q=fminf(q,caps(p,v3(.08f,.98f,.13f),v3(-.02f,.975f,-.05f),.018f,.012f));if(q<d){d=q;*m=8;}return d*.9f;}
C float lampd(V p,int*m){p=sub(p,v3(-2.75f,0,1.95f));if(hypotf(p.x,p.z)>.6f)return hypotf(p.x,p.z)-.5f;float d=cyl(sub(p,v3(0,.02f,0)),.16f,.02f)-.01f;d=fminf(d,fmaxf(hypotf(p.x,p.z)-.014f-.012f*ss(.03f,0,fabsf(fmodf(p.y+.2f,.5f)-.25f)),p.y-1.62f));*m=6;float R=.30f-.34f*(p.y-1.42f)-.05f*sinf((p.y-1.42f)*9);float s=fabsf(hypotf(p.x,p.z)*(1+.012f*sinf(atan2f(p.x,p.z)*24))-R)-.004f;s=fmaxf(s,fabsf(p.y-1.62f)-.20f);float fr=fmaxf(fabsf(hypotf(p.x,p.z)-.367f)-.004f,fabsf(p.y-1.39f)-.035f-.008f*sinf(atan2f(p.x,p.z)*50));s=fminf(s,fr);if(s<d){d=s;*m=9;}return d*.85f;}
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
C float map(V p,int*m,int lit){float d=1e9f;int k=0,q;float e;V lp=p;int ws=0;
 if(P[HER]>0&&!lit){e=woman(p,&q);if(e<d){d=e;k=q;}}
 if(P[ROOM]>0){
  if(P[EMPTY]<.5f||1){e=chair(p);if(e<d){d=e;k=13;}}
  e=gramo(p,&q);if(e<d){d=e;k=q;} e=lampd(p,&q);if(e<d){d=e;k=q;}
  float a=P[FALL];
  // the walls go down like cards, all of them outward
  V b=p;if(a>0){float w=a*a*1.5708f;b=add(rx(sub(p,v3(0,0,3)),w),v3(0,0,3));}e=wallback(b,&q);{int q2;float e2=clockd(b,&q2);if(e2<e){e=e2;q=q2;}}e=fmaxf(e,fabsf(b.x)-3.5f);e=fmaxf(e,b.y-3.2f);e=fmaxf(e,b.z-3.25f);if(e<d){d=e;k=q;lp=b;}
  for(int s=-1;s<2;s+=2){b=p;if(a>0){float w=cl(a*1.12f-.08f*(s+1),0,1);w=w*w*1.5708f*s;V c=sub(p,v3(s*3.45f,0,0));c=rz(c,w);b=add(c,v3(s*3.45f,0,0));}e=wallside(b,s,&q);e=fmaxf(e,fmaxf(b.y-3.2f,fabsf(b.z-.2f)-3.0f));e=fmaxf(e,s*b.x-3.6f);if(e<d){d=e;k=q;lp=b;ws=1;}}
  e=box(sub(p,v3(0,-.06f,.1f)),3.5f,.06f,3.1f,.01f);if(e<d){d=e;k=14;}float r=hypotf(p.x-.35f,(p.z-.7f)*1.25f);e=fmaxf(r-1.75f,p.y-.014f-.003f*sinf(r*40));e*=.8f;if(e<d){d=e;k=15;}
  if(a<.02f){e=3.2f-p.y;if(e<d){d=e;k=16;}}
 }*m=k;LP=lp;WS=ws;return d;}
// ---- pen
C float line(float c,float w,float aa){float f=c-floorf(c);f=fabsf(f-.5f)*2;return ss(w+aa,w-aa,f);} // ink where near 0
C float pen(float c,float foot,float tone,float per){float L=log2f(1/(per*foot));float l0=floorf(L),w=L-l0;float f=exp2f(l0);float dk=cl(1.02f-tone,0,1);float wd=dk*1.05f-.04f;if(wd<=0)return 0;float a=line(c*f,wd,.42f/per*1.6f),b=line(c*f*2,wd,.42f/per*2.6f);return mixf(a,b,ss(.25f,.75f,w));}
C float seg(float x,float y,float ax,float ay,float bx,float by){float px=x-ax,py=y-ay,dx=bx-ax,dy=by-ay;float h=cl((px*dx+py*dy)/(dx*dx+dy*dy),0,1);return hypotf(px-dx*h,py-dy*h);}
C float arcq(float x,float y,float x0,float y0,float x1,float y1,float x2,float y2){float d=9;float a=x0,b=y0;for(int i=1;i<=10;i++){float t=i/10.f;float u=1-t;float X=u*u*x0+2*u*t*x1+t*t*x2,Y=u*u*y0+2*u*t*y1+t*t*y2;d=fminf(d,seg(x,y,a,b,X,Y));a=X;b=Y;}return d;}
// her face, drawn in twelve lines, only when he can finally remember it
C float facelines(V h){if(h.z>.0f)return 0;float x=fabsf(h.x),y=h.y,k=0,w;
 #define LN(D,W) {w=(W);k=fmaxf(k,ss(w*1.35f,w*.65f,D));}
 LN(arcq(x,y,.016f,.0005f,.033f,.0130f,.0520f,-.0010f),.0021f); LN(arcq(x,y,.046f,.0045f,.055f,.0035f,.0600f,.0085f),.0014f); LN(arcq(x,y,.030f,.0085f,.036f,.0100f,.0390f,.0160f),.0010f); LN(arcq(x,y,.041f,.0070f,.047f,.0090f,.0500f,.0145f),.0010f);
 LN(arcq(x,y,.014f,.0270f,.034f,.0410f,.0580f,.0245f),.0018f); LN(arcq(h.x,y,-.0085f,-.0330f,0,-.0400f,.0085f,-.0330f),.0012f);
 LN(arcq(h.x,y,-.0270f,-.0545f,0,-.0720f,.0270f,-.0545f),.0019f); LN(arcq(x,y,.0f,-.0525f,.010f,-.0475f,.0265f,-.0548f),.0012f); LN(arcq(h.x,y,-.012f,-.0705f,0,-.0755f,.012f,-.0705f),.0011f); LN(arcq(x,y,.0285f,-.0510f,.0325f,-.0550f,.0305f,-.0600f),.0010f);
 return k;}
void setp(const float*q){memcpy(P,q,sizeof(P));pose();}
// out: rgb is ink tone, a is coverage; mask marks her. depth is distance along the ray.
void render(int W,int H,const float*cam,const float*B,float foc,float per,unsigned char*o,unsigned char*mask,float*dep){
 V c=v3(cam[0],cam[1],cam[2]),X=v3(B[0],B[1],B[2]),U=v3(B[3],B[4],B[5]),F=v3(B[6],B[7],B[8]);float px=1/foc;V LH=v3(P[DX],1.15f+P[LIFT],P[DZ]),LA=v3(-2.75f,1.55f,1.95f),MO=nrm(v3(.30f,.62f,.85f));
 #pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){size_t i=(size_t)y*W+x;V r=nrm(add(F,add(mul(X,(x+.5f-W*.5f)*px),mul(U,-(y+.5f-H*.5f)*px))));float s=.05f;int m=0;int hit=0;for(int k=0;k<210;k++){float d=map(add(c,mul(r,s)),&m,0);if(d<.00055f*s+.0002f){hit=1;break;}s+=d*.92f;if(s>42)break;}
  o[i*4+3]=0;mask[i]=0;dep[i]=99;if(!hit){o[i*4]=o[i*4+1]=o[i*4+2]=0;continue;}
  V p=add(c,mul(r,s));float e=fmaxf(.0009f*s,.0008f);int mm;V n;{float a=map(add(p,v3(e,-e,-e)),&mm,0),b=map(add(p,v3(-e,-e,e)),&mm,0),g=map(add(p,v3(-e,e,-e)),&mm,0),h=map(add(p,v3(e,e,e)),&mm,0);n=nrm(v3(a-b-g+h,-a-b+g+h,-a+b-g+h));}
  float foot=s*px,fc=cl(-dot(n,r),0,1);float ao=1;for(int k=1;k<5;k++){float h=.045f*k*k*.6f;ao-=(h-map(add(p,mul(n,h)),&mm,m>=20?0:1))*(.62f/(k*k*.35f+.8f))/h*.30f;}ao=cl(ao,0,1);
  float T,ink=0;dep[i]=s;o[i*4+3]=255;
  if(m>=20){mask[i]=255;V q=her(p);float th=atan2f(q.z,q.x);T=.90f+.13f*n.y-.05f*(1-fc)+.05f*dot(n,nrm(v3(-.4f,.3f,-.8f)));T-=(1-ao)*.34f;
   if(m==20){float k=cl((1.03f-q.y)/1.03f,0,1);float tw=th+k*k*1.05f*P[FLARE];float fo=11*tw+1.3f*sinf(2*tw+P[NOW]*.8f)+k*2.2f;float g=(q.y<1.04f)?ss(-.35f,-1.f,sinf(fo))*ss(.05f,.35f,k):0;T-=.20f*g;ink=.55f*pen(tw*3.2f,foot/fmaxf(.1f,hypotf(q.x,q.z))*3.2f,T-.02f,6.5f)*ss(.02f,.2f,k);
     float lace=ss(.17f,.15f,q.y)*(.5f+.5f*sinf(th*66)*sinf(q.y*150));lace=fmaxf(lace,ss(.012f,.006f,fabsf(q.y-.175f)));lace=fmaxf(lace,ss(.010f,.005f,fabsf(q.y-1.035f)));float bod=ss(1.05f,1.07f,q.y)*ss(1.40f,1.36f,q.y);lace=fmaxf(lace,bod*.55f*ss(.45f,.75f,sinf(q.x*150+sinf(q.y*70))*sinf(q.y*130)));float pet=0;for(int a=0;a<2;a++){float u=th*4.5f+a*1.57f,vv=(q.y-.36f-.17f*a)*16;float rr=hypotf(sinf(u)*1.6f,vv);pet=fmaxf(pet,ss(.10f,.03f,fabsf(rr-.55f-.22f*cosf(5*atan2f(vv,sinf(u)*1.6f)))));}lace=fmaxf(lace,.55f*pet*(q.y<.75f));ink=fmaxf(ink,lace*.40f);}
   else if(m==21){ink=.30f*pen((q.y+q.x*.4f)*1.f,foot,T-.05f,5.5f);}
   else if(m==22){V h=sub(q,v3(0,1.615f,-.012f));h=rx(h,-.10f);h=rz(h,.10f*sinf(P[NOW]*.9f));T+=.05f;if(P[FACE]>0)ink=facelines(h)*P[FACE];}
   else if(m==23){V h=sub(q,v3(0,1.615f,-.012f));ink=.62f*pen(h.y*1.0f+.018f*sinf(h.x*40)+.2f*fabsf(h.x),foot,T-.18f,4.6f);}
   if(P[ASH]>0)T+=.06f;float sil=ss(.34f,.12f,fc);ink=fmaxf(ink,sil*.42f);T=cl(T,0,1.0f);float val=T*(1-ink*.62f);o[i*4]=(unsigned char)(255*cl(val*1.0f,0,1));o[i*4+1]=(unsigned char)(255*cl(val*.995f,0,1));o[i*4+2]=(unsigned char)(255*cl(val*.985f,0,1));continue;}
  // everything she does not touch is dark
  T=.085f*ao;V l=sub(LH,p);float dl=len(l);l=mul(l,1/dl);if(P[HER]>0){float nd=cl(dot(n,l)*.86f+.14f,0,1);float k=1,tt=.03f;for(int a=0;a<30&&tt<dl-.35f;a++){float h=map(add(p,add(mul(n,.004f),mul(l,tt))),&mm,1);k=fminf(k,7*h/tt+.02f);if(k<.03f)break;tt+=cl(h,.03f,.35f);}T+=P[HER]*2.7f*nd*cl(k,0,1)/(1+dl*dl*.62f);}
  if(P[LAMP]>0){V a=sub(LA,p);float da=len(a);a=mul(a,1/da);float nd=cl(dot(n,a)*.8f+.2f,0,1);float up=m==9?1.0f:nd*(fabsf(a.y)>.25f||da<.5f?1:.45f);T+=P[LAMP]*up*1.5f/(1+da*da*.8f)*(m==9?1.3f:1);}
  if(P[MOON]>0&&p.y<3.1f){V h=add(p,mul(MO,(3.0f-p.z)/MO.z));if(P[FALL]>0||(fabsf(h.x-.78f)<.60f&&fabsf(h.y-1.62f)<1.0f&&fabsf(h.x-.78f)>.02f)){float k=1,tt=.04f;for(int a=0;a<20;a++){float q=map(add(p,add(mul(n,.004f),mul(MO,tt))),&mm,1);k=fminf(k,10*q/tt);tt+=cl(q,.05f,.4f);if(k<.03f||tt>4||(p.z+MO.z*tt)>2.7f)break;}T+=P[MOON]*.42f*cl(dot(n,MO),0,1)*cl(k,0,1);}}
  float a1,a2,al=1;V q=p,pw=p;if(P[FALL]>0){map(p,&mm,0);if(mm==m){p=LP;T+=.16f*P[FALL]*(.5f+.5f*n.y)*ao;}}else WS=fabsf(n.x)>.7f;
  switch(m){
   case 1:{float u=WS?p.z:p.x;float d1=sinf(u*15.3f)*.5f+.5f;float gx=fmodf(u+30,.41f)-.205f,gy=fmodf(p.y+30+(fmodf(floorf((u+30)/.41f),2)>0?.205f:0),.41f)-.205f;float rr=hypotf(gx,gy*.72f),an=atan2f(gy,gx);float dm=ss(.018f,.006f,fabsf(rr-.085f-.030f*cosf(6*an)))+ss(.012f,.004f,fabsf(rr-.030f));dm+=ss(.008f,.003f,fabsf(gx+.05f*sinf(gy*15)))*(rr>.10f);al=p.y>.95f?(.86f+.14f*d1)*(1-.42f*cl(dm,0,1)):.72f;a1=p.y;a2=u;break;}
   case 2:al=.95f;a1=fabsf(n.y)>.6f?p.z+p.x:p.y+p.x*.15f;a2=p.x+p.z;break;
   case 3:{V sk=add(p,mul(r,8));T=.16f+.20f*ss(.4f,.62f,fbm(v3(sk.x*.35f,sk.y*.6f,P[NOW]*.05f),4));float mn=hypotf(p.x-1.05f,p.y-2.18f);T+=.9f*ss(.105f,.098f,mn)+.35f*expf(-mn*mn*30);a1=p.y+.05f*sinf(p.x*9);a2=p.x;ao=1;break;}
   case 4:al=.62f;a1=p.x*2.2f+.05f*p.y;a2=p.y;break;
   case 5:al=.50f+.12f*sinf(p.y*60+6*fbm(v3(p.x*5,p.y*1.5f,p.z*5),3));a1=p.y*.6f+.05f*sinf(p.x*20);a2=p.x+p.z;break;
   case 6:al=.60f;a1=p.y+p.x*.3f;a2=p.x+p.z;break;
   case 7:{float rr=hypotf(p.x-2.33f,p.z-1.73f);al=rr<.055f?.95f:.16f;float an=atan2f(p.z-1.73f,p.x-2.33f);T+=.5f*powf(fabsf(cosf(an-.6f)),18)*(rr>.06f);a1=rr*2;a2=an*.1f;break;}
   case 8:al=1.05f;T+=.55f*powf(cl(dot(n,nrm(sub(l,r))),0,1),22);a1=(p.y+p.z+p.x*.4f)*1.2f;a2=p.x-p.y;break;
   case 9:al=1.05f;a1=atan2f(p.x+2.75f,p.z-1.95f)*.3f;a2=p.y;break;
   case 10:{float gx=p.x+.70f,gy=p.y-1.68f,rr=hypotf(gx,gy),an=atan2f(gx,gy);al=1.2f;T+=.16f;float t=fmodf(an/6.28318f*12+12.5f,1)-.5f;if(fabsf(rr-.140f)<.018f&&fabsf(t)<.10f)al=.05f;if(fabsf(rr-.165f)<.003f)al=.1f;float ha=seg(gx,gy,0,0,.05f,.055f),hb=seg(gx,gy,0,0,-.03f,.115f);if(ha<.006f||hb<.004f)al=.02f;a1=rr;a2=an;break;}
   case 11:al=.80f;a1=p.x+p.y;a2=p.x-p.y;break;
   case 12:{ // photographs: two shapes leaning together, that is all a memory needs
     static const float F[7][4]={{-2.55f,2.12f,.20f,.27f},{-2.02f,2.26f,.15f,.19f},{-1.98f,1.70f,.19f,.15f},{-2.60f,1.52f,.15f,.12f},{-1.45f,2.05f,.17f,.23f},{2.18f,2.10f,.24f,.31f},{2.78f,2.02f,.16f,.21f}};int b=0;float bd=9;for(int a=0;a<7;a++){float d=hypotf(p.x-F[a][0],p.y-F[a][1]);if(d<bd){bd=d;b=a;}}float k=F[b][3];float gx=(p.x-F[b][0])/k,gy=(p.y-F[b][1])/k;float A=fminf(hypotf(gx+.20f,gy-.24f)-.155f,fmaxf(hypotf((gx+.24f)*.95f,(gy+.62f)*.62f)-.40f,-9)),D=fminf(hypotf(gx-.17f,gy-.12f)-.140f,hypotf((gx-.20f)*1.05f,(gy+.68f)*.66f)-.38f);al=.95f;T+=.10f;if(A<0)al=.22f;if(D<0)al=1.5f;if(fabsf(D)<.02f||fabsf(A)<.02f)al=.1f;a1=p.y;a2=p.x;break;}
   case 13:{V k=ry(sub(p,SEAT),-.62f);al=.52f;a1=k.y+.06f*sinf(k.x*22)*cosf(k.y*22)+.3f*k.z;a2=k.x+k.z*.6f;float bt=cosf(k.x*22)*cosf(k.y*22);if(bt>.96f&&k.z>.2f)al=.12f;break;}
   case 14:{float w=.145f;int b=(int)floorf((p.x+40)/w);float gx=(p.x+40)/w-b;float zz=p.z+hs(b*7)*2.f;float g2=fmodf(zz+40,1.5f);float gr=fbm(v3(p.x*16+b*9,3,p.z*1.1f),4);al=.60f+.30f*hs(b*13+(int)floorf((zz+40)/1.5f))+.35f*(gr-.45f);if(gx<.035f||gx>.965f||g2<.008f)al*=.15f;float sp=powf(cl(dot(nrm(sub(l,r)),v3(0,1,0)),0,1),40);T+=.35f*sp*P[HER]/(1+dl*.4f);a1=p.x*1.0f+.012f*sinf(p.z*4+b);a2=p.z;break;}
   case 15:{float gx=p.x-.35f,gz=(p.z-.7f)*1.25f,rr=hypotf(gx,gz),an=atan2f(gz,gx);al=.62f+.25f*sinf(rr*16);float pt=ss(.05f,.02f,fabsf(rr-1.05f-.12f*cosf(12*an)))+ss(.04f,.015f,fabsf(rr-.55f-.10f*cosf(8*an)))+ss(.03f,.012f,fabsf(rr-1.55f))+ss(.05f,.02f,fabsf(rr-1.32f))*(sinf(an*40)>0);al*=1-.62f*cl(pt,0,1);a1=rr;a2=an*.7f;break;}
   case 16:al=.26f;a1=p.x;a2=p.z;break;
   default:al=.55f;a1=p.x;a2=p.z;}
  T*=al;T*=.35f+.65f*ao;T=1-expf(-T*1.55f);float sil=ss(.20f,.06f,fc)*(m!=14&&m!=15&&m!=16&&m!=3);float k1=pen(a1,foot*1.05f,T*1.22f+.02f,5.4f),k2=pen(a2*.9f+a1*.25f,foot*1.2f,T*2.3f+.05f,6.6f);ink=1-(1-k1)*(1-k2);ink=fmaxf(ink,sil*.9f);float wash=.10f+.80f*T;float val=mixf((1-ink)*(.55f+.45f*T)*cl(T*3.2f+.12f,0,1),wash,.42f);val=cl(val,0,1);(void)q;(void)pw;
  o[i*4]=(unsigned char)(246*val+8);o[i*4+1]=(unsigned char)(242*val+8);o[i*4+2]=(unsigned char)(230*val+9);}}
