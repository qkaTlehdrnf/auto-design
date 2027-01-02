#include <math.h>
#include <stdlib.h>
/* 1차 사면체 명시적 적분. 회전은 걸음마다 이전 R 에서 극분해 한 번 갱신 */
void run(int ne,int nn,int ns,const double*x0,const int*E,const int*M,const int*ord,const int*ptr,const double*G,const double*V,const double*m,const double*mu,const double*la,const double*SY,const double*HP,double dt,double kc,double mf,double*u,double*v,double*ep,double*vmx,double*pmx,double*out){
 double*fe=calloc(ne*12L,8),*Cp=calloc(ne*6L,8);
 for(int it=0;it<ns;it++){
  #pragma omp parallel for schedule(static)
  for(int e=0;e<ne;e++){ if(ep[e]>=9)continue; double F[9]={1,0,0,0,1,0,0,0,1},R[9]; const double*g=G+12L*e;
   for(int a=0;a<4;a++){const double*q=u+3L*E[4L*e+a]; for(int i=0;i<3;i++)for(int j=0;j<3;j++)F[3*i+j]+=q[i]*g[3*a+j];}
   double J=F[0]*(F[4]*F[8]-F[5]*F[7])-F[1]*(F[3]*F[8]-F[5]*F[6])+F[2]*(F[3]*F[7]-F[4]*F[6]);
   if(M[e]==1&&(ep[e]>0.6||J<0.25)){ep[e]=10;for(int i=0;i<12;i++)fe[12L*e+i]=0;continue;} /* 찢어짐: 소성 변형 0.6 넘으면 지움 */
   for(int i=0;i<9;i++)R[i]=F[i];
   for(int k=0;k<3;k++){ double c0=R[4]*R[8]-R[5]*R[7],c1=R[5]*R[6]-R[3]*R[8],c2=R[3]*R[7]-R[4]*R[6],d=1/(R[0]*c0+R[1]*c1+R[2]*c2);
    double I[9]={c0*d,c1*d,c2*d,(R[2]*R[7]-R[1]*R[8])*d,(R[0]*R[8]-R[2]*R[6])*d,(R[1]*R[6]-R[0]*R[7])*d,(R[1]*R[5]-R[2]*R[4])*d,(R[2]*R[3]-R[0]*R[5])*d,(R[0]*R[4]-R[1]*R[3])*d};
    for(int i=0;i<9;i++)R[i]=.5*(R[i]+I[i]); }
   double U[9]; for(int i=0;i<3;i++)for(int j=0;j<3;j++)U[3*i+j]=R[i]*F[j]+R[3+i]*F[3+j]+R[6+i]*F[6+j];
   int k=M[e]; double gm=mu[k],*p0=Cp+6L*e,ex[6]={U[0]-1-p0[0],U[4]-1-p0[1],U[8]-1-p0[2],.5*(U[1]+U[3])-p0[3],.5*(U[5]+U[7])-p0[4],.5*(U[2]+U[6])-p0[5]},s[6];
   double tr=ex[0]+ex[1]+ex[2],q=tr/3,pr=(la[k]+2*gm/3)*tr; for(int i=0;i<6;i++)s[i]=2*gm*(ex[i]-(i<3?q:0));
   double vm=sqrt(1.5*(s[0]*s[0]+s[1]*s[1]+s[2]*s[2]+2*(s[3]*s[3]+s[4]*s[4]+s[5]*s[5]))),y=SY[k]+HP[k]*ep[e];
   if(vm>y){double dp=(vm-y)/(3*gm+HP[k]),fa=1.5*dp/vm,sc=1-3*gm*dp/vm; ep[e]+=dp; for(int i=0;i<6;i++){p0[i]+=fa*s[i];s[i]*=sc;} vm=y+HP[k]*dp;}
   if(vm>vmx[e])vmx[e]=vm; for(int i=0;i<3;i++)if(pr+s[i]>pmx[e])pmx[e]=pr+s[i];
   double S[9]={s[0]+pr,s[3],s[5],s[3],s[1]+pr,s[4],s[5],s[4],s[2]+pr},P[9];
   for(int i=0;i<3;i++)for(int j=0;j<3;j++)P[3*i+j]=(R[3*i]*S[j]+R[3*i+1]*S[3+j]+R[3*i+2]*S[6+j])*V[e];
   for(int a=0;a<4;a++)for(int i=0;i<3;i++)fe[12L*e+3*a+i]=P[3*i]*g[3*a]+P[3*i+1]*g[3*a+1]+P[3*i+2]*g[3*a+2]; }
  double fc=0,pz=0,mt=0;
  #pragma omp parallel for schedule(static) reduction(+:fc,pz,mt)
  for(int n=0;n<nn;n++){ double f[3]={0,0,0}; for(int q=ptr[n];q<ptr[n+1];q++){const double*w=fe+3L*ord[q]; f[0]-=w[0];f[1]-=w[1];f[2]-=w[2];}
   double z=x0[3L*n+2]+u[3L*n+2],*vn=v+3L*n;
   if(z<0){double c=-kc*m[n]*z; f[2]+=c; fc+=c; double vt=sqrt(vn[0]*vn[0]+vn[1]*vn[1])+1e-9,fr=fmin(mf*c,m[n]*vt/dt); f[0]-=fr*vn[0]/vt; f[1]-=fr*vn[1]/vt;}
   for(int i=0;i<3;i++){vn[i]+=dt*f[i]/m[n]; u[3L*n+i]+=dt*vn[i];} pz+=m[n]*vn[2]; mt+=m[n]; }
  if(it%200==0){double*o=out+3L*(it/200);o[0]=it*dt;o[1]=fc;o[2]=pz/mt;} }
 free(fe);free(Cp);}
