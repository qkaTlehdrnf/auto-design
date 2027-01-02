// 352절. 쓰는 법: 41판 초안 36 묶음에서 sed "s/^int main(void) {$/int main_out(void) {/" test_outntc.c > to_inc.c 뒤 test_all.sh 의 test_outntc 줄과 같은 파일로 빌드
#include "rl78_app.h"
static void sp_step(AppIn* i);
static int spk, spn; static float spv;

#include "to_inc.c"

/* spike: wrap step() by altering hot2 path is not enough; use sep/hot2 for one step */
static void arm(int st){ sk=-1;sep=0;hot2=0;om=0;ntc_ok_=1;cmp_ok=tco_ok=0;both=flk=0;gdl=0;reset();hotin=45;hotout=40; if(st){press();go(600);} }
int main(void){
  printf("DT %d\n",(int)DT);
  /* 1. outlet dead (sk=1), fire NTC jumps to hv for N samples */
  for(int st=0;st<2;st++) for(int k=1;k<3;k++) for(int ns=1;ns<=40;ns=ns<4?ns+1:ns*2){ arm(st); sk=k;sf=1;go(st?8:2); int c0=app_code(&o); sep=1;hot2=97;for(int i=0;i<ns;i++)step();hot2=40;go(5);
    printf("state %d, broken %s, other spikes 97C %d samples: before %d after %d lock %d\n",st,k==1?"out":"fire",ns,c0,app_code(&o),hp_log.fire_lock);}
  /* 2. E12 then sensor recovers: reservation / start / power return */
  for(int k=1;k<3;k++) for(int ac=0;ac<5;ac++){ arm(0); if(ac==0){gdl=30;press();gdl=0;go(60);} else {press();go(600);}
    sk=k;sf=1;go(8);int c0=app_code(&o); long on=0;
    #define W(sec) for(int z=0;z<(int)((sec)*1000/DT);z++){step();on+=o.hp.comp||o.hp.drum_dir||o.hp.fan_pct;}
    if(ac==0||ac==1){sk=-1;W(1900)}
    if(ac==2){sk=-1;W(5) btn=1;W(.2f) btn=0;W(30)}
    if(ac==3){sk=-1;plug();W(30)}
    if(ac==4){sk=-1;door=0;W(4) door=1;W(5) btn=1;W(.2f) btn=0;W(30)}
    const char*A[]={"reserved, broke while waiting, recovered","recovered, nothing pressed 30 min","recovered, start","recovered, power return","recovered, door, start"};
    printf("%s: %s: code %d -> %d, on cycles %ld\n",k==1?"out":"fire",A[ac],c0,app_code(&o),on);}
}
