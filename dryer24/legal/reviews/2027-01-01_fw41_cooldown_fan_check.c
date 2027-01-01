#include "hp_ctrl.c"
#include <stdio.h>
#include <string.h>
static HpCtrl c; static HpIn in; static HpOut o; static uint32_t t=1000; static float room=25,tc=50,moist=55,tin=42;
static void step(int door,int start){ t+=500; memset(&in,0,sizeof in); int r=o.comp;
 in.t_ms=t; in.t_amb=room; in.t_drum_in=r?tin:(tin>45?36:room); in.t_cond=r?tc:room+3; in.t_dis=r?68:room+4; in.t_drum_out=r?38:36-(c.state==ST_COOL?(t-c.t_cool)/60000.f:0); in.t_hs=50; in.v_in=230; in.fan_rpm=2800; in.filter_in=1; in.hp_switch_ok=1; in.moist_pct=moist; in.door_closed=in.door2=door; in.start_pressed=start;
 static int f; f=o.aux_fan?f+1:0; hp_aux_running(f>=20); hp_step(&c,&in,&o);}
static void run(const char*n,int prog,float rm,int mode){ room=rm; tc=50; moist=55; tin=42; s_room=s_room0=s_prev_cool=NAN; s_act=0; hp_log.amb_start=NAN; hp_log.aux_bad=0;
 for(int i=0;i<15000;i++) step(0,0); hp_init(&c,prog); for(int i=0;i<8;i++)step(0,0); for(int i=0;i<8;i++)step(1,0); for(int i=0;i<6;i++)step(1,1);
 printf("== %s\n",n); int ps=-1,pc=-1,pa=-1; uint32_t t0=t; 
 for(long i=0;i<2L*60*60*9;i++){ float m=(t-t0)/60000.f; moist=55-m*.4f; if(moist<0.1f)moist=mode==2?8:.1f; if(mode==2&&moist<8)moist=8; if(mode==1&&m>60)tc=64.6f; if(mode==3&&m>120)tin=52; step(1,0);
  if(c.state!=ps||o.comp!=pc||o.aux_fan!=pa){ static int k; if(c.state!=ps||o.aux_fan!=pa||mode!=3) printf(" %7.2f분 상태%d 압축기%d 팬%d %.1fHz 습%.1f\n",m,c.state,o.comp,o.aux_fan,o.comp_hz,moist);} ps=c.state;pc=o.comp;pa=o.aux_fan; if(c.state==ST_DONE||c.state==ST_IDLE||c.state==ST_FAULT||c.state==ST_CREASE){for(int j=0;j<20;j++)step(1,0);printf("   끝 상태%d 팬%d 에러%d\n",c.state,o.aux_fan,c.error);break;} } }
int main(){ printf("RUN%d CONF%d COOL%d DONE%d\n",ST_RUN,ST_CONFIRM,ST_COOL,ST_DONE); run("33C 면 습기 끝",PRG_COTTON,33,0); run("33C 섬세",PRG_DELICATE,33,0); run("25C 면",PRG_COTTON,25,0); run("25C 응축 64.6 팬",PRG_COTTON,25,1); run("33C 시간초과",PRG_COTTON,33,2); run("33C 입구 정지 반복",PRG_COTTON,33,3); return 0;}
