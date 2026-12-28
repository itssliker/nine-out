// rasterise per-corner attributes into UV space. gcc -O3 -shared
#include <math.h>
void rast(int n,const float*uv,const float*at,int na,int W,int H,float*out,unsigned char*mask){
 for(int t=0;t<n;t++){const float*u=uv+t*6;float x0=u[0]*W,y0=(1-u[1])*H,x1=u[2]*W,y1=(1-u[3])*H,x2=u[4]*W,y2=(1-u[5])*H;
  float d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(d)<1e-9)continue;
  int a=fmaxf(0,floorf(fminf(x0,fminf(x1,x2))-1)),b=fminf(W-1,ceilf(fmaxf(x0,fmaxf(x1,x2))+1)),c=fmaxf(0,floorf(fminf(y0,fminf(y1,y2))-1)),e=fminf(H-1,ceilf(fmaxf(y0,fmaxf(y1,y2))+1));
  for(int j=c;j<=e;j++)for(int i=a;i<=b;i++){float px=i+.5f,py=j+.5f;float w1=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))/d,w2=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))/d,w0=1-w1-w2;
   if(w0<-.001f||w1<-.001f||w2<-.001f)continue;const float*q=at+t*3*na;float*o=out+(j*W+i)*na;mask[j*W+i]=1;for(int k=0;k<na;k++)o[k]=w0*q[k]+w1*q[na+k]+w2*q[2*na+k];}}}
