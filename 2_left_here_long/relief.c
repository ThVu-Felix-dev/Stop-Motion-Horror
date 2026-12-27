// LEFT HERE, the relief. Faces, arms and statues pressed into one field; the higher surface always wins.
#include <math.h>
#include <string.h>
static inline float ss(float a,float b,float x){x=(x-a)/(b-a);x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
// inst, 12 floats: cx cy size angle squash squash_dir id id2 blend flip lift tag
void splat(int W,int H,float*Z,float*U,float*V,float*S,int*ID,float*K,float*TG,const float*base,const float*lib,const float*dk,int fw,int fh,const float*in,int n,float depth){
 #pragma omp parallel for schedule(dynamic,1)
 for(int band=0;band<H/32+1;band++){int y0=band*32,y1=y0+32>H?H:y0+32;
 for(int k=0;k<n;k++){const float*q=in+k*12;float s=q[2];if(s<1)continue;int R=(int)(s*1.75f)+2;if(q[1]+R<y0||q[1]-R>=y1||q[0]+R<0||q[0]-R>=W)continue;float ca=cosf(q[3]),sa=sinf(q[3]),cd=cosf(q[5]),sd=sinf(q[5]);size_t N=(size_t)fw*fh;const float*F=lib+N*(int)q[6],*G=lib+N*(int)q[7],*A=dk+N*(int)q[6],*B=dk+N*(int)q[7];float w=q[8];int xa=q[0]-R<0?0:(int)(q[0]-R),xb=q[0]+R>W?W:(int)(q[0]+R),ya=q[1]-R<y0?y0:(int)(q[1]-R),yb=q[1]+R>y1?y1:(int)(q[1]+R);
  for(int y=ya;y<yb;y++)for(int x=xa;x<xb;x++){float dx=x-q[0],dy=y-q[1];float a=dx*cd+dy*sd,b=-dx*sd+dy*cd;a/=q[4];dx=a*cd-b*sd;dy=a*sd+b*cd;float u=(dx*ca+dy*sa)/s*q[9],v=(-dx*sa+dy*ca)/s;float fx=(u/1.1f*.5f+.5f)*(fw-1),fy=(v/1.6f*.5f+.5f)*(fh-1);if(fx<0||fy<0||fx>=fw-1||fy>=fh-1)continue;int ix=fx,iy=fy;fx-=ix;fy-=iy;size_t o=(size_t)iy*fw+ix;const float*f=F+o,*g=G+o;if(f[0]<-5||f[1]<-5||f[fw]<-5||f[fw+1]<-5||(w>0&&(g[0]<-5||g[1]<-5||g[fw]<-5||g[fw+1]<-5)))continue;
   float h=(f[0]*(1-fx)+f[1]*fx)*(1-fy)+(f[fw]*(1-fx)+f[fw+1]*fx)*fy;if(w>0)h=h*(1-w)+w*((g[0]*(1-fx)+g[1]*fx)*(1-fy)+(g[fw]*(1-fx)+g[fw+1]*fx)*fy);size_t i=(size_t)y*W+x;float z=base[i]+(h*depth+q[10])*s;if(z>Z[i]){Z[i]=z;U[i]=u;V[i]=v;S[i]=s;ID[i]=k;TG[i]=q[11];K[i]=A[o]*(1-w)+B[o]*w;}}}}}
void shadow(int W,int H,const float*Z,float lx,float ly,float lz,int steps,float st,float*O){
 #pragma omp parallel for schedule(dynamic,8)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){size_t i=(size_t)y*W+x;float z=Z[i]+1.5f,k=1,d=st;for(int j=0;j<steps;j++){float X=x+lx*d,Y=y+ly*d;if(X<0||Y<0||X>=W-1||Y>=H-1)break;float g=Z[(size_t)(int)Y*W+(int)X]-(z+lz*d);if(g>0){k=fminf(k,1-g/(1.5f+d*.10f));if(k<=0){k=0;break;}}d*=1.10f;d+=st*.4f;}O[i]=k<0?0:k;}}
// tone becomes line. p1 follows the flesh, p2 crosses it where it hurts most
void ink(int W,int H,const float*T,const float*p1,const float*p2,float*O){
 #pragma omp parallel for
 for(long i=0;i<(long)W*H;i++){float p=.5f+.5f*cosf(p1[i]*6.2831853f),q=.5f+.5f*cosf(p2[i]*6.2831853f);O[i]=ss(-.17f,.17f,T[i]*1.28f-.10f-p*.92f)*ss(-.17f,.17f,T[i]*2.3f-.05f-q*.95f);}}
// limbs: chains of tapered bones. seg: ax ay ra bx by rb z
void bones(int W,int H,const float*g,int n,float*O){
 #pragma omp parallel for
 for(int y=0;y<H;y++)for(int k=0;k<n;k++){const float*q=g+k*7;float dx=q[3]-q[0],dy=q[4]-q[1],L=dx*dx+dy*dy+1e-6f,rm=fmaxf(q[2],q[5]);if(y<fminf(q[1],q[4])-rm||y>fmaxf(q[1],q[4])+rm)continue;int xa=fmaxf(0,fminf(q[0],q[3])-rm),xb=fminf(W,fmaxf(q[0],q[3])+rm+1);for(int x=xa;x<xb;x++){float t=((x-q[0])*dx+(y-q[1])*dy)/L;t=t<0?0:t>1?1:t;float r=q[2]+(q[5]-q[2])*t,ex=x-q[0]-t*dx,ey=y-q[1]-t*dy,h=r*r-ex*ex-ey*ey;if(h>0){float z=q[6]+sqrtf(h);size_t i=(size_t)y*W+x;if(z>O[i])O[i]=z;}}}}
