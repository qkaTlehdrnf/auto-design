#include <stdio.h>
#include <string.h>
#include <math.h>
#include "hp_ctrl.h"
static HpIn in; static HpCtrl c; static HpOut o; static int moved,comp,bad;
static void step(int n){for(int i=0;i<n;i++){in.t_ms+=100;hp_step(&c,&in,&o);if(o.drum_dir||o.fan_pct)moved=1;if(o.comp)comp=1;}}
static void sec(int s){step(s*10);}
static void sig(void){memset(&in,0,sizeof in);in.t_ms=1000;in.door_closed=in.door2=1;in.hp_switch_ok=1;in.filter_in=1;in.v_in=230;in.fan_rpm=2700;in.moist_pct=60;in.t_drum_in=50;in.t_cond=55;in.t_dis=75;in.t_hs=50;in.t_amb=23;in.t_drum_out=35;}
static void door(int d){in.door_closed=in.door2=d;}
static void press(void){in.start_pressed=1;step(3);in.start_pressed=0;step(3);}
static void go(void){door(0);sec(4);door(1);sec(4);press();}
static void rst(void){sig();memset(&hp_log,0,sizeof hp_log);hp_init(&c,0);go();sec(300);}
static void ck(const char*n,int ok){printf("%s %s (st %d err %d/%d fan %d drum %d comp %d lock %d/%d fire %d)\n",ok?"PASS":"FAIL",n,c.state,c.error,c.err_detail,o.fan_pct,o.drum_dir,o.comp,hp_log.hps_lock,hp_log.fire_lock,o.alarm_fire);if(!ok)bad++;}
int main(){ hp_param=HP_PARAM_7CC_PTS;
 rst(); ck("running",o.comp&&c.state==1);
 in.hp_switch_ok=0; step(8); ck("E35 latch, cooling",hp_log.hps_lock&&!o.comp&&c.err_detail==35&&o.fan_pct==60);
 in.hp_switch_ok=1; comp=0; sec(3600); ck("after cooling stopped, switch closed no restart",!comp&&c.state==6&&!o.fan_pct);
 go(); ck("start refused while locked",c.state==6&&!o.comp); hp_init(&c,0); sec(2); go(); ck("power cycle keeps lock",c.state==6&&c.err_detail==35);
 in.hp_switch_ok=0; ck("service clear refused if open",!hp_service_clear_hps(0)&&hp_log.hps_lock);
 in.hp_switch_ok=1; hp_service_clear_hps(1); moved=comp=0; sec(600); ck("clear: still",!moved&&!comp); hp_init(&c,0); sec(60); ck("clear+init: still",!moved&&!comp); go(); sec(300); ck("then start works",o.comp);
 rst(); in.hp_switch_ok=0; step(3); in.hp_switch_ok=1; sec(5); ck("0.3 s glitch no latch",!hp_log.hps_lock);
 rst(); in.hp_switch_ok=0; step(2); in.t_dis=200; step(3); in.t_dis=90; sec(15); ck("switch opens with discharge trip: should be E35+lock",hp_log.hps_lock&&c.err_detail==35);
 rst(); in.hp_switch_ok=0; in.t_cond=70; sec(15); ck("switch opens with Tc>=limit same step: should be E35+lock",hp_log.hps_lock&&c.err_detail==35);
 rst(); in.hp_switch_ok=0; step(2); hp_init(&c,0); sec(5); go(); ck("open then power loss: refused",c.state==6&&!o.comp);
 rst(); in.t_cond=NAN; step(3); ck("cond NTC fault: cooling",o.fan_pct==60&&!o.comp); in.t_cond=55; in.t_drum_out=NAN; sec(5); ck("..drum-out NTC lost in cooling: fan off",!o.fan_pct);
 rst(); in.t_cond=NAN; step(3); in.t_drum_out=95; step(1); ck("..fire in cooling: all off, E50",!o.fan_pct&&!o.drum_dir&&c.error==4&&o.alarm_fire);
 rst(); in.t_cond=NAN; step(3); in.t_hs=110; step(1); ck("..IPM hot in cooling: all off",!o.fan_pct);
 rst(); in.t_cond=NAN; step(3); in.door2=0; step(1); ck("..door opens in cooling: off",!o.fan_pct&&!o.drum_dir); in.door2=1; moved=0; sec(600); ck("..reclose: still",!moved);
 rst(); in.t_cond=NAN; sec(3600); in.t_cond=55; ck("cooled then FAULT",c.state==6); in.t_drum_out=95; sec(2); ck("fire AFTER fault stop: E50 alarm",c.error==4&&o.alarm_fire);
 rst(); in.t_hs=110; step(2); in.t_hs=60; in.t_drum_out=95; sec(2); ck("fire after IPM fault stop: E50 alarm",c.error==4&&o.alarm_fire);
 rst(); hp_init(&c,0); in.t_drum_out=95; sec(2); ck("hot drum after power return (idle): E50 alarm",c.error==4&&o.alarm_fire);
 rst(); door(0); sec(1); in.t_drum_out=95; sec(1); ck("fire while door paused: E50",c.error==4);
 rst(); in.t_drum_out=95; step(1); ck("fire: all off",!o.fan_pct&&!o.drum_dir&&!o.comp&&o.alarm_fire); hp_init(&c,0); step(1); in.t_drum_out=30; go(); ck("fire lock + alarm after power cycle",c.error==4&&!o.comp&&o.alarm_fire);
 rst(); in.t_drum_out=NAN; step(1); ck("drum-out NTC: all off",!o.fan_pct);
 rst(); in.door2=0; sec(3); ck("mismatch: all off E29",!o.fan_pct&&c.err_detail==29);
 rst(); door(0); sec(5); in.door_closed=1; sec(5); moved=0; press(); sec(5); ck("paused, one channel closes only: no start",!moved&&c.state!=1);
 rst(); in.hp_switch_ok=0; step(8); in.door2=0; sec(3); ck("E35 lock kept when door opened in cooling",hp_log.hps_lock&&!o.fan_pct);
 rst(); in.tank_full=1; step(2); ck("tank full: compressor off, cooling",!o.comp&&o.fan_pct==60); sec(200); ck("tank: cooling ends",!o.fan_pct&&!o.drum_dir);
 moved=0; in.tank_full=0; sec(5); in.tank_full=1; sec(60); ck("tank out/in after cooling: still",!moved);
 rst(); in.tank_full=1; sec(20); in.tank_full=0; sec(5); moved=0; in.tank_full=1; sec(60); ck("tank pulled during cooling, put back still full: no motion without press",!moved);
 rst(); in.tank_full=1; sec(20); door(0); step(1); ck("tank cooling, door opens: off",!o.fan_pct&&!o.drum_dir); sec(5); door(1); moved=0; sec(300); ck("..reclose: still",!moved); in.tank_full=0; sec(60); ck("..tank emptied: still",!moved); press(); ck("..press: runs",c.state==1);
 rst(); in.tank_full=1; sec(20); in.t_drum_out=95; step(1); ck("tank cooling, fire: all off E50",!o.fan_pct&&c.error==4&&o.alarm_fire);
 rst(); in.tank_full=1; sec(20); in.t_drum_out=NAN; step(1); ck("tank cooling, drum-out NTC lost: off",!o.fan_pct);
 rst(); in.tank_full=1; sec(50); in.hp_switch_ok=0; sec(15); ck("switch opens 50 s after tank stop: E35 lock",hp_log.hps_lock&&c.err_detail==35);
 rst(); door(0); sec(20); in.hp_switch_ok=0; sec(5); door(1); press(); sec(15); ck("switch opens while door paused: E35 lock",hp_log.hps_lock&&c.err_detail==35&&!o.comp);
 sig(); memset(&hp_log,0,sizeof hp_log); hp_init(&c,0); in.hp_switch_ok=0; go(); ck("switch open, never ran: E36",c.err_detail==36&&!o.comp);
 rst(); sec(60*440); ck("stuck wet load: ends by max time",c.state==5||c.state==6); printf("INFO timeout state %d err %d/%d at %.0f min\n",c.state,c.error,c.err_detail,(in.t_ms-1000)/60000.0);
 rst(); in.t_drum_out=70; in.moist_pct=0; sec(3000); printf("INFO dry end with outlet 70 C: state %d fan %d\n",c.state,o.fan_pct);
 printf("bad=%d\n",bad);}
