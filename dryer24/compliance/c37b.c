#include "rl78_app.h"
#include "to_inc.c"
int main(void){ for(int k=1;k<3;k++)for(int f=1;f<3;f++){
 sk=-1;sep=0;hot2=0;om=0;ntc_ok_=1;cmp_ok=tco_ok=0;reset();hotin=45;hotout=40;go(20);sk=k;sf=f;go(60);int c0=app_code(&o);long on=0;int any=0;btn=1;for(int z=0;z<60000/DT;z++){if(z==4)btn=0;step();on+=o.hp.comp;any+=o.hp.drum_dir||o.hp.fan_pct;}printf("대기에서 끊김 %d/%d: 코드 %d, 시작 뒤 압축기 %ld주기 송풍·드럼 %d주기, 코드 %d 저장 %d\n",k,f,c0,on,any,app_code(&o),safe_log.ntc_lock);
 sk=-1;reset();press();go(600);a.m.c.state=ST_COOL;a.m.c.t_cool=t;a.m.c.comp=0;go(5);sk=k;sf=f;int n=0;for(;n<100000/DT&&!app_code(&o);n++)step();step();printf("식힘 중 끊김: %.2f s 코드 %d 송풍 %d 저장 %d\n",n*DT*.001,app_code(&o),(int)o.hp.fan_pct,safe_log.ntc_lock);
 sk=-1;reset();press();go(600);a.m.c.state=ST_CREASE;go(5);sk=k;sf=f;for(n=0;n<100000/DT&&!app_code(&o);n++)step();step();printf("구김 방지 중 끊김: %.2f s 코드 %d 저장 %d\n",n*DT*.001,app_code(&o),safe_log.ntc_lock);}}
