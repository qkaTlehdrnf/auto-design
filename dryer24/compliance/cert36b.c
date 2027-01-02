// 352절. 쓰는 법: 41판 초안 36 묶음에서 sed "s/^int main(void) {$/int main_out(void) {/" test_outntc.c > to_inc.c 뒤 test_all.sh 의 test_outntc 줄과 같은 파일로 빌드
#include "rl78_app.h"
#include "to_inc.c"
static void arm(int st){ sk=-1;sep=0;hot2=0;om=0;ntc_ok_=1;cmp_ok=tco_ok=0;both=flk=0;gdl=0;reset();hotin=45;hotout=40; if(st){press();go(600);} }
int main(void){
  for(int st=0;st<2;st++) for(int ns=1;ns<11;ns*=3){ arm(st); hotout=97; for(int i=0;i<ns;i++)step(); hotout=40; go(5); printf("healthy, state %d, both 97C %d samples: %d lock %d\n",st,ns,app_code(&o),hp_log.fire_lock);}
  for(int k=1;k<3;k++){ arm(1); sk=k;sf=1;go(8);int c0=app_code(&o);sk=-1;plug();go(20);int c1=app_code(&o);door=0;go(4);door=1;go(2);long on=0;btn=1;go(.2f);btn=0;for(int z=0;z<60000/DT;z++){step();on+=o.hp.comp||o.hp.drum_dir||o.hp.fan_pct;} printf("recovered, power return %d->%d, door+start: on %ld code %d\n",c0,c1,on,app_code(&o)); }
}
