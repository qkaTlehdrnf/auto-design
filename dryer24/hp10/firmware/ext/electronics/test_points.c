#include <stdio.h>
#include <string.h>
#include <math.h>
#include "hp_ctrl.h"
static HpCtrl c;static HpIn in;static HpOut o;static uint32_t t;static int bad,fail;
static void go(int s){uint32_t e=t+s*1000;for(;t<e;){t+=2000;in.t_ms=t;hp_step(&c,&in,&o);if(o.comp){int k=0;for(int i=0;i<6;i++)k|=o.comp_hz==hp_param.hz_pts[i];bad+=!k;}}}
static void ck(const char*n,float want,float got){int ok=fabsf(got-want)<.1f;fail+=!ok;printf("%-40s %.1f (기대 %.1f) %s\n",n,got,want,ok?"합격":"불합격");}
static void press(void){in.start_pressed=0;go(4);in.start_pressed=1;go(4);in.start_pressed=0;}
int main(){
 /* 모든 점의 1배·2배가 모드에서 5 % 이상 떨어졌나 */
 const float M[]={52.6f,53,60,61,69.9f,74.8f};for(int i=0;i<6;i++)for(int k=1;k<3;k++)for(int j=0;j<6;j++){float f=HP_PARAM_7CC_PTS.hz_pts[i]*k;if(fabsf(f-M[j])/M[j]<.05f){fail++;printf("모드에 가까움 %.1f x%d\n",f/k,k);}}
 hp_param=HP_PARAM_7CC_PTS;hp_init(&c,0);in.door2=255;in.hp_switch_ok=in.filter_in=1;in.moist_pct=60;in.t_drum_in=40;in.t_cond=45;in.t_dis=60;in.t_drum_out=30;in.t_hs=50;in.t_amb=23;in.v_in=230;
 go(4);in.door_closed=1;press();go(700);ck("데우기",HP_PARAM_7CC_PTS.hz_warm,o.comp_hz);/* 운전 중 센서는 방보다 4 K 높고 펌웨어는 3 K 를 뺌 */in.t_amb=39;go(4);ck("운전 중 더워지면 표시",6,o.warn_hot);in.t_amb=23;go(200);in.t_cond=61;go(700);in.t_cond=58;go(4000);ck("응축 60 C 넘긴 뒤",45,o.comp_hz);
 in.t_cond=62.6f;go(20);ck("응축 62.6 C",32.6f,o.comp_hz);in.t_cond=65;go(20);ck("응축 65 C",28.2f,o.comp_hz);in.t_cond=58;go(4000);ck("식은 뒤",45,o.comp_hz);
 in.t_amb=NAN;go(20);ck("실내 NTC 고장",28.2f,o.comp_hz);ck("  오류 번호",17,o.err_detail);ck("  계속 운전",ST_RUN,o.state);in.door_closed=0;in.t_amb=36;go(4000);/* 60분 쉰 뒤의 시작 */{const float k1=in.t_cond,k2=in.t_dis;in.t_cond=in.t_dis=36;/* 식은 기계 */hp_init(&c,0);go(4);in.door_closed=1;press();go(60);in.t_cond=k1;in.t_dis=k2;}/* 최대 운전 240 분에 안 걸리게 새로 시작 */in.t_amb=36;go(1000);ck("실내 36 C (32판)",45.0f,o.comp_hz);ck("  보조 팬 고속",2,o.aux_fan);ck("  고온 표시 (시작부터)",5,o.warn_hot);for(int k=1;k<=5;k++){in.t_cond=66.1f;go(4);if(k==1)ck("  응축 66.1 C 압축기 정지",0,o.comp);in.t_cond=55;go(200);if(k==1)ck("  3 분 뒤 다시 기동",1,o.comp);}
 ck("  5번째 정지면 식힘으로 끝 (덜 마름 표시)",3,o.error);go(200);ck("  끝남",ST_DONE,o.state);in.door_closed=0;go(4);hp_init(&c,0);in.t_amb=23;in.door_closed=1;press();in.t_amb=23;go(400);ck("23 C 로 돌아오면 고온 표시 꺼짐",0,o.warn_hot);
 in.t_hs=96;go(20);ck("IPM 96 C",28.2f,o.comp_hz);in.t_hs=50;go(4000);
 in.door_closed=0;go(10);in.door_closed=1;go(60);ck("문 닫기만 하면 정지 유지 (드럼)",0,o.drum_dir);ck("  압축기",0,o.comp);press();go(10);ck("  새로 누르면 운전",ST_RUN,o.state);
 in.tank_full=1;go(10);in.tank_full=0;go(60);ck("물통만 비우면 정지 유지",ST_PAUSE_TANK,o.state);press();ck("  새로 누르면 운전",ST_RUN,o.state);

 /* 문 채널 */ in.door2=1;in.door_closed=in.door2=0;hp_init(&c,0);go(4);in.door_closed=in.door2=1;go(4);press();ck("두 채널 정상 시작",ST_RUN,o.state);
 in.door_closed=in.door2=0;go(10);in.door_closed=1;go(10);ck("멈춘 뒤 살짝 닫음: 안 잠김",ST_PAUSE_DOOR,o.state);in.door_closed=0;go(4);in.door_closed=in.door2=1;go(10);press();go(4);ck("  다시 여닫고 누르면 운전",ST_RUN,o.state);
 in.door_closed=0;go(6);ck("운전 중 걸쇠만 열림 (문을 살짝 엶): 멈추고 안 잠김",ST_PAUSE_DOOR,o.state);ck("  드럼 정지",0,o.drum_dir);in.door2=0;go(6);in.door_closed=in.door2=1;go(10);press();go(4);ck("  활짝 여닫고 누르면 운전",ST_RUN,o.state);
 in.door2=0;go(6);ck("운전 중 홀만 열림: E29 잠금",ST_FAULT,o.state);ck("  드럼 정지",0,o.drum_dir);
 printf("정한 점 밖 %d, 불합격 %d\n",bad,fail);return bad||fail;}
