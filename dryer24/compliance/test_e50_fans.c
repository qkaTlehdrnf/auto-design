#include <stdio.h>
#include <string.h>
#include <math.h>
#include "hp_ctrl.h"
static HpIn in; static HpCtrl c; static HpOut o;
static void step(int n){for(int i=0;i<n;i++){in.t_ms+=100;hp_step(&c,&in,&o);}}
int main(){hp_param=HP_PARAM_7CC_PTS; for(int k=0;k<3;k++){memset(&in,0,sizeof in);memset(&hp_log,0,sizeof hp_log);in.t_ms=1000;in.hp_switch_ok=1;in.filter_in=1;in.v_in=230;in.fan_rpm=2700;in.moist_pct=60;in.t_drum_in=50;in.t_cond=55;in.t_dis=75;in.t_hs=78;in.t_amb=36;in.t_drum_out=35;hp_init(&c,0);step(40);in.door_closed=in.door2=1;step(40);in.start_pressed=1;step(3);in.start_pressed=0;step(3000);
 printf("run st%d comp%d fan%d drum%d aux%d ipm%d\n",c.state,o.comp,o.fan_pct,o.drum_dir,o.aux_fan,o.ipm_fan);
 if(k==1){in.t_cond=NAN;step(20);} if(k==2){in.t_drum_out=85;step(10);}
 in.t_drum_out=92;int m=0;step(1);printf(" E50 +0.1s: err%d comp%d fan%d drum%d aux%d ipm%d alarm%d\n",c.error,o.comp,o.fan_pct,o.drum_dir,o.aux_fan,o.ipm_fan,o.alarm_fire);
 for(int i=0;i<36000;i++){if(i==600)in.t_drum_out=60;step(1);if(o.fan_pct||o.drum_dir||o.comp||o.aux_fan||o.ipm_fan)m++;}printf(" 1시간 동안 움직인 칸 %d\n",m);}}
