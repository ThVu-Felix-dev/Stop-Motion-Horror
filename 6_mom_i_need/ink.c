// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC ink.c -o libink.so -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define MAX(a,b) ((a)>(b)?(a):(b))
#define MIN(a,b) ((a)<(b)?(a):(b))
typedef struct{float x,y,z;}V; static inline V v(float x,float y,float z){V r={x,y,z};return r;}
static inline V ad(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V su(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);} static inline V mu(V a,float s){return v(a.x*s,a.y*s,a.z*s);}
static inline float dt(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline float ln(V a){return sqrtf(dt(a,a));} static inline V nm(V a){return mu(a,1/(ln(a)+1e-9f));} static inline V cr(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static inline float h3(int x,int y,int z){unsigned n=x*374761393u+y*668265263u+z*2147483647u*3u+z*1274126177u;n=(n^(n>>13))*1274126177u;return ((n^(n>>16))&0xffffff)/16777215.f;}
static float ns(V p){int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);float a=p.x-X,b=p.y-Y,c=p.z-Z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
#define H(i,j,k) h3(X+i,Y+j,Z+k)
 return (((H(0,0,0)*(1-a)+H(1,0,0)*a)*(1-b)+(H(0,1,0)*(1-a)+H(1,1,0)*a)*b)*(1-c)+((H(0,0,1)*(1-a)+H(1,0,1)*a)*(1-b)+(H(0,1,1)*(1-a)+H(1,1,1)*a)*b)*c);}
static float fb(V p,int o){float s=0,a=.5f;for(int i=0;i<o;i++){s+=a*ns(p);p=mu(p,2.03f);p.x+=7;p.y+=3;a*=.5f;}return s;}
// one piece: type(0 capsule 1 ellipsoid), a, b(or radii), r1, r2, k, mat, sub, inverse rotation 9, group, amp
typedef struct{int t,m,sub,g;V a,b;float r1,r2,k,amp,R[9];float len2;}PR; static PR*P;static int NP;static struct{V c;float r;int a,b;}G[256];static int NG;
void load(const float*d,int n){free(P);P=malloc(n*sizeof(PR));NP=n;NG=0;for(int i=0;i<n;i++,d+=24){PR*p=P+i;p->t=d[0];p->a=v(d[1],d[2],d[3]);p->b=v(d[4],d[5],d[6]);p->r1=d[7];p->r2=d[8];p->k=d[9];p->m=d[10];p->sub=d[11];memcpy(p->R,d+12,36);p->g=d[21];p->amp=d[22];V q=su(p->b,p->a);p->len2=dt(q,q)+1e-9f;
  if(!i||p->g!=P[i-1].g){G[NG].a=i;NG++;}G[NG-1].b=i+1;}
 for(int g=0;g<NG;g++){V lo=v(1e9,1e9,1e9),hi=v(-1e9,-1e9,-1e9);for(int i=G[g].a;i<G[g].b;i++){PR*p=P+i;if(p->sub)continue;float r=p->t?MAX(p->b.x,MAX(p->b.y,p->b.z)):MAX(p->r1,p->r2);V e[2]={p->a,p->t?p->a:p->b};for(int j=0;j<2;j++){lo.x=MIN(lo.x,e[j].x-r);lo.y=MIN(lo.y,e[j].y-r);lo.z=MIN(lo.z,e[j].z-r);hi.x=MAX(hi.x,e[j].x+r);hi.y=MAX(hi.y,e[j].y+r);hi.z=MAX(hi.z,e[j].z+r);}}G[g].c=mu(ad(lo,hi),.5f);G[g].r=ln(su(hi,lo))*.5f+.12f;}}
static inline V rt(const float*R,V p){return v(R[0]*p.x+R[1]*p.y+R[2]*p.z,R[3]*p.x+R[4]*p.y+R[5]*p.z,R[6]*p.x+R[7]*p.y+R[8]*p.z);}
static inline float pd(const PR*p,V q,float*h){if(p->t==0){V d=su(p->b,p->a),w=su(q,p->a);float t=cl(dt(w,d)/p->len2,0,1);*h=t;return ln(su(w,mu(d,t)))-(p->r1+(p->r2-p->r1)*t);}
 V w=rt(p->R,su(q,p->a));V e=v(w.x/p->b.x,w.y/p->b.y,w.z/p->b.z);float k0=ln(e);V f=v(e.x/p->b.x,e.y/p->b.y,e.z/p->b.z);float k1=ln(f);*h=0;return k0*(k0-1)/(k1+1e-6f);}
static float map(V q,int*who){float D=1e9f;int W=-1;for(int g=0;g<NG;g++){float b=ln(su(q,G[g].c))-G[g].r;if(b>MIN(D,1e8f))continue;if(b>.5f){if(b<D){D=b;W=-1;}continue;}float d=1e9f,near=1e9f;int w=-1;for(int i=G[g].a;i<G[g].b;i++){float h,e=pd(P+i,q,&h),k=P[i].k;if(P[i].sub){e=-e;float s=cl(.5f-.5f*(d-e)/k,0,1);d=d*(1-s)+e*s+k*s*(1-s);if(s>.6f)w=i;}else{if(e<near){near=e;w=i;}float s=cl(.5f+.5f*(d-e)/k,0,1);d=(d>1e8f)?e:d*(1-s)+e*s-k*s*(1-s);}}if(d<D){D=d;W=w;}}
 if(who)*who=W;return D;}
static float skin(V q,int w){if(w<0)return 0;float a=P[w].amp;if(a==0)return 0;float n=fb(mu(q,5),3)-.45f,c=fabsf(ns(mu(q,9))-.5f)*2;float g=0;if(P[w].t==0&&a>.015f){const PR*k=P+w;V ax=nm(su(k->b,k->a)),s=nm(cr(ax,fabsf(ax.y)<.8f?v(0,1,0):v(1,0,0))),b=cr(ax,s),z=su(q,k->a);float an=atan2f(dt(z,s),dt(z,b));g=.55f*(.5f-fabsf(sinf(an*3.5f+2*n+dt(z,ax)*1.3f)));}return a*(n*1.6f+g+(.35f-c)*.55f*(c<.35f)*2);}
static float dmap(V q,int*w){int W;float d=map(q,&W);if(w)*w=W;return d<.15f?d-skin(q,W):d;}
/* out: depth, nx ny nz, material, lit, ao, hatch param al, an, px py pz, prim, warm */
void trace(int WW,int HH,const float*c,const float*lamps,int nl,float*o){V ro=v(c[0],c[1],c[2]),r=v(c[3],c[4],c[5]),u=v(c[6],c[7],c[8]),f=v(c[9],c[10],c[11]);float F=c[12];
#pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<HH;y++)for(int x=0;x<WW;x++){float*q=o+(y*(long)WW+x)*14;memset(q,0,56);q[0]=1e9;q[4]=-1;q[12]=-1;V d=nm(ad(f,ad(mu(r,(x-c[14])/F),mu(u,-(y-c[15])/F))));float t=c[16];int w=-1,hit=0;float tg=d.y<-1e-4f?-ro.y/d.y:1e9f;for(int i=0;i<200&&t<60;i++){float e=dmap(ad(ro,mu(d,t)),&w);if(e<.0007f*t&&w>=0){hit=1;break;}t+=MAX(e*.72f,.0006f*t);}
  V p,n;if(hit&&t<tg){p=ad(ro,mu(d,t));float e=.0012f*t;n=nm(v(dmap(ad(p,v(e,0,0)),0)-dmap(su(p,v(e,0,0)),0),dmap(ad(p,v(0,e,0)),0)-dmap(su(p,v(0,e,0)),0),dmap(ad(p,v(0,0,e)),0)-dmap(su(p,v(0,0,e)),0)));q[4]=P[w].m;q[12]=w;const PR*k=P+w;if(k->t==0){V a=nm(su(k->b,k->a)),s=nm(cr(a,fabsf(a.y)<.8f?v(0,1,0):v(1,0,0))),b=cr(a,s),z=su(p,k->a);q[7]=dt(z,a);q[8]=atan2f(dt(z,s),dt(z,b));}else{V z=rt(k->R,su(p,k->a));q[7]=z.y;q[8]=atan2f(z.x,z.z);}}
  else if(tg<400){t=tg;p=ad(ro,mu(d,t));V z=mu(p,2.2f);z.y=0;float a=fb(z,5),bx=fb(ad(z,v(.05f,0,0)),5),bz=fb(ad(z,v(0,0,.05f)),5);n=nm(v(-(bx-a)*6,1,-(bz-a)*6));q[4]=0;q[7]=p.z;q[8]=p.x;}else continue;
  q[0]=t;q[1]=n.x;q[2]=n.y;q[3]=n.z;q[9]=p.x;q[10]=p.y;q[11]=p.z;float ao=0,sc=1;for(int i=1;i<=6;i++){float h=.05f*i*i*.55f;ao+=(h-MAX(map(ad(p,mu(n,h)),0),0))*sc;sc*=.62f;}q[6]=cl(1-1.15f*ao,0,1);
  float L=0,Wm=0;for(int j=0;j<nl;j++){const float*l=lamps+j*6;V z=su(v(l[0],l[1],l[2]),p);float D=ln(z);z=mu(z,1/D);float g=dt(n,z);if(g<=0)continue;float s=1,k=.03f;for(int i=0;i<44&&k<D-.05f;i++){float e=map(ad(ad(p,mu(n,.012f)),mu(z,k)),0);s=MIN(s,cl(e*l[5]/k+.02f,0,1));if(s<.03f)break;k+=cl(e*.9f,.02f,.5f);}g*=s*l[3]/(1+l[4]*D*D);if(j<nl-(int)c[13])L+=g;else Wm+=g;}q[5]=L;q[13]=Wm;}}
void field(int WW,int HH,const float*X,const float*Y,const float*Z,int oct,float*o){
#pragma omp parallel for
 for(long i=0;i<(long)WW*HH;i++)o[i]=fb(v(X[i],Y[i],Z[i]),oct);}
