#include <stdio.h>
#include <string.h>
#include <math.h>
#include "hp_ctrl.h"
static HpCtrl c;static HpIn in;static HpOut o;static uint32_t t;static int bad,fail;
static void go(int s){uint32_t e=t+s*1000;for(;t<e;){t+=2000;in.t_ms=t;hp_step(&c,&in,&o);if(o.comp){int k=0;for(int i=0;i<6;i++)k|=o.comp_hz==hp_param.hz_pts[i];bad+=!k;}}}
static void ck(const char*n,float want,float got){int ok=fabsf(got-want)<.1f;fail+=!ok;printf("%-40s %.1f (기대 %.1f) %s\n",n,got,want,ok?"합격":"불합격");}
static void press(void){in.start_pressed=0;go(4);in.start_pressed=1;go(4);in.start_pressed=0;}
extern HpLog hp_log;
int main(){
 /* 모든 점의 1배·2배가 모드에서 5 % 이상 떨어졌나 */
 const float M[]={52.6f,53,60,61,69.9f,74.8f};for(int i=0;i<6;i++)for(int k=1;k<3;k++)for(int j=0;j<6;j++){float f=HP_PARAM_7CC_PTS.hz_pts[i]*k;if(fabsf(f-M[j])/M[j]<.05f){fail++;printf("모드에 가까움 %.1f x%d\n",f/k,k);}}
 hp_param=HP_PARAM_7CC_PTS;hp_init(&c,0);in.door2=255;in.hp_switch_ok=in.filter_in=1;in.moist_pct=60;in.t_drum_in=40;in.t_cond=45;in.t_dis=60;in.t_drum_out=30;in.t_hs=50;in.t_amb=23;in.v_in=230;

 #define ST(p) in.t_cond=45;in.tank_full=0;in.hp_switch_ok=1;in.door_closed=in.door2=0;hp_log=(HpLog){0};hp_init(&c,p);go(4);in.door_closed=in.door2=1;go(4);press();go(400)
 in.door2=0;
 ST(0);ck("운전 중 압축기",1,o.comp);in.tank_full=1;go(4);ck("물통 정지",ST_PAUSE_TANK,o.state);ck("  송풍",60,o.fan_pct);in.hp_switch_ok=0;go(6);ck("  2 s 뒤 고압 열림: 잠금",1,hp_log.hps_lock);
 ST(0);in.moist_pct=0;for(int k=0;k<4000&&o.state!=ST_COOL;k++)go(2);ck("정상 식힘",ST_COOL,o.state);in.hp_switch_ok=0;go(6);ck("  2 s 뒤 고압 열림: 잠금",1,hp_log.hps_lock);in.moist_pct=60;
 ST(0);in.hp_switch_ok=1;in.door_closed=in.door2=0;go(4);in.hp_switch_ok=0;go(6);ck("문 열어 멈춘 직후 고압 열림: 잠금",1,hp_log.hps_lock);
 ST(0);go(100);/* 정전, 스위치는 수동 복귀라 열린 채 */in.hp_switch_ok=0;in.door_closed=in.door2=0;t=0;hp_init(&c,0);printf("hot %d\n",hp_log.comp_hot);go(4);in.door_closed=in.door2=1;go(4);press();go(400);printf("정전 뒤 열린 스위치: 오류 %d 세부 %d (E35=%d, E36=%d)\n",o.error,o.err_detail,ERRD_HPS_STUCK,ERRD_HPS_WIRING);
 printf("불합격 %d\n",fail);return 0;}
