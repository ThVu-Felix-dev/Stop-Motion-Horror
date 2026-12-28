// Live water and live cloud, for every point of the screen. gcc -O3 -ffast-math -march=native -fopenmp -shared -fPIC
#include <math.h>
#include <stdint.h>
static inline float H(int x,int y){uint32_t h=(uint32_t)x*374761393u+(uint32_t)y*668265263u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffffff)/16777215.f;}
static inline float F(float t){return t*t*(3-2*t);}
static float N(float x,float y){int i=(int)floorf(x),j=(int)floorf(y);float a=F(x-i),b=F(y-j);return (H(i,j)*(1-a)+H(i+1,j)*a)*(1-b)+(H(i,j+1)*(1-a)+H(i+1,j+1)*a)*b;}
static inline float S(float a,float b,float x){float t=(x-a)/(b-a);t=t<0?0:t>1?1:t;return F(t);}
static inline float FB(float x,float y){return .55f*N(x,y)+.3f*N(2.1f*x+7,2.1f*y)+.15f*N(4.3f*x,4.3f*y+3);}
#define NL 11
static float crest(int i,float a,float t,int cloud,float*T,float*pk){
  float q=i/(float)(NL-1),b=(cloud?.035f:.012f)+1.05f*powf(q,1.75f),A=(cloud?.030f:.014f)+(cloud?.26f:.24f)*powf(q,1.25f),f=(cloud?30:34)/(1+5.2f*q); f=floorf(f)+1; *T=.030f+.40f*powf(q,1.3f);
  if(cloud){float best=0,p2=0,ws=1e-6f,hs=0;for(int k=0;k<2;k++){float ff=f*(k?2.9f:1.f);ff=floorf(ff);float u=a/6.2831853f*ff*2.6f+t*(.05f+.05f*q)*(k?1.4f:1)+i*3.7f+k*.5f;int c=(int)floorf(u);for(int d=-2;d<=2;d++){float r=.62f+.5f*H(c+d,i*7+k),x=(u-(c+d)-.5f-.3f*(H(c+d,i*7+k+50)-.5f))/r;float h=1-x*x;if(h>0){h=sqrtf(h)*r*(k?.50f:1.f);float e_=expf(9*h);ws+=e_;p2+=e_*x*(k?.55f:1.f);hs+=e_*h;if(h>best)best=h;}}}*pk=p2/ws;return b-A*(.72f*best+.28f*hs/ws);}
  float w=t*(1.05f-.35f*q),ph=i*1.9f; float s1=sinf(a*f+ph-w*1.25f+.6f*sinf(a*f*.5f+w*.5f)); float c1=powf(.5f+.5f*s1,2.6f),c2=powf(.5f+.5f*sinf(a*(f*2+1)+ph*2+w*1.7f),2.f),s=.72f+.45f*sinf(a*3+i*1.3f+t*.22f);*pk=c1; return b-A*(c1*1.05f*s+.30f*c2+.05f*sinf(a*(f*7)+w*3));}
void waves(const float*az,const float*h,const float*wt,float*rgb,int n,float t,float px,int cloud,float moon,float flash){
  static const float SEA[4][3]={{26,10,2},{92,46,4},{172,138,18},{238,244,170}},CL[4][3]={{92,20,40},{150,48,104},{176,104,226},{206,214,255}};
  const float (*P)[3]=cloud?CL:SEA;
  #pragma omp parallel for schedule(dynamic,4096)
  for(int k=0;k<n;k++){ if(wt[k]<.004f||h[k]<-.42f)continue; float a=az[k],y=h[k],acc=0,C[3]={0,0,0};
    for(int i=NL-1;i>=0&&acc<.985f;i--){float T,pk,cr=crest(i,a,t,cloud,&T,&pk),d=y-cr; if(d<-px*1.2f)continue; float q=i/(float)(NL-1),al=S(-px,px,d)*(1-acc),e=d/T,c[3];
      float fx=a*(60.f/(1+4*q)),nn=FB(fx+i*9.1f+(cloud?t*.05f:-t*.35f),d/T*2.6f+i*3+(cloud?0:t*.2f)); float v;
      if(cloud){float lit=1.05f-1.15f*e/(1+.5f*e)-.30f*(pk+.2f)+.62f*(nn-.5f);v=lit*(.86f+.14f*(1-q));}
      else v=.80f*expf(-e*2.4f)+.30f*pk*expf(-e*1.1f)+.24f*(nn-.5f)+.08f;
      v=v<0?0:v>1?1:v; float g=v*3; int j=(int)g; if(j>2)j=2; g-=j; for(int m=0;m<3;m++)c[m]=P[j][m]*(1-g)+P[j+1][m]*g;
      // pen lines that follow the swell
      float lw=e*(cloud?4.2f:7.5f)+nn*(cloud?1.5f:1.9f)+(cloud?pk*pk*1.4f:0),fr=lw-floorf(lw),der=px/T*(cloud?4.2f:7.5f)*1.6f+.02f; float ink=(1-S(.07f,.07f+der*1.4f+.05f,fr))*S(.02f,.10f,e)*(1-S(.7f,1.6f,e))*(der<.5f?1:.0f); for(int m=0;m<3;m++)c[m]*=1-ink*(cloud?.40f:.62f);
      if(!cloud){ float l2=lw+.45f;l2-=floorf(l2); float hi=(1-S(.03f,.03f+der+.04f,l2))*S(.05f,.15f,e)*expf(-e*2.f); for(int m=0;m<3;m++)c[m]+=hi*(m==2?70:110);
        float fz=FB(a*(210.f/(1+4.5f*q))+t*.8f*(i&1?1:-1),d/T*9.f-t*.9f+i*5),foam=S(.0f,.16f,fz*(.34f+.72f*pk)-e*3.2f-.04f),lace=S(.60f,.70f,N(a*(330.f/(1+4.5f*q))+t*.5f,d/T*16-t*.5f))*S(.55f,.12f,e)*.75f; foam=foam>lace?foam:lace; for(int m=0;m<3;m++)c[m]=c[m]*(1-foam)+foam*(m==0?250:m==1?255:236)*(.80f+.35f*pk);
        float dm=a-moon;dm-=6.2831853f*floorf(dm/6.2831853f+.5f);float gl=expf(-(dm*dm)/(.012f+.05f*q)),tw=S(.55f,.95f,N(a*(760.f/(1+4*q))+sinf(t*3+i)*.6f,y*(520.f/(1+4*q))+t*1.7f));for(int m=0;m<3;m++)c[m]+=gl*tw*(m==0?200:m==1?240:250);
        float bio=S(.86f,.95f,N(a*260+i*17,y*230+floorf(t*3)*.0f))*(.5f+.5f*sinf(t*4+a*90+i));c[0]+=bio*220;c[1]+=bio*230;c[2]+=bio*90;}
      else {float rim=expf(-e*e*260)*(.55f+.45f*(1-pk*pk));c[0]+=rim*70;c[1]+=rim*110;c[2]+=rim*140;}
      float ed=expf(-(d/(px*1.5f))*(d/(px*1.5f)))*.55f*(cloud?.5f:.25f);float hz=(1-q)*(1-q)*.30f;for(int m=0;m<3;m++){c[m]*=1-ed;c[m]=c[m]*(1-hz)+hz*(cloud?(m==0?190:m==1?150:255):(m==0?226:m==1?232:130));c[m]*=1+flash*.6f;C[m]+=c[m]*al;}acc+=al;}
    float w=wt[k]*acc; if(acc>.001f)for(int m=0;m<3;m++)rgb[3*k+m]=rgb[3*k+m]*(1-w)+C[m]/acc*w; }
}
