#include <math.h>
#include <string.h>
static void mul(const double*a,const double*b,double*o){double r[9];for(int i=0;i<3;i++)for(int j=0;j<3;j++)r[i*3+j]=a[i*3]*b[j]+a[i*3+1]*b[3+j]+a[i*3+2]*b[6+j];memcpy(o,r,72);}
static void lg(const double*A,const double*B,double*e){ /* log(A*B^T) */ double R[9];for(int i=0;i<3;i++)for(int j=0;j<3;j++)R[i*3+j]=A[i*3]*B[j*3]+A[i*3+1]*B[j*3+1]+A[i*3+2]*B[j*3+2];
 double c=(R[0]+R[4]+R[8]-1)/2;c=c>1?1:c<-1?-1:c;double a=acos(c),k=a<1e-5?.5:a<3.13?a/(2*sin(a)):0;e[0]=(R[7]-R[5])*k;e[1]=(R[2]-R[6])*k;e[2]=(R[3]-R[1])*k;}
static void ex(const double*v,double*R){double a=sqrt(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]);if(a<1e-9){double I[9]={1,0,0,0,1,0,0,0,1};memcpy(R,I,72);return;}double x=v[0]/a,y=v[1]/a,z=v[2]/a,c=cos(a),s=sin(a),t=1-c;double q[9]={t*x*x+c,t*x*y-s*z,t*x*z+s*y,t*x*y+s*z,t*y*y+c,t*y*z-s*x,t*x*z-s*y,t*y*z+s*x,t*z*z+c};memcpy(R,q,72);}
void run(const double*tgt,const double*hd,const double*u,double f,double z,double drag,double sag,const double*wind,int rep,int F,double*out){
 double R[9],w[3]={0,0,0},k=pow(2*M_PI*f,2),c=2*z*2*M_PI*f,dt=1./240,L=sqrt(u[0]*u[0]+u[1]*u[1]+u[2]*u[2])+1e-6,un[3]={u[0]/L,u[1]/L,u[2]/L},v[3],d[3],e[3],G[3],a[3],h[3],Q[9];memcpy(R,tgt,72);
 for(int q=0;q<rep;q++)for(int i=0;i<F;i++){for(int j=0;j<3;j++)v[j]=i>0?(hd[i*3+j]-hd[i*3-3+j])*60:(q>0&&F>1)?(hd[(F-1)*3+j]-hd[(F-2)*3+j])*60:0;
  for(int s=0;s<4;s++){for(int j=0;j<3;j++)d[j]=R[j*3]*un[0]+R[j*3+1]*un[1]+R[j*3+2]*un[2];lg(tgt+i*9,R,e);for(int j=0;j<3;j++)G[j]=(wind[i*3+j]-v[j])*drag;G[2]-=sag;
   a[0]=d[1]*G[2]-d[2]*G[1];a[1]=d[2]*G[0]-d[0]*G[2];a[2]=d[0]*G[1]-d[1]*G[0];for(int j=0;j<3;j++){a[j]+=k*e[j]-c*w[j];w[j]+=a[j]*dt;h[j]=w[j]*dt;}ex(h,Q);mul(Q,R,R);}
  memcpy(out+i*9,R,72);}}
