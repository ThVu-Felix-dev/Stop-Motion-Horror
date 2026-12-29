/* THE LAST TREE: bark, boughs, star leaves, cloud decks. gcc -O3 -ffast-math -fopenmp -shared -fPIC tree.c -o libtree.so -lm
   cam = position(3) right(3) up(3) forward(3) focal(1) */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define MIN(a,b)((a)<(b)?(a):(b))
#define MAX(a,b)((a)>(b)?(a):(b))
static inline float cl(float x){return x<0?0:x>1?1:x;}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static inline float h3(int x,int y,int z){unsigned n=x*374761393u+y*668265263u+z*1274126177u*3u;n=(n^(n>>13))*1274126177u;return((n^(n>>16))&0xffffff)/16777215.f;}
static inline float L(float a,float b,float t){return a+(b-a)*t;}
static float vn(float x,float y,float z){int i=floorf(x),j=floorf(y),k=floorf(z);x-=i;y-=j;z-=k;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);
 return L(L(L(h3(i,j,k),h3(i+1,j,k),x),L(h3(i,j+1,k),h3(i+1,j+1,k),x),y),L(L(h3(i,j,k+1),h3(i+1,j,k+1),x),L(h3(i,j+1,k+1),h3(i+1,j+1,k+1),x),y),z);}
static float fbm(float x,float y,float z,int o){float s=0,a=.5f;while(o--){s+=a*vn(x,y,z);x=x*2.03f+7.1f;y=y*2.03f+3.7f;z=z*2.03f+1.3f;a*=.5f;}return s;}
/* ridges that fade out before they get finer than a pixel, so nothing crawls when the camera moves */
static float ridge(float x,float y,float z,int o,float fine){float s=0,a=.5f,l=1.4f;while(o--){float w=cl(l/fine-.6f);if(w<=0){s+=a*.42f;}else{float v=1-fabsf(2*vn(x,y,z)-1);s+=a*L(.42f,v*v,w);}x=x*2.1f+5;y=y*2.1f+9;z=z*2.1f;a*=.5f;l*=.476f;}return s;}
/* the trunk is a rope of giant strands. for each strand and height: centre x z, radius, how far it leans (x z per unit of height), where it is in its own length */
#define NS 40
static float TB[NS][1200][6];static int ns=0,ny=0;static float Y0=0,DY=.5f;
void strands(int n,int m,float y0,float dy,const float*d){ns=n;ny=m;Y0=y0;DY=dy;for(int i=0;i<n;i++)for(int k=0;k<m;k++)for(int q=0;q<6;q++)TB[i][k][q]=d[(i*m+k)*6+q];}
typedef struct{float d,seam,cr,al;int i;}Hit;
/* distance to the rope; seam: how deep between two strands; cr: where around the strand; al: along it */
static Hit rope(float x,float y,float z){Hit h={1e9f,0,0,0,0};float t=(y-Y0)/DY;t=t<0?0:t>ny-1.01f?ny-1.01f:t;int k=(int)t;float f=t-k,d1=1e9f,d2=1e9f,bx=0,bz=0,br=1;
 for(int i=0;i<ns;i++){const float*a=TB[i][k],*b=a+6;float s=a[2]+(b[2]-a[2])*f;if(s<.02f)continue;float cx=x-(a[0]+(b[0]-a[0])*f),cz=z-(a[1]+(b[1]-a[1])*f),lx=a[3]+(b[3]-a[3])*f,lz=a[4]+(b[4]-a[4])*f,l2=lx*lx+lz*lz,g=1/sqrtf(1+l2);if(l2>1e-6f){float p=(cx*lx+cz*lz)/l2*(g-1);cx+=lx*p;cz+=lz*p;}float d=sqrtf(cx*cx+cz*cz)-s;if(d<d1){d2=d1;d1=d;h.i=i;bx=cx;bz=cz;br=s;h.al=a[5]+(b[5]-a[5])*f;}else if(d<d2)d2=d;}
 float K=.35f,e=(d2-d1);h.d=d1-(e<K?(K-e)*(K-e)/(4*K):0);h.seam=e<3.4f?1-e/3.4f:0;h.cr=atan2f(bz,bx)*br;return h;}
/* bark: long torn plates, then fibres, then cracks; every scale fades before it can crawl */
static float skin(const Hit*h,int o,float fine){float a=h->cr,b=h->al,u=h->i*7.3f,w=fbm(a*.35f+u,b*.09f,u,3);float p=ridge(a*.75f+u+w*1.6f,b*.13f+w*1.2f,u,o,fine*.75f),q=o>4?ridge(a*2.6f+u+p,b*.34f+w*3,u+3,o-1,fine*2.2f):.4f;return p*.70f+q*.30f;}
static float SD(float x,float y,float z,int o,float fine,Hit*H,float*sk){Hit h=rope(x,y,z);float k=.45f;if(h.d<1.6f){k=skin(&h,o,fine);}if(sk)*sk=k;if(H)*H=h;return h.d-1.15f*(k-.45f);}
static int march(const float*c,const float*d,float t,float tm,float *th,int o,float loose){float top=Y0+(ny-2)*DY;for(int k=0;k<300;k++){float x=c[0]+d[0]*t,y=c[1]+d[1]*t,z=c[2]+d[2]*t;if(t>tm||(y>top&&d[1]>0)||(y<-2&&d[1]<0))return 0;float r=sqrtf(x*x+z*z),b=y<10?112:y<44?72:44,s;if(r<b){s=SD(x,y,z,o,t/c[12]*2,0,0);if(s<.02f+t*.0004f+loose){*th=t;return 1;}t+=MAX(s*.62f,.03f+t*.0004f);}else{s=r-b;t+=MAX(s*.9f,.3f);}}*th=t;return 1;}
static void ray(const float*c,float u,float v,float*d){float n=1/sqrtf(1+u*u+v*v);for(int k=0;k<3;k++)d[k]=(c[3+k]*u+c[6+k]*v+c[9+k])*n;}
/* q: time, crown light, fire, saw, vein pulse, girl xyz, girl light */
void solid(int W,int H,const float*c,const float*q,float*img,float*Z){int w=W/6+2,h=H/6+2;float*lo=malloc(sizeof(float)*w*h);float F=c[12];
 #pragma omp parallel for schedule(dynamic,2)
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){float d[3],t;ray(c,(i*6-W*.5f)/F,(H*.5f-j*6)/F,d);lo[j*w+i]=march(c,d,.4f,1500,&t,2,t*0+.55f)?t:1e9f;}
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){float d[3],t=1e9f;ray(c,(i-W*.5f+.5f)/F,(H*.5f-j-.5f)/F,d);int a=i/6,b=j/6;for(int y=MAX(0,b-1);y<=MIN(h-1,b+2);y++)for(int x=MAX(0,a-1);x<=MIN(w-1,a+2);x++)t=MIN(t,lo[y*w+x]);
  float*o=img+3*(j*W+i);float tg=d[1]<-1e-4f?-c[1]/d[1]:1e9f;int hit=0;if(t<1e8f)hit=march(c,d,MAX(.3f,t-2.5f),MIN(tg,1500),&t,4,0);
  if(hit){float p[3]={c[0]+d[0]*t,c[1]+d[1]*t,c[2]+d[2]*t},fine=t/F*1.5f,e=.025f+t/F*.7f,cr;Hit hh;
   float s=SD(p[0],p[1],p[2],6,fine,&hh,&cr),nx=SD(p[0]+e,p[1],p[2],6,fine,0,0)-s,ny_=SD(p[0],p[1]+e,p[2],6,fine,0,0)-s,nz=SD(p[0],p[1],p[2]+e,6,fine,0,0)-s,l=1/sqrtf(nx*nx+ny_*ny_+nz*nz+1e-12f);nx*=l;ny_*=l;nz*=l;
   float Y=p[1],A=q[1],hg=cl(Y/260),fc=cl(-(nx*d[0]+ny_*d[1]+nz*d[2])),r=sqrtf(p[0]*p[0]+p[2]*p[2])+1e-3f,ox=p[0]/r,oz=p[2]/r;
   float cav=ss(.12f,.60f,cr)*(1-.97f*ss(.35f,.92f,hh.seam)),out_=cl(nx*ox+nz*oz+.25f);
   /* light: gold from the crown, cold from the open sky on one side, fire from below */
   float key=powf(cl(ny_*.80f+nx*.42f-nz*.25f),1.15f)*(.10f+1.05f*powf(hg,1.1f))*A,cold=powf(cl(-nx*.78f+ny_*.10f-nz*.22f),1.5f)*(.30f+.45f*hg)*(.35f+.65f*A),rim=powf(1-fc,3.2f)*(.35f+.65f*hg)*A,am=.05f*(.4f+.6f*A);
   float fr=expf(-MAX(Y,0)/16)*q[2]*cl(-nz*.75f-ny_*.35f+.35f);float C[3]={am*.10f+key*.95f+cold*.030f+rim*.62f+fr*.85f,am*.13f+key*.52f+cold*.205f+rim*.36f+fr*.34f,am*.22f+key*.16f+cold*.330f+rim*.14f+fr*.10f};
   /* the engraver: lines that run with the grain, and cross where it is dark */
   float tone=(C[0]*.4f+C[1]*.5f+C[2]*.2f)*cav,w1=cl(.42f/fine*.10f-.35f),k1=.5f+.5f*sinf(hh.cr*17+hh.al*.55f+cr*7+hh.i),k2=.5f+.5f*sinf(hh.cr*9.5f-hh.al*5.2f+cr*5),dk=1-ss(.0f,.24f,tone);float ink=1-w1*(.80f*ss(.90f-.62f*dk,1.02f-.50f*dk,k1)+.62f*ss(1.16f-.62f*dk,1.28f-.50f*dk,k2)*dk);ink=cl(ink);
   float al=.16f+.42f*ss(.25f,.8f,cr);for(int m=0;m<3;m++)C[m]*=al*cav*ink*1.9f;
   /* sap: light, climbing the seams */
   float puls=.35f+.65f*powf(.5f+.5f*sinf(hh.al*.055f*6.2832f*.35f-q[0]*2.1f+hh.i*2.4f),3),sv=ss(.86f,.985f,hh.seam)*(.35f+.65f*ss(.6f,.3f,cr))*puls*q[4]*(.30f+1.1f*hg)*ss(-1,14,Y);C[0]+=sv*2.3f;C[1]+=sv*1.18f;C[2]+=sv*.26f;float sh=ss(.55f,.95f,hh.seam)*puls*q[4]*.16f*(.3f+hg);C[0]+=sh;C[1]+=sh*.5f;C[2]+=sh*.1f;
   float gx=q[5]-p[0],gy=q[6]-p[1],gz=q[7]-p[2],g2=gx*gx+gy*gy+gz*gz,gi=1/sqrtf(g2),g=cl((nx*gx+ny_*gy+nz*gz)*gi*.8f+.2f)*cav*q[8]*60/(g2+60)*ink;C[0]+=g;C[1]+=g*.80f;C[2]+=g*.48f;
   /* the wound: a torn mouth, black inside, its lips still burning, and the wood splitting up from it */
   if(p[2]<0&&q[3]+q[9]>0){float in=ss(34,24,fabsf(p[0])),jag=2.6f*(fbm(p[0]*.42f,7,3,3)-.5f)+1.1f*(ridge(p[0]*1.5f,2,9,3,.01f)-.4f),yy=Y-30-jag,wd=(.18f+1.5f*q[9])*in*(.55f+.9f*fbm(p[0]*.8f,Y>30+jag?1.5f:8.5f,2,4)),e=fabsf(yy)/MAX(wd,.02f),mouth=ss(1.08f,.92f,e)*in;
    float lip=expf(-powf((e-1)*wd/.16f,2))*in,deep=ss(.45f,.75f,fbm(p[0]*2.2f,Y*5,p[2]*2,4))*ss(.2f,.9f,e);for(int m=0;m<3;m++)C[m]*=1-.97f*mouth;float g3=(lip*2.6f+mouth*deep*1.5f)*q[3];
    float sp=ridge(p[0]*.30f+jag*.2f,Y*.045f,4,4,.01f),up=yy>0?expf(-yy/(7+16*q[9])):expf(yy/1.6f),sl=ss(.74f,.88f,sp)*up*in*(1-mouth);for(int m=0;m<3;m++)C[m]*=1-.75f*ss(.62f,.76f,sp)*up*in;g3+=sl*1.7f*q[3];C[0]+=g3*3.2f;C[1]+=g3*1.15f;C[2]+=g3*.17f;g3=expf(-yy*yy/22)*in*q[3]*.20f*cav;C[0]+=g3;C[1]+=g3*.40f;C[2]+=g3*.09f;}
   float hz=1-expf(-t/900);o[0]=L(C[0],.012f*A+.002f,hz);o[1]=L(C[1],.030f*A+.002f,hz);o[2]=L(C[2],.050f*A+.003f,hz);Z[j*W+i]=t*(d[0]*c[9]+d[1]*c[10]+d[2]*c[11]);}
  else if(tg<4000){float x=c[0]+d[0]*tg,z=c[2]+d[2]*tg,r=sqrtf(x*x+(z+18)*(z+18)),n=fbm(x*.35f,z*.35f,2,tg<120?6:3),n2=fbm(x*.05f,z*.05f,5,4);float g=expf(-r/26)*q[2]*(.02f+1.25f*n*n)*.34f,f=1-expf(-tg/150);
   float mo=q[1]*(.15f+1.5f*n*n)*(.012f+.035f*expf(-r/110)+.02f*expf(-r/600));float C[3]={.0022f+g+mo*.9f,.0026f+g*.36f+mo,.0036f+g*.10f+mo*1.15f};float m=(.012f+.03f*n2)*(.3f+.7f*q[1])+.10f*expf(-r/70)*q[2];o[0]=L(C[0],m*(.6f+.6f*q[2]),f);o[1]=L(C[1],m*.75f,f);o[2]=L(C[2],m*(1.1f-.45f*q[2])+.004f,f);Z[j*W+i]=tg*(d[0]*c[9]+d[1]*c[10]+d[2]*c[11]);}
 }free(lo);}
void dome(int S,float*o){ /* the sky, looking straight up; the galaxy turns around the crown */
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<S;j++)for(int i=0;i<S;i++){float x=(i+.5f)/S*2-1,y=(j+.5f)/S*2-1,r=sqrtf(x*x+y*y)+.02f,a=atan2f(y,x)+1.1f*logf(r+.12f),px=cosf(a)*(1.4f+r*2.6f),py=sinf(a)*(1.4f+r*2.6f),w=fbm(px*2,py*2,r*2,6),w2=fbm(px*2+5,py*2+w*2,3+r,6),n=fbm(px*2.4f+3*w,py*2.4f+3*w2,r*1.5f,8),e=ridge(px*2+2*w2,py*2+2*w,2+r,8,.01f);float*q=o+4*(j*S+i);q[0]=n;q[1]=e;q[2]=w;q[3]=w2;}}
void deck(int W,int H,const float*c,float hgt,float sc,float sx,float sz,float seed,float*o){
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){float d[3],*q=o+4*(j*W+i);ray(c,(i-W*.5f+.5f)/c[12],(H*.5f-j-.5f)/c[12],d);float t=(hgt-c[1])/(fabsf(d[1])<1e-4f?1e-4f:d[1]);q[0]=q[1]=q[3]=0;q[2]=-1;if(t<=0||t>1600)continue;float x=d[0]*t+c[0],z=d[2]*t+c[2],r=sqrtf(x*x+z*z)+1e-3f;x+=sx;z+=sz;int oc=t<250?7:t<600?5:4;
  float w=fbm(x*sc,z*sc,seed,4),n=fbm(x*sc*2+2*w,z*sc*2+2*w,seed+3,oc),k=6/r,n2=fbm((x-(x-sx)*k)*sc*2+2*w,(z-(z-sz)*k)*sc*2+2*w,seed+3,oc);q[0]=n;q[1]=n-n2;q[2]=t*(d[0]*c[9]+d[1]*c[10]+d[2]*c[11]);q[3]=r;}}
typedef struct{float x0,y0,x1,y1,w0,w1,z0,z1,s[3],v[3],m[3],len,id;int lv;}St;static int cmp(const void*a,const void*b){float x=((St*)a)->z0+((St*)a)->z1,y=((St*)b)->z0+((St*)b)->z1;return x<y?1:x>y?-1:0;}
/* s: ax ay az bx by bz ra rb level id */
void boughs(int W,int H,const float*c,const float*q,int n,const float*s,float*img,float*Z){St*S=malloc(sizeof(St)*n);int m=0;float F=c[12];
 for(int i=0;i<n;i++,s+=10){float a[3],b[3],d[3];for(int k=0;k<3;k++){a[k]=s[k]-c[k];b[k]=s[3+k]-c[k];d[k]=s[3+k]-s[k];}
  #define PX(v,K)(v[0]*c[K]+v[1]*c[K+1]+v[2]*c[K+2])
  float za=PX(a,9),zb=PX(b,9),ra=s[6],rb=s[7];const float NZ=.6f;if(za<NZ&&zb<NZ)continue;if(za<NZ){float k=(NZ-za)/(zb-za);for(int m_=0;m_<3;m_++)a[m_]=L(a[m_],b[m_],k);ra=L(ra,rb,k);za=NZ;}else if(zb<NZ){float k=(NZ-zb)/(za-zb);for(int m_=0;m_<3;m_++)b[m_]=L(b[m_],a[m_],k);rb=L(rb,ra,k);zb=NZ;}{float t=-(a[0]*d[0]+a[1]*d[1]+a[2]*d[2])/(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]+1e-6f),g=0;t=cl(t);for(int k=0;k<3;k++){float e=a[k]+d[k]*t;g+=e*e;}float lim=MAX(s[6],s[7])*2.2f+2.5f;if(g<lim*lim)continue;}St*o=S+m;o->x0=W*.5f+F*PX(a,3)/za;o->y0=H*.5f-F*PX(a,6)/za;o->x1=W*.5f+F*PX(b,3)/zb;o->y1=H*.5f-F*PX(b,6)/zb;o->w0=ra*F/za;o->w1=rb*F/zb;float M=MAX(o->w0,o->w1)+2;
  if(MAX(o->x0,o->x1)<-M||MIN(o->x0,o->x1)>W+M||MAX(o->y0,o->y1)<-M||MIN(o->y0,o->y1)>H+M)continue;o->z0=za;o->z1=zb;float l=1/sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]),vl=0;o->len=1/l;for(int k=0;k<3;k++){o->m[k]=(s[k]+s[3+k])*.5f;o->v[k]=-(a[k]+b[k])*.5f;vl+=o->v[k]*o->v[k];}vl=1/sqrtf(vl);for(int k=0;k<3;k++){o->v[k]*=vl;d[k]*=l;}
  o->s[0]=d[1]*o->v[2]-d[2]*o->v[1];o->s[1]=d[2]*o->v[0]-d[0]*o->v[2];o->s[2]=d[0]*o->v[1]-d[1]*o->v[0];float sl=1/sqrtf(PX(o->s,0)*0+o->s[0]*o->s[0]+o->s[1]*o->s[1]+o->s[2]*o->s[2]+1e-9f);for(int k=0;k<3;k++)o->s[k]*=sl;
  /* make the side vector agree with the screen */float sx=PX(o->s,3),sy=-PX(o->s,6),px=-(o->y1-o->y0),py=o->x1-o->x0;if(sx*px+sy*py<0)for(int k=0;k<3;k++)o->s[k]=-o->s[k];o->id=s[9];o->lv=s[8];m++;}
 qsort(S,m,sizeof(St),cmp);int B=H/40+1;
 #pragma omp parallel for schedule(dynamic,1)
 for(int b=0;b<B;b++){int Y0=b*40,Y1=MIN(H,Y0+40);for(int i=0;i<m;i++){St*o=S+i;float M=MAX(o->w0,o->w1)+1;int y0=MAX(Y0,(int)(MIN(o->y0,o->y1)-M)),y1=MIN(Y1,(int)(MAX(o->y0,o->y1)+M)+2);if(y0>=y1)continue;float dx=o->x1-o->x0,dy=o->y1-o->y0,l2=dx*dx+dy*dy+1e-6f,il=1/sqrtf(l2);
   float cx=-o->m[0]*1.f,cy=285-o->m[1],cz=-o->m[2],cd=sqrtf(cx*cx+cy*cy+cz*cz)+1e-3f,gl=expf(-cd/62)*q[1];float gx=q[5]-o->m[0],gy=q[6]-o->m[1],gz=q[7]-o->m[2],g2=gx*gx+gy*gy+gz*gz,gi=1/sqrtf(g2+1e-3f),ga=q[8]*70/(g2+110);
   float z_=(o->z0+o->z1)*.5f,hz=1-expf(-z_/420);
   for(int y=y0;y<y1;y++){float X0=MIN(o->x0,o->x1)-M,X1=MAX(o->x0,o->x1)+M;if(fabsf(dy)>1){float t0=(y-M*1.5f-o->y0)/dy,t1=(y+M*1.5f-o->y0)/dy;if(t0>t1){float k=t0;t0=t1;t1=k;}t0=cl(t0);t1=cl(t1);float a=o->x0+dx*t0,e=o->x0+dx*t1;X0=MAX(X0,MIN(a,e)-M*1.2f);X1=MIN(X1,MAX(a,e)+M*1.2f);}
    int x0=MAX(0,(int)X0),x1=MIN(W,(int)X1+2);for(int x=x0;x<x1;x++){float ex=x+.5f-o->x0,ey=y+.5f-o->y0,t=(ex*dx+ey*dy)/l2,tc=cl(t),ov=MAX(1.2f,M*.10f)*il;if(t<-ov||t>1+ov)continue;float w=L(o->w0,o->w1,tc),qx=ex-dx*tc,qy=ey-dy*tc,D=sqrtf(qx*qx+qy*qy),we=MAX(w,.45f),cov=cl(we-D+.5f);if(cov<=0)continue;cov*=MIN(1,w/.45f);float z=L(o->z0,o->z1,tc);float*zp=Z+y*W+x;if(z>*zp+.3f)continue;
     float u=(ex*-dy+ey*dx)*il/MAX(w,.5f);u=u<-1?-1:u>1?1:u;float f=sqrtf(1-u*u),N[3];for(int k=0;k<3;k++)N[k]=o->s[k]*u+o->v[k]*f;float al=o->id+tc*o->len,an=asinf(u),cr=.45f,ink=1;
     int root=o->m[1]<7;if(w>1.6f){float fine=2.f/w;cr=ridge(an*1.7f+o->lv*3.1f+fbm(an*1.2f,al*.10f,3,2)*1.5f,al*.13f,o->lv*5.f+1,w>12?6:4,fine*1.4f);if(w>5)cr=cr*.72f+.28f*ridge(an*5+cr,al*.4f,2,5,fine*2.5f);float tl=(cr-.45f)*.9f;for(int k=0;k<3;k++)N[k]+=o->s[k]*tl*(u>0?1:-1)*.5f;}
     if(root)cr=.45f+(cr-.45f)*.25f;float cav=ss(.10f,.58f,cr)*(root?.55f:1),dd=expf(-cd/85),key=powf(cl(N[1]*.75f+(N[0]*cx+N[1]*cy+N[2]*cz)/cd*.55f+.05f),1.2f)*(.22f+1.5f*dd)*q[1],cold=powf(cl(-N[0]*.78f+N[1]*.12f-N[2]*.22f),1.5f)*.62f*(.3f+.7f*q[1]),rim=powf(1-f,3)*(.25f+.9f*dd)*q[1],k2=cl((N[0]*gx+N[1]*gy+N[2]*gz)*gi*.75f+.25f)*ga,am=.05f*(.4f+.6f*q[1]);
     float C[3]={am*.10f+key*.95f+cold*.030f+rim*.62f,am*.13f+key*.52f+cold*.205f+rim*.36f,am*.22f+key*.16f+cold*.330f+rim*.14f};
     if(w>3&&!root){float tone=(C[0]*.4f+C[1]*.5f+C[2]*.2f)*cav,dk=1-ss(0,.24f,tone),w1=cl(w*.16f-.4f),a1=.5f+.5f*sinf(an*MIN(w,26)*.85f+al*.7f+cr*6),a2=.5f+.5f*sinf(al*MIN(w,20)*.5f+an*4+cr*5);ink=cl(1-w1*(.80f*ss(.90f-.62f*dk,1.02f-.50f*dk,a1)+.60f*ss(1.16f-.62f*dk,1.28f-.50f*dk,a2)*dk));}
     float alb=(.16f+.42f*ss(.25f,.8f,cr))*cav*ink*1.9f;C[0]=C[0]*alb+k2*.9f*alb*2;C[1]=C[1]*alb+k2*.72f*alb*2;C[2]=C[2]*alb+k2*.43f*alb*2;
     if(w>2){float sp=ss(.20f,.06f,cr)*(.3f+.7f*powf(.5f+.5f*sinf(al*.12f-q[0]*2.1f),3))*q[4]*(.15f+1.1f*dd)*cl(w*.2f);C[0]+=sp*1.5f;C[1]+=sp*.76f;C[2]+=sp*.16f;}
     hz*=.75f;C[0]=L(C[0],.012f*q[1]+.002f,hz);C[1]=L(C[1],.030f*q[1]+.002f,hz);C[2]=L(C[2],.050f*q[1]+.003f,hz);float*p=img+3*(y*W+x);for(int k=0;k<3;k++)p[k]+=(C[k]-p[k])*cov;if(cov>.5f)*zp=MIN(*zp,z);}}}}
 free(S);}
/* points of light: x y z size r g b ; soft discs, hidden by whatever stands in front */
void lights(int W,int H,const float*c,int n,const float*s,const float*Z,float rmin,float rmax,float*o){float F=c[12];
 for(int i=0;i<n;i++,s+=7){float a[3]={s[0]-c[0],s[1]-c[1],s[2]-c[2]},z=PX(a,9);if(z<1.5f)continue;float x=W*.5f+F*PX(a,3)/z,y=H*.5f-F*PX(a,6)/z,r=s[3]*F/z;if(x<-20||y<-20||x>W+20||y>H+20)continue;float g=1;if(r<rmin){g=r/rmin;g*=g;r=rmin;}if(r>rmax){r=rmax;}g*=ss(1.5f,9,z);int R=(int)(r*2.2f)+1,X=(int)x,Y=(int)y;if(X>=0&&Y>=0&&X<W&&Y<H&&Z&&Z[Y*W+X]<z-.4f)continue;float k=1/(r*r);
  for(int v=MAX(0,Y-R);v<=MIN(H-1,Y+R);v++)for(int u=MAX(0,X-R);u<=MIN(W-1,X+R);u++){float dx=u+.5f-x,dy=v+.5f-y,e=(dx*dx+dy*dy)*k;if(e>4.6f)continue;e=expf(-e)*g;float*p=o+3*(v*W+u);p[0]+=s[4]*e;p[1]+=s[5]*e;p[2]+=s[6]*e;}}}
/* lines of light on the screen: x0 y0 x1 y1 w0 w1 r g b, brighter toward the second end */
void rays(int W,int H,int n,const float*s,float*o){for(int i=0;i<n;i++,s+=9){float dx=s[2]-s[0],dy=s[3]-s[1],l2=dx*dx+dy*dy+1e-6f,M=MAX(s[4],s[5])*2.2f+1;int x0=MAX(0,(int)(MIN(s[0],s[2])-M)),x1=MIN(W-1,(int)(MAX(s[0],s[2])+M)),y0=MAX(0,(int)(MIN(s[1],s[3])-M)),y1=MIN(H-1,(int)(MAX(s[1],s[3])+M));for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float ex=x+.5f-s[0],ey=y+.5f-s[1],t=cl((ex*dx+ey*dy)/l2),w=L(s[4],s[5],t),qx=ex-dx*t,qy=ey-dy*t,e=(qx*qx+qy*qy)/(w*w+.2f);if(e>4.6f)continue;e=expf(-e)*t*t;float*p=o+3*(y*W+x);p[0]+=s[6]*e;p[1]+=s[7]*e;p[2]+=s[8]*e;}}}

/* the sky on a ball: no direction is stretched. o: cloud, filament, two slow fields */
void sphere(int W,int H,float*o){
 #pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){float el=1.5707963f-(j+.5f)/H*3.14159265f,az=(i+.5f)/W*6.2831853f,x=cosf(el)*cosf(az),y=sinf(el),z=cosf(el)*sinf(az),k=2.1f;float a=fbm(x*k+9,y*k*1.5f+3,z*k+5,6)*2-1,b=fbm(x*k+2,y*k*1.5f+8,z*k+1,6)*2-1,c=fbm(x*k+6,y*k*1.5f+1,z*k+11,6)*2-1;float X=x*2.6f+a*1.5f,Y=y*4.f+b*1.1f,Z_=z*2.6f+c*1.5f;float*q=o+4*(j*W+i);q[0]=fbm(X+4,Y+4,Z_+4,9);q[1]=ridge(X*1.4f+20,Y*1.4f,Z_*1.4f+20,8,.01f);q[2]=fbm(X*.7f+31,Y*.7f,Z_*.7f+31,6);q[3]=fbm(X*.8f+51,Y*.8f,Z_*.8f+17,6);}}
