#include <stdio.h>
#include "hp_region.h"
#include "panel_cmd.h"
#define CK(n,c) do{int v=(c);printf("%s %s\n",v?"합격":"불합격",n);bad+=!v;}while(0)
int main(void){int bad=0;HpPower p;const uint32_t M=60000u;uint8_t z[2]={0,0},o[2]={1,0};
 hp_power_init(&p,RG_NA);p.wifi_on=1;hp_power_arm_remote(&p,0,1);hp_power_arm_sched(&p,0,1);PanelCtx x={1,1,0,0,8,1};
 CK("0분 거절",!panel_cmd_ok(&x,PC_SCHEDULE,z,2)&&!hp_power_set_delay(&p,RG_NA,0,0)); CK("1분 받음",panel_cmd_ok(&x,PC_SCHEDULE,o,2));
 PanelCtx r={1,1,0,0,8,0}; CK("원격 허용만으로 예약 거절",!panel_cmd_ok(&r,PC_SCHEDULE,o,2)); PanelCtx s={1,0,0,0,8,1}; CK("예약 허용만으로 원격 거절",!panel_cmd_ok(&s,PC_REMOTE_START,0,0));
 hp_power_set_delay(&p,RG_NA,M,60*M); int f=hp_power_step(&p,RG_NA,61*M,0); CK("예약 발화 뒤 모두 지움",f==1&&!p.remote_armed&&!p.sched_armed&&!p.delay_on);
 hp_power_step(&p,RG_NA,62*M,1);hp_power_step(&p,RG_NA,300*M,0); CK("끝난 뒤 원격 재시작 거절",hp_power_remote_start(&p,301*M,1,0)==0);
 hp_power_init(&p,RG_NA);p.wifi_on=1;hp_power_arm_remote(&p,0,1);hp_power_set_delay(&p,RG_NA,0,600*M); int g=hp_power_remote_start(&p,M,1,0); CK("원격 시작이 예약을 지움",g==1&&!p.delay_on); CK("뒤에 다시 발화 안 함",hp_power_step(&p,RG_NA,600*M,0)==0);
 for(int l=1;l<3;l++){PanelCtx y={1,1,0,(uint8_t)l,8,1};CK("점검 중 거절",!panel_cmd_ok(&y,PC_SCHEDULE,o,2)&&!panel_cmd_ok(&y,PC_COURSE,o,1)&&!panel_cmd_ok(&y,PC_REMOTE_START,0,0)&&!panel_cmd_ok(&y,PC_TIMED,o,2));}
 printf("불합격 %d\n",bad);return bad;}
