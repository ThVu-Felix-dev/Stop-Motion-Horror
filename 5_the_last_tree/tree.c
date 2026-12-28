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
static float base(float y,float th){float f=expf(-MAX(y,0)/13.f),r=8.5f+8.f*expf(-y/90.f)-y*.012f;r*=1-.82f*ss(215,335,y);float lob=.5f+.5f*cosf(th*7+1.2f*sinf(th*2+1)+y*.012f);return r+f*(5+15*lob*lob)+1.3f*lob*(1-f)+.8f*sinf(th*3+y*.02f);}
static float bark(float x,float y,float z,int o,float fine){float t2=atan2f(z,x)+y*.006f,cx=cosf(t2)*7,cz=sinf(t2)*7,w=fbm(cx*.6f,y*.05f,cz*.6f,3)*2.2f;return ridge(cx+w,y*.055f+w*.4f,cz,o,fine);}
static float RR(float x,float y,float z,int o,float fine){return base(y,atan2f(z,x))+2.1f*(1-.85f*ss(215,320,y))*(bark(x,y,z,o,fine)-.5f);}
static int march(const float*c,const float*d,float t,float tm,float *th,int o,float loose){for(int k=0;k<300;k++){float x=c[0]+d[0]*t,y=c[1]+d[1]*t,z=c[2]+d[2]*t;if(t>tm||(y>345&&d[1]>0)||(y<-2&&d[1]<0))return 0;float r=sqrtf(x*x+z*z),b=y<45?37:19.5f,s;if(r<b){float fine=t/c[12]*2;s=r-RR(x,y,z,o,fine);if(s<.02f+t*.0004f+loose){*th=t;return 1;}t+=MAX(s*.45f,.03f+t*.0004f);}else{s=r-b;t+=MAX(s,.25f);}}*th=t;return 1;}
static void ray(const float*c,float u,float v,float*d){float n=1/sqrtf(1+u*u+v*v);for(int k=0;k<3;k++)d[k]=(c[3+k]*u+c[6+k]*v+c[9+k])*n;}
/* q: time, crown light, fire, saw, vein pulse, girl xyz, girl light */
void solid(int W,int H,const float*c,const float*q,float*img,float*Z){int w=W/6+2,h=H/6+2;float*lo=malloc(sizeof(float)*w*h);float F=c[12];
 #pragma omp parallel for schedule(dynamic,2)
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){float d[3],t;ray(c,(i*6-W*.5f)/F,(H*.5f-j*6)/F,d);lo[j*w+i]=march(c,d,.4f,1500,&t,2,t*0+.55f)?t:1e9f;}
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){float d[3],t=1e9f;ray(c,(i-W*.5f+.5f)/F,(H*.5f-j-.5f)/F,d);int a=i/6,b=j/6;for(int y=MAX(0,b-1);y<=MIN(h-1,b+2);y++)for(int x=MAX(0,a-1);x<=MIN(w-1,a+2);x++)t=MIN(t,lo[y*w+x]);
  float*o=img+3*(j*W+i);float tg=d[1]<-1e-4f?-c[1]/d[1]:1e9f;int hit=0;if(t<1e8f)hit=march(c,d,MAX(.3f,t-2.5f),MIN(tg,1500),&t,4,0);
  if(hit){float p[3]={c[0]+d[0]*t,c[1]+d[1]*t,c[2]+d[2]*t},fine=t/F*1.6f,e=.03f+t/F*.8f;
   #define SF(X,Y,Zz)(sqrtf((X)*(X)+(Zz)*(Zz))-RR(X,Y,Zz,6,fine))
   float s=SF(p[0],p[1],p[2]),nx=SF(p[0]+e,p[1],p[2])-s,ny=SF(p[0],p[1]+e,p[2])-s,nz=SF(p[0],p[1],p[2]+e)-s,l=1/sqrtf(nx*nx+ny*ny+nz*nz+1e-12f);nx*=l;ny*=l;nz*=l;
   float cr=bark(p[0],p[1],p[2],6,fine),Y=p[1],hg=cl(Y/300),ao=ss(.10f,.75f,cr),r=sqrtf(p[0]*p[0]+p[2]*p[2])+1e-3f;
   float fc=-(nx*d[0]+ny*d[1]+nz*d[2]),up=cl(ny*.9f-(nx*c[9]+nz*c[11])*.35f+.28f),side=powf(cl(1-fc),2.2f);
   float A=q[1],k=.25f+.95f*ss(.12f,.62f,cr);float C[3];
   C[0]=.0075f*(.35f+1.2f*ao);C[1]=.0120f*(.35f+1.2f*ao);C[2]=.0194f*(.35f+1.2f*ao);
   float g=ao*up*(.05f+1.1f*powf(hg,1.4f))*A*.62f;C[0]+=g;C[1]+=g*.54f;C[2]+=g*.195f;
   g=side*ao*(.12f+.55f*hg)*.55f*(.5f+.5f*A);C[0]+=g*.098f;C[1]+=g*.578f;C[2]+=g*.807f;
   float fr=expf(-MAX(Y,0)/17)*ss(-34,6,-p[2]*1.f)*q[2],vx=-p[0]*0,ll=cl(-nz*.8f+.25f-ny*.45f);g=fr*ao*ll*.62f+vx;C[0]+=g;C[1]+=g*.43f;C[2]+=g*.16f;
   float vq=fabsf(cr-.40f+.10f*sinf(Y*.035f+p[0]*.35f)),vv=ss(.026f+fine*.02f,0,vq)*(1/(1+fine*3))*ss(6,60,Y)*(.30f+.70f*powf(sinf(Y*.045f+p[0]*.3f-q[0]*1.8849556f),2));g=vv*(.35f+hg)*1.5f*q[4];C[0]+=g;C[1]+=g*.565f;C[2]+=g*.12f;
   float gx=q[5]-p[0],gy=q[6]-p[1],gz=q[7]-p[2],g2=gx*gx+gy*gy+gz*gz,gi=1/sqrtf(g2);g=cl((nx*gx+ny*gy+nz*gz)*gi*.8f+.2f)*ao*q[8]*160/(g2+120);C[0]+=g;C[1]+=g*.80f;C[2]+=g*.48f;
   for(int m=0;m<3;m++)C[m]*=k;
   float cu=.08f+.34f*fbm(p[0]*1.6f,1.5f,p[2]*1.6f,4)*ss(13,4,fabsf(p[0])),yy=Y-3.3f-.5f*(fbm(p[0]*.35f,7,3,3)-.5f);if(p[2]<0){float in=ss(13.5f,11,fabsf(p[0]));cu*=.25f+1.9f*q[9];float g3=expf(-powf(yy/cu,4))*in*q[3];C[0]+=g3*3.6f;C[1]+=g3*1.02f;C[2]+=g3*.18f;g3=expf(-yy*yy/7)*in*q[3]*.22f*ao;C[0]+=g3;C[1]+=g3*.40f;C[2]+=g3*.10f;}
   float hz=1-expf(-t/800);o[0]=L(C[0],.0045f,hz);o[1]=L(C[1],.023f,hz);o[2]=L(C[2],.041f,hz);Z[j*W+i]=t*(d[0]*c[9]+d[1]*c[10]+d[2]*c[11]);}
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
    int x0=MAX(0,(int)X0),x1=MIN(W,(int)X1+2);for(int x=x0;x<x1;x++){float ex=x+.5f-o->x0,ey=y+.5f-o->y0,t=(ex*dx+ey*dy)/l2,tc=cl(t),w=L(o->w0,o->w1,tc),qx=ex-dx*tc,qy=ey-dy*tc,D=sqrtf(qx*qx+qy*qy),we=MAX(w,.45f),cov=cl(we-D+.5f);if(cov<=0)continue;cov*=MIN(1,w/.45f);float z=L(o->z0,o->z1,tc);float*zp=Z+y*W+x;if(z>*zp+.3f)continue;
     float u=(ex*-dy+ey*dx)*il/MAX(w,.5f);u=u<-1?-1:u>1?1:u;float f=sqrtf(1-u*u),N[3];for(int k=0;k<3;k++)N[k]=o->s[k]*u+o->v[k]*f;float tx=1;if(w>2.5f){float an=asinf(u);tx=.35f+1.25f*ridge(an*2.2f,(o->id+tc*o->len)*.16f,o->lv*3.1f,w>14?5:3,6.f/w);}
     float kd=cl((N[0]*cx+N[1]*cy+N[2]*cz)/cd*.75f+.25f),kg=cl((N[0]*gx+N[1]*gy+N[2]*gz)*gi*.75f+.25f),rm=powf(1-f,3)*.05f,k1=kd*gl*.55f+kd*.010f,k2=kg*ga;float C[3]={(.0060f+k1+k2+rm*.2f)*tx,(.0085f+k1*.55f+k2*.80f+rm*.8f)*tx,(.0135f+k1*.21f+k2*.48f+rm)*tx};
     C[0]=L(C[0],.006f,hz);C[1]=L(C[1],.030f,hz);C[2]=L(C[2],.052f,hz);float*p=img+3*(y*W+x);for(int k=0;k<3;k++)p[k]+=(C[k]-p[k])*cov;if(cov>.5f)*zp=MIN(*zp,z);}}}}
 free(S);}
/* points of light: x y z size r g b ; soft discs, hidden by whatever stands in front */
void lights(int W,int H,const float*c,int n,const float*s,const float*Z,float rmin,float rmax,float*o){float F=c[12];
 for(int i=0;i<n;i++,s+=7){float a[3]={s[0]-c[0],s[1]-c[1],s[2]-c[2]},z=PX(a,9);if(z<1.5f)continue;float x=W*.5f+F*PX(a,3)/z,y=H*.5f-F*PX(a,6)/z,r=s[3]*F/z;if(x<-20||y<-20||x>W+20||y>H+20)continue;float g=1;if(r<rmin){g=r/rmin;g*=g;r=rmin;}if(r>rmax){r=rmax;}g*=ss(1.5f,9,z);int R=(int)(r*2.2f)+1,X=(int)x,Y=(int)y;if(X>=0&&Y>=0&&X<W&&Y<H&&Z&&Z[Y*W+X]<z-.4f)continue;float k=1/(r*r);
  for(int v=MAX(0,Y-R);v<=MIN(H-1,Y+R);v++)for(int u=MAX(0,X-R);u<=MIN(W-1,X+R);u++){float dx=u+.5f-x,dy=v+.5f-y,e=(dx*dx+dy*dy)*k;if(e>4.6f)continue;e=expf(-e)*g;float*p=o+3*(v*W+u);p[0]+=s[4]*e;p[1]+=s[5]*e;p[2]+=s[6]*e;}}}
/* lines of light on the screen: x0 y0 x1 y1 w0 w1 r g b, brighter toward the second end */
void rays(int W,int H,int n,const float*s,float*o){for(int i=0;i<n;i++,s+=9){float dx=s[2]-s[0],dy=s[3]-s[1],l2=dx*dx+dy*dy+1e-6f,M=MAX(s[4],s[5])*2.2f+1;int x0=MAX(0,(int)(MIN(s[0],s[2])-M)),x1=MIN(W-1,(int)(MAX(s[0],s[2])+M)),y0=MAX(0,(int)(MIN(s[1],s[3])-M)),y1=MIN(H-1,(int)(MAX(s[1],s[3])+M));for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float ex=x+.5f-s[0],ey=y+.5f-s[1],t=cl((ex*dx+ey*dy)/l2),w=L(s[4],s[5],t),qx=ex-dx*t,qy=ey-dy*t,e=(qx*qx+qy*qy)/(w*w+.2f);if(e>4.6f)continue;e=expf(-e)*t*t;float*p=o+3*(y*W+x);p[0]+=s[6]*e;p[1]+=s[7]*e;p[2]+=s[8]*e;}}}
