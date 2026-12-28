#include <stdio.h>
#include <string.h>
#include <math.h>
#include "hp_ctrl.h"
#include "hp_region.h"
static HpIn in; static HpCtrl c; static HpOut o; static HpPower pw; static int moved, bad;
#define DT 100
static void step(int n){ for(int i=0;i<n;i++){ in.t_ms+=DT; hp_step(&c,&in,&o); if(o.drum_dir||o.comp||o.fan_pct) moved=1; } }
static void sec(int s){ step(s*1000/DT); }
static void rst(uint32_t t0){ memset(&in,0,sizeof in); in.t_ms=t0; in.door_closed=1; in.door2=1; in.hp_switch_ok=1; in.filter_in=1; in.v_in=230; in.fan_rpm=2700; in.moist_pct=60;
 in.t_drum_in=30; in.t_cond=45; in.t_dis=60; in.t_hs=50; in.t_amb=23; in.t_drum_out=30; hp_init(&c,0); }
static void door(int d){ in.door_closed=in.door2=d; }
static void press(void){ in.start_pressed=1; step(3); in.start_pressed=0; step(3); }
static void go(void){ door(0); sec(4); door(1); sec(4); press(); }
static void ck(const char*n,int ok){ printf("%s %s (state %d err %d/%d)\n",ok?"PASS":"FAIL",n,c.state,c.error,c.err_detail); if(!ok) bad++; }
int main(){
 rst(1000); go(); ck("start",c.state==1);
 door(0); sec(5); door(1); moved=0; sec(600); ck("reclose 10 min still",!moved); press(); ck("press resumes",c.state==1);
 /* each stuck channel, door open 5 s then closed */
 for(int k=0;k<2;k++){ rst(1000); go(); sec(30); if(k)in.door_closed=0; else in.door2=0; step(1); ck(k?"ch2 stuck closed: stop in 1 step":"ch1 stuck closed: stop in 1 step",!o.drum_dir&&!o.comp);
  moved=0; sec(5); in.door_closed=in.door2=1; sec(60); ck(" ..no motion after reclose",!moved); press(); sec(5); ck(" ..start refused",!moved);
  /* quick opening 1 s: below 2 s mismatch window */
  rst(1000); go(); sec(30); if(k)in.door_closed=0; else in.door2=0; sec(1); in.door_closed=in.door2=1; moved=0; sec(60); ck(" ..1 s opening: no motion",!moved); press(); ck(" ..1 s opening: press refused (stuck channel unseen, 12-26 patch4)",c.state!=1&&!moved); door(0); sec(4); door(1); sec(4); press(); sec(5); printf("INFO  ..after full open/close with both channels good: state %d err %d/%d\n",c.state,c.error,c.err_detail); }
 /* other phases */
 rst(1000); go(); sec(30); c.state=ST_COOL; c.t_cool=in.t_ms; sec(5); door(0); sec(5); door(1); moved=0; sec(600); ck("cool phase reclose still",!moved);
 rst(1000); go(); sec(30); c.state=ST_CONFIRM; c.t_confirm=in.t_ms; sec(5); door(0); sec(5); door(1); moved=0; sec(600); ck("confirm phase reclose still",!moved);
 rst(1000); go(); c.state=ST_DONE; door(0); sec(5); door(1); moved=0; press(); sec(600); ck("done: reclose+press no motion until re-init",!moved);
 /* fault clear */
 rst(1000); go(); in.t_drum_in=NAN; sec(3); in.t_drum_in=30; sec(600); moved=0; sec(60); hp_init(&c,0); sec(600); ck("fault cleared: still",!moved);
 /* power return, button stuck, door cycled */
 rst(1000); go(); in.start_pressed=1; hp_init(&c,0); moved=0; sec(60); door(0); sec(5); door(1); sec(600); ck("power return, button stuck: still",!moved);
 /* time wrap */
 rst(0xFFFFFFFFu-20000u); go(); door(0); sec(20); door(1); moved=0; sec(60); ck("ms counter wrap: still",!moved);
 /* one-sample glitch */
 rst(1000); go(); sec(30); in.door2=0; step(1); in.door2=1; sec(5); printf("INFO 0.1 s glitch -> state %d\n",c.state);
 /* delay and remote through hp_region with an assumed glue: event -> 1-step start pulse */
 for(int k=0;k<4;k++){ rst(1000); door(0); sec(4); door(1); sec(4); hp_power_init(&pw,0); pw.wifi_on=1; if(k<2) hp_power_set_delay(&pw,0,in.t_ms,600000); else hp_power_arm_remote(&pw,in.t_ms,1);
  moved=0; for(int i=0;i<9000;i++){ if((k&1)&&i==1000)door(0); if((k&1)&&i==1050)door(1); hp_power_door(&pw,in.door_closed&&in.door2); int f=hp_power_step(&pw,0,in.t_ms,c.state==1); if(k>=2&&i==3000) f=hp_power_remote_start(&pw,in.t_ms,in.door_closed&&in.door2,c.state==ST_FAULT)==1; in.start_pressed=f; step(1);} 
  const char*n[]={"delay runs","delay, door cycled: still","remote runs","remote, door cycled: still"}; ck(n[k],(k&1)?!moved:moved); }
 printf("bad=%d\n",bad); }
