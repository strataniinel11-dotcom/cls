/* A cloak made of C chains of 3 bones around the body. Verlet points that want their drawn shape, trail in the air, rest on legs and ground.
   All positions in studs, z up. 4 substeps per frame. */
#include <math.h>
#include <string.h>
#define MC 12
typedef double V3[3];
static void rm(const double*R,const double*v,double*o){for(int i=0;i<3;i++)o[i]=R[i*3]*v[0]+R[i*3+1]*v[1]+R[i*3+2]*v[2];}
static double len(const double*a){return sqrt(a[0]*a[0]+a[1]*a[1]+a[2]*a[2]);}
static void swing(const double*a,const double*b,const double*v,double*o){ /* turn v by the smallest turn that takes a to b */
 double A[3],B[3],k[3],la=len(a)+1e-9,lb=len(b)+1e-9,c=0;for(int i=0;i<3;i++){A[i]=a[i]/la;B[i]=b[i]/lb;c+=A[i]*B[i];}
 k[0]=A[1]*B[2]-A[2]*B[1];k[1]=A[2]*B[0]-A[0]*B[2];k[2]=A[0]*B[1]-A[1]*B[0];double d=k[0]*v[0]+k[1]*v[1]+k[2]*v[2],q=1/(1+c+1e-6);
 o[0]=v[0]*c+k[1]*v[2]-k[2]*v[1]+k[0]*d*q;o[1]=v[1]*c+k[2]*v[0]-k[0]*v[2]+k[1]*d*q;o[2]=v[2]*c+k[0]*v[1]-k[1]*v[0]+k[2]*d*q;}
/* C chains, order around the body. off[C][3][3] rest bone vectors. root[F][C][3] top points, G[F][9] frame the drawn shape hangs in,
   col[F][K][4] leg points with radius, slack[K][2]: spare. ctr[F][3] middle of the hips. gnd[F] ground height. acc[F][3] wind push, blow[F] push away from the middle, lift[F] push up. */
void cloak(int F,int C,int K,int rep,const double*off,const double*root,const double*G,const double*col,const double*ctr,const double*gnd,const double*acc,const double*blow,const double*lift,const double*fq,double zeta,double drag,double ext,double marg,const double*azm,const double*dwn,double*out){
 V3 x[MC][4],p[MC][4];double L[MC][3],D[MC];const int S=4;const double dt=1./60/S;
 for(int c=0;c<C;c++)for(int j=0;j<3;j++)L[c][j]=len(off+(c*3+j)*3);
 for(int c=0;c<C;c++){memcpy(x[c][0],root+c*3,24);for(int j=0;j<3;j++){double d[3];rm(G,off+(c*3+j)*3,d);for(int i=0;i<3;i++)x[c][j+1][i]=x[c][j][i]+d[i];}for(int j=0;j<4;j++)memcpy(p[c][j],x[c][j],24);}
 for(int c=0;c<C;c++){int e=(c+1)%C;double s=0;for(int j=0;j<3;j++){double a=0;for(int i=0;i<3;i++){double d=x[c][j+1][i]-x[e][j+1][i];a+=d*d;}s=sqrt(a);if(j==2)D[c]=s;}}
 double rl[MC][4];for(int c=0;c<C;c++){int e=(c+1)%C;for(int j=0;j<4;j++){double a=0;for(int i=0;i<3;i++){double d=x[c][j][i]-x[e][j][i];a+=d*d;}rl[c][j]=sqrt(a);}}
 int pre=60;
 for(int q=0;q<rep;q++)for(int f=(q==0?-pre:0);f<F;f++){int f1=f<0?0:f,f0=f<=0?(q>0?F-1:0):f-1;
  double jump[3]={0,0,0};if(q>0&&f==0){for(int i=0;i<3;i++)jump[i]=root[i]-(root[(F-1)*C*3+i]+(root[(F-1)*C*3+i]-root[(F-2)*C*3+i]));for(int c=0;c<C;c++)for(int j=0;j<4;j++)for(int i=0;i<3;i++){x[c][j][i]+=jump[i];p[c][j][i]+=jump[i];}}
  for(int s=1;s<=S;s++){double u=(double)s/S;
   #define MX(A,n,k) ((A)[f0*(n)+(k)]+((A)[f1*(n)+(k)]-(A)[f0*(n)+(k)])*u + ((q>0&&f==0)?jump[(k)%3]*(1-u):0))
   double R[9],o[3],g=gnd[f0]+(gnd[f1]-gnd[f0])*u;for(int i=0;i<9;i++)R[i]=G[f0*9+i]+(G[f1*9+i]-G[f0*9+i])*u;for(int i=0;i<3;i++)o[i]=MX(ctr,3,i);
   double W[3];for(int i=0;i<3;i++)W[i]=acc[f1*3+i];
   for(int c=0;c<C;c++){double was[3];memcpy(was,x[c][0],24);for(int i=0;i<3;i++){p[c][0][i]=x[c][0][i];x[c][0][i]=MX(root,C*3,c*3+i);}
    double pv[3]={0,0,0};
    for(int j=1;j<4;j++){const double*r=off+(c*3+j-1)*3;double a[3],b[3],t[3];rm(R,r,a);
     if(j>1){double r0[3],d0[3];rm(R,off+(c*3+j-2)*3,r0);for(int i=0;i<3;i++)d0[i]=x[c][j-1][i]-x[c][j-2][i];swing(r0,d0,a,b);}else memcpy(b,a,24);
     double w=2*M_PI*fq[j-1],mixp=j==1?0:.62,h[3]={x[c][j][0]-o[0],x[c][j][1]-o[1],0},hl=sqrt(h[0]*h[0]+h[1]*h[1])+1e-6,lv=(double)j/3;
     for(int i=0;i<3;i++){t[i]=x[c][j-1][i]+a[i]*(1-mixp)+b[i]*mixp;double v=(x[c][j][i]-p[c][j][i])/dt,vr=(x[c][j-1][i]-p[c][j-1][i])/dt;
      double A=w*w*(t[i]-x[c][j][i])-2*zeta*w*(v-vr)-drag*lv*v+W[i]*lv+(i<2?h[i]/hl*blow[f1]*lv:lift[f1]*lv);double v2=v+A*dt;{double dv=v2-vr;if(dv>55)dv=55;if(dv<-55)dv=-55;v2=vr+dv;}double nx=x[c][j][i]+v2*dt;p[c][j][i]=x[c][j][i];x[c][j][i]=nx;}
    }}
   for(int it=0;it<5;it++){
    for(int c=0;c<C;c++){int e=(c+1)%C;for(int j=1;j<4;j++){double d[3],l=0;for(int i=0;i<3;i++){d[i]=x[e][j][i]-x[c][j][i];l+=d[i]*d[i];}l=sqrt(l)+1e-9;double lo=rl[c][j]*.62,hi=rl[c][j]*1.22,k=l<lo?lo:l>hi?hi:l;for(int i=0;i<3;i++){double m=d[i]*(l-k)/l*.5*.35;x[c][j][i]+=m;x[e][j][i]-=m;}}}
    /* neighbours stay in order around the body */
    for(int c=0;c<C;c++){int e=(c+1)%C;const double*r0=root+(f1*C+c)*3,*r1=root+(f1*C+e)*3;double t[3],l=0;for(int i=0;i<3;i++){t[i]=r1[i]-r0[i];l+=t[i]*t[i];}l=sqrt(l)+1e-9;for(int j=1;j<4;j++){double s_=0;for(int i=0;i<3;i++)s_+=(x[e][j][i]-x[c][j][i])*t[i]/l;double mn=rl[c][j]*.55;if(s_<mn){double m=(mn-s_)*.5;for(int i=0;i<3;i++){double q_=t[i]/l*m;x[e][j][i]+=q_;p[e][j][i]+=q_*.9;x[c][j][i]-=q_;p[c][j][i]-=q_*.9;}}}}
    /* legs push the cloth outward: every leg point has to stay behind every patch of cloth */
    for(int k=0;k<K;k++){double P[3],rad=col[f1*K*4+k*4+3]+marg;for(int i=0;i<3;i++)P[i]=col[f0*K*4+k*4+i]+(col[f1*K*4+k*4+i]-col[f0*K*4+k*4+i])*u+((q>0&&f==0)?jump[i]*(1-u):0);
     for(int c=0;c<C;c++){int e=(c+1)%C;for(int j=1;j<4;j++){double*n[4]={x[c][j-1],x[e][j-1],x[c][j],x[e][j]},E=j==3?1+ext/L[c][2]:1,a=.5,v=.5,X[3],eu[3],ev[3],N[3];int ok=1;
      for(int z=0;z<3;z++){for(int i=0;i<3;i++){X[i]=(n[0][i]*(1-a)+n[1][i]*a)*(1-v)+(n[2][i]*(1-a)+n[3][i]*a)*v;eu[i]=(n[1][i]-n[0][i])*(1-v)+(n[3][i]-n[2][i])*v;ev[i]=(n[2][i]-n[0][i])*(1-a)+(n[3][i]-n[1][i])*a;}
       double d[3]={P[0]-X[0],P[1]-X[1],P[2]-X[2]},uu=eu[0]*eu[0]+eu[1]*eu[1]+eu[2]*eu[2],vv=ev[0]*ev[0]+ev[1]*ev[1]+ev[2]*ev[2],uv=eu[0]*ev[0]+eu[1]*ev[1]+eu[2]*ev[2],du=d[0]*eu[0]+d[1]*eu[1]+d[2]*eu[2],dv=d[0]*ev[0]+d[1]*ev[1]+d[2]*ev[2],D_=uu*vv-uv*uv;if(D_<1e-3*uu*vv||uu<1e-6){ok=0;break;}
       a+=(du*vv-dv*uv)/D_;v+=(dv*uu-du*uv)/D_;if(a<-1||a>2||v<-1||v>2){ok=0;break;}}
      if(!ok||a<-.08||a>1.08||v<-.08||v>E+.02)continue;a=a<0?0:a>1?1:a;v=v<0?0:v;
      for(int i=0;i<3;i++)X[i]=(n[0][i]*(1-a)+n[1][i]*a)*(1-v)+(n[2][i]*(1-a)+n[3][i]*a)*v;
      N[0]=ev[1]*eu[2]-ev[2]*eu[1];N[1]=ev[2]*eu[0]-ev[0]*eu[2];N[2]=ev[0]*eu[1]-ev[1]*eu[0];double nl=len(N)+1e-9;for(int i=0;i<3;i++)N[i]/=nl;
      double s_=(P[0]-X[0])*N[0]+(P[1]-X[1])*N[1]+(P[2]-X[2])*N[2],bul=.32*4*a*(1-a),need=s_+rad-bul;if(need<=0||s_>3.5)continue;if(need>.5)need=.5;
      double w[4]={(1-a)*(1-v),a*(1-v),(1-a)*v,a*v},sw=0;for(int i=j==1?2:0;i<4;i++)sw+=w[i]*w[i];if(sw<.04)sw=.04;double*o4[4]={p[c][j-1],p[e][j-1],p[c][j],p[e][j]};
      for(int i=j==1?2:0;i<4;i++)for(int z=0;z<3;z++){double m=N[z]*need*w[i]/sw*.6;n[i][z]+=m;o4[i][z]+=m*.92;}}}}
    for(int c=0;c<C;c++)for(int j=1;j<4;j++){double*a=x[c][j-1],*b=x[c][j],d[3];for(int i=0;i<3;i++)d[i]=b[i]-a[i];double l=len(d)+1e-9;for(int i=0;i<3;i++){double nb=a[i]+d[i]*L[c][j-1]/l;p[c][j][i]+=(nb-b[i])*.6;b[i]=nb;}
     {const double*A=azm+(f1*C+c)*3,*B=dwn+f1*3;double e[3],q0,q1,ch=0;for(int i=0;i<3;i++)e[i]=(b[i]-a[i])/L[c][j-1];q0=e[0]*A[0]+e[1]*A[1]+e[2]*A[2];q1=e[0]*B[0]+e[1]*B[1]+e[2]*B[2];if(q0<-.12){for(int i=0;i<3;i++)e[i]+=A[i]*(-.12-q0);ch=1;}if(q1<-.10){for(int i=0;i<3;i++)e[i]+=B[i]*(-.10-q1);ch=1;}
      {double tx[3]={A[1]*B[2]-A[2]*B[1],A[2]*B[0]-A[0]*B[2],A[0]*B[1]-A[1]*B[0]},q2=e[0]*tx[0]+e[1]*tx[1]+e[2]*tx[2],lm=.42;if(fabs(q2)>lm){double m=(q2>0?lm:-lm)-q2;for(int i=0;i<3;i++)e[i]+=tx[i]*m;ch=1;}}
      if(j>1){double h[3],ct=0;for(int i=0;i<3;i++){h[i]=(a[i]-x[c][j-2][i])/L[c][j-2];ct+=h[i]*e[i];}double le=len(e);if(ct<.17*le){for(int i=0;i<3;i++)e[i]+=h[i]*(.17*le-ct);ch=1;}}
      if(ch){double le=len(e)+1e-9;for(int i=0;i<3;i++){double nb=a[i]+e[i]/le*L[c][j-1];p[c][j][i]+=(nb-b[i])*.95;b[i]=nb;}}}
     double lo=g+.30;if(j==3){double dz=(b[2]-a[2])/L[c][2]*ext;if(dz<0)lo=g+.12-dz>g+.30?g+.12-dz:g+.30;}
     if(b[2]<lo){double wz=b[2],wx=b[0],wy=b[1];b[2]=lo;double hz=b[2]-a[2],hh=L[c][j-1]*L[c][j-1]-hz*hz;hh=hh>0?sqrt(hh):0;double ex=b[0]-a[0],ey=b[1]-a[1],el=sqrt(ex*ex+ey*ey);if(el<.3){ex+=b[0]-o[0];ey+=b[1]-o[1];el=sqrt(ex*ex+ey*ey)+1e-6;}b[0]=a[0]+ex/el*hh;b[1]=a[1]+ey/el*hh;p[c][j][0]+=(b[0]-wx)*.95;p[c][j][1]+=(b[1]-wy)*.95;p[c][j][2]+=(b[2]-wz);if(it==4)for(int i=0;i<2;i++)p[c][j][i]+=(x[c][j][i]-p[c][j][i])*.10;}}
   }}
  if(f>=0&&q==rep-1)for(int c=0;c<C;c++)memcpy(out+(f*C+c)*12,x[c],96);}
}
