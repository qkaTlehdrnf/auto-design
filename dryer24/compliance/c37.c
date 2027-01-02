#include "rl78_app.h"
#include "to_inc.c"
static void arm(int st){ sk=-1;sep=0;hot2=0;om=0;ntc_ok_=1;cmp_ok=tco_ok=0;both=flk=0;gdl=0;spk=spc=0;reset();hotin=45;hotout=40; if(st){press();go(st==2?1500:600);} }
int main(void){
 for(int st=0;st<3;st++)for(int k=0;k<3;k++)for(int f=1;f<3;f++){arm(st);sk=k;sf=f;int n=0;for(;n<200000/DT&&app_code(&o)==0;n++)step();printf("상태 %d 센서 %s %s: %.2f s 뒤 코드 %d 압축기 %d 저장 %d\n",st,k==0?"입구":k==1?"출구":"화재",f==1?"끊김":"단락",n*DT*.001,app_code(&o),o.hp.comp,safe_log.ntc_lock);}
 for(int st=0;st<2;st++)for(int ns=1;ns<15;ns++){arm(st);hotout=97;for(int i=0;i<ns;i++)step();hotout=40;go(5);printf("97C %d점 상태 %d: %d 잠금 %d\n",ns,st,app_code(&o),hp_log.fire_lock);}
}
