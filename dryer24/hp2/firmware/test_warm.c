// 데우기 끝 (45 Hz 잠금) 은 기동 10 분 뒤 60 °C 가 60 초 이어질 때만. 고압 쪽 보호는 기동 첫 순간부터 바로 (성능·QA 12-27)
#include "hp_ctrl.h"
#include <stdio.h>
#include <string.h>
static HpCtrl c; static HpIn in; static HpOut o; static uint32_t t = 1000; static int n, bad; static float tc = 40, tdis = 70; static int hps = 1;
static void go(float sec, int door, int start) { for (int k = 0; k < (int)(sec * 2); k++) { t += 500; memset(&in, 0, sizeof in);
    in.t_ms = t; in.t_drum_in = 45; in.t_cond = tc; in.t_dis = tdis; in.t_hs = 50; in.v_in = 230; in.t_amb = 23; in.t_drum_out = 40; in.fan_rpm = 2800; in.filter_in = 255; in.hp_switch_ok = hps; in.moist_pct = 40;
    in.door_closed = in.door2 = door; in.start_pressed = start && k < 4; hp_step(&c, &in, &o); } }
static void ran(void) { if (!o.comp) { bad++; puts("불합격 시험 준비: 압축기가 안 돎"); } }
static void on(void) { tc = 40; tdis = 70; hps = 1; go(5, 0, 0); go(3600, 0, 0); memset(&hp_log, 0, sizeof hp_log); hp_init(&c, PRG_COTTON); go(5, 1, 0); go(2, 1, 1); for (int k = 0; k < 600 && !o.comp; k++) go(1, 1, 0); ran(); }
static void ck(const char* s, int ok) { n++; if (!ok) bad++; printf("%s %s (응축 %.1f, %.1f Hz, 압축기 %d, 잠금 %d)\n", ok ? "합격" : "불합격", s, tc, o.comp_hz, o.comp, c.warm_done); }
int main(void) {
  on(); go(30, 1, 0); tc = 63.8f; go(0.5f, 1, 0); ck("기동 30 초, 응축 63.8: 감속은 바로", o.comp && o.comp_hz < 45.1f); go(20, 1, 0); tc = 55; go(1800, 1, 0); ck("  64 C 아래면 잠금 없음, 55.7 Hz 로 되돌아감", !c.warm_done && o.comp_hz > 55);
  on(); go(30, 1, 0); tc = 64.1f; go(0.5f, 1, 0); ck("64 C 에 닿으면 바로 28.2 Hz, 기동 10분 안이면 끝까지로 잠그지 않음 (인증 12-27)", !c.warm_done && o.comp_hz < 28.3f);
  on(); go(30, 1, 0); tc = 66.6f; go(0.5f, 1, 0); ck("기동 30 초, 응축 66.6: SW 고압 정지 바로", !o.comp); tc = 57; go(1200, 1, 0); ck("  다시 돌고, 올림은 분당 1 Hz 이하 (20분 뒤에도 45 Hz 아래), 팬 고속", o.comp && o.comp_hz < 45.1f && o.aux_fan == 2); tc = 50; go(3600, 1, 0); ck("  식으면 팬이 꺼지고 데우기로 돌아감", o.comp_hz > 55 && !o.aux_fan);
  on(); tc = 61; go(590, 1, 0); ck("기동 뒤 10 분 안에는 60 C 를 넘어도 안 잠금", !c.warm_done); go(50, 1, 0); ck("  10 분 뒤에도 60 초를 채우기 전", !c.warm_done); go(30, 1, 0); ck("  60 초 이어지면 45 Hz", c.warm_done && o.comp_hz < 45.1f);
  on(); go(900, 1, 0); tc = 61; go(40, 1, 0); tc = 58; go(5, 1, 0); tc = 61; go(40, 1, 0); ck("40 초씩 두 번은 안 잠금", !c.warm_done); go(25, 1, 0); ck("  이어서 60 초면 잠금", c.warm_done); tc = 50; go(1200, 1, 0); ck("  식어도 운전 끝까지 45 Hz", o.comp_hz < 45.1f);
  on(); go(30, 1, 0); hps = 0; go(1, 1, 0); ck("기동 30 초, 고압 스위치 열림: 바로 정지", !o.comp);
  on(); go(30, 1, 0); tdis = 106; go(12, 1, 0); ck("기동 30 초, 토출 106 C: 정지", !o.comp);
  printf("전체 %d, 불합격 %d\n", n, bad); return bad != 0; }
