#include <stdio.h>
#include "hp_region.h"
int main(){ HpPower p; uint32_t t=0xFFFFFFFFu-3600000u; hp_power_init(&p,1); hp_power_set_delay(&p,1,t,8u*3600000u); int f=hp_power_step(&p,1,t+1000,0); printf("wrap: 8h delay fires after 1 s? %d\n",f);
 hp_power_init(&p,0); hp_power_input(&p,1000); hp_power_step(&p,0,1000,1); hp_power_step(&p,0,2000,0); hp_power_step(&p,0,2000+16*60000,0); printf("fault stop, 16 min later powered=%d\n",p.powered);
 hp_power_init(&p,1); p.wifi_on=1; hp_power_set_delay(&p,1,1000,3600000); hp_power_arm_remote(&p,1000,1); printf("blocked remote=%d delay left=%u\n",hp_power_remote_start(&p,2000,1,1),p.t_delay_end); }
