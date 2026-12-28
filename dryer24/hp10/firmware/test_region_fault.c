#include <stdio.h>
#include <math.h>
#include "hp_region.h"
static int bad=0,n=0;
#define WANT(v,w,msg) do{ n++; if((v)!=(w)){ bad++; printf("틀림: %s 값 %d 기대 %d\n", msg, (int)(v), (int)(w)); } }while(0)
int main(){ HpPower p; uint32_t t=0xFFFFFFFFu-3600000u; hp_power_init(&p,1); hp_power_set_delay(&p,1,t,8u*3600000u); int f=hp_power_step(&p,1,t+1000,0); WANT(f,0,"시계 넘침: 1 s 뒤 예약 끝");
 int fired=0; for(uint32_t k=1;k<=9*3600;k+=10){ if(hp_power_step(&p,1,t+k*1000u,0)==1){fired=k;break;} } WANT(fired >= 28800 && fired < 28810, 1, "예약 8 h 끝 시각 (10 s 걸음이라 28801 s 가 첫 확인)");
 hp_power_init(&p,0); hp_power_input(&p,1000); hp_power_step(&p,0,1000,1); hp_power_fault(&p,1,1,40); hp_power_step(&p,0,2000,0); hp_power_fault(&p,1,1,40); hp_power_step(&p,0,2000+16*60000,0); WANT(p.powered,1,"E50 16분 뒤 켜짐");
 hp_power_init(&p,0); hp_power_input(&p,1000); hp_power_step(&p,0,1000,1); hp_power_fault(&p,1,0,70); hp_power_step(&p,0,2000+16*60000,0); WANT(p.powered,1,"고장 70 °C 켜짐"); hp_power_fault(&p,1,0,50); hp_power_step(&p,0,2000+17*60000,0); WANT(p.powered,1,"고장 50 °C 정지 직후 켜짐 (정지부터 15분)");
 hp_power_init(&p,1); p.wifi_on=1; hp_power_set_delay(&p,1,1000,3600000); hp_power_arm_remote(&p,1000,1); hp_power_fault(&p,1,0,30); WANT(p.remote_armed,0,"고장이 원격 허용 지움"); WANT(p.delay_on,0,"고장이 예약 지움");
 printf("지역 고장 시험 %d, 불합격 %d\n",n,bad); return bad!=0; }
