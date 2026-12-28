// 보조 팬 늘 최소 (hp_aux_min) 와 팬 감시 (aux_mon)
#include <stdio.h>
#include <string.h>
#include "hp_ctrl.h"
#include "aux_mon.h"
static HpCtrl c; static HpIn in; static HpOut o; static uint32_t t; static int bad, n;
static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격 %s\n", s); } }
static uint32_t comp_s, open_s, aux_only, before; static uint8_t aux_p, comp_p;
static void go(int s) { for (int i = 0; i < s; i += 2) { t += 2000; in.t_ms = t; hp_step(&c, &in, &o); if (o.comp && !comp_p && aux_p) before++; aux_p = o.aux_fan; comp_p = o.comp; if (o.comp) { comp_s += 2; if (!o.aux_fan) open_s += 2; } if (o.aux_fan && !c.aux) aux_only += 2; } }
static void begin(void) { comp_s = open_s = aux_only = 0; in.door_closed = 0; in.door2 = 0; hp_init(&c, 0); go(4); in.door_closed = in.door2 = 1; go(4); in.start_pressed = 1; go(4); in.start_pressed = 0; }
int main(void) {
  memset(&in, 0, sizeof in); in.hp_switch_ok = in.filter_in = 1; in.moist_pct = 60; in.t_drum_in = 40; in.t_cond = 45; in.t_dis = 60; in.t_drum_out = 30; in.t_hs = 50; in.t_amb = 23; in.v_in = 230; in.fan_rpm = 2750;
  hp_param = HP_PARAM_7CC_PTS;
  begin(); go(600); ck("기본은 지금과 같음 (찬 응축기면 팬 꺼짐)", comp_s > 500 && open_s == comp_s && aux_only == 0);
  hp_aux_min(1); begin(); go(600); ck("켜면 압축기가 도는 내내 팬이 돎", comp_s > 500 && open_s == 0); ck("  최소 단", o.aux_fan == 1); ck("  안쪽 상태는 그대로", c.aux == 0);
  in.t_amb = 36; go(700); ck("더운 방은 그대로 고속", o.aux_fan == 2); in.t_amb = 23;
  in.door_closed = 0; in.door2 = 0; go(10); ck("문을 열면 꺼짐", o.aux_fan == 0 && !o.comp); in.door_closed = in.door2 = 1; go(20); ck("  누르기 전에는 안 돎", o.aux_fan == 0);
  begin(); for (int i = 0; i < 300 && !o.comp; i++) go(2); ck("압축기보다 늦지 않게 켜짐", o.comp && open_s == 0);
  /* 순서 (법률·QA 12-27): 압축기가 켜지는 순간의 앞 주기에 팬이 돌고 있으면 안 됨. 물통으로 멈췄다 다시 켜질 때도 */
  before = 0; begin(); int pre = 0; for (int i = 0; i < 300 && !o.comp; i++) { go(2); pre |= !o.comp && o.aux_fan; } ck("첫 기동: 팬이 먼저 돌지 않음", !pre && !before && o.comp);
  in.t_cond = 55; for (int k = 0; k < 4; k++) { hp_comp_lost(&c, t); go(4); ck("운전 중 압축기 정지: 팬도 꺼짐", !o.comp && !o.aux_fan); go(400); ck("  다시 켜질 때 팬이 먼저 아님", o.comp && o.aux_fan && !before); if (c.state != ST_RUN) break; }
  begin(); go(200); in.moist_pct = 0; for (int i = 0; i < 2000 && c.state != ST_COOL; i++) go(2); go(10); ck("식힘: 응축기 55 도면 팬 유지", c.state == ST_COOL && !o.comp && o.aux_fan == 1); in.t_cond = 44; go(4); ck("  45 도 아래면 꺼짐", c.state == ST_COOL && !o.aux_fan); in.t_cond = 45; in.moist_pct = 60; begin(); go(200);
  in.moist_pct = 0; go(1500); go(1500); ck("끝나면 꺼짐", c.state == ST_DONE && o.aux_fan == 0); hp_aux_min(0);
  /* 감시: 50 ms 마다 */
  AuxMon m; aux_mon_init(&m); uint32_t k = 0; float ph = 0; int f = 0, alarms = 0; uint32_t t_f = 0;
#define RUN(sec, cmd, rpm) for (uint32_t e = k + (sec) * 1000u; k < e; k += 50) { ph += (rpm) * AUX_PPR / 60.0f * 0.05f; uint16_t p = (uint16_t)ph; ph -= p; int g = aux_mon_step(&m, k, cmd, p); if (g && !f) { alarms++; t_f = k; } f = g; }
  RUN(60, 1, 1200) ck("정상 회전은 알림 없음", !f && m.rpm > 1100 && m.rpm < 1300);
  uint32_t s0 = k; RUN(20, 1, 0) ck("멈추면 5~7초 뒤 고장", f && t_f - s0 >= 5000 && t_f - s0 <= 7000); RUN(5, 1, 1200) ck("다시 돌면 지워짐", !f);
  RUN(20, 0, 0) ck("끈 동안은 안 봄", !f); s0 = k; RUN(30, 1, 0) ck("켰는데 안 돌면 15~17초", f && t_f - s0 >= 14900 && t_f - s0 <= 17000); RUN(5, 0, 0) ck("끈 뒤에도 고장 표시 유지", f);
  alarms = 0; aux_mon_init(&m); f = 0; RUN(20, 1, 1200) for (int i = 0; i < 50; i++) { RUN(3, 1, 0) RUN(3, 1, 1200) } ck("짧은 끊김은 알림 없음", !alarms);
  k = 0xFFFFC000u; aux_mon_init(&m); f = alarms = 0; for (int i = 0; i < 1200; i++, k += 50) { ph += 2.0f; uint16_t p = (uint16_t)ph; ph -= p; alarms += aux_mon_step(&m, k, 1, p); } ck("시계가 넘쳐도 알림 없음", !alarms);
  printf("보조 팬 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
