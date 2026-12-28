// 코스 표 (성능·디자인·마케팅 12-27): 끝나는 때, 최소·더 말림·소량 60분, 섬세 상한
#include "hp_ctrl.h"
#include <math.h>
#include <stdio.h>
#include <string.h>
static int n, bad; static void ck(const char* s, int ok) { n++; if (!ok) bad++; printf("%s %s\n", ok ? "합격" : "불합격", s); }
static float hmax; static uint8_t er, vd;
static float run(uint8_t pg, float rate, float floor_) {   // 분당 rate %p 로 마름. 끝 식힘에 들어간 때 (분)
  HpCtrl c; HpIn in; HpOut o; memset(&hp_log, 0, sizeof hp_log); memset(&o, 0, sizeof o); hp_init(&c, pg); hp_more_dry(&c, vd); float m = 60; hmax = 0; er = 0;
  for (uint32_t t = 0; t < 30000000u; t += 500) { memset(&in, 0, sizeof in); in.t_ms = t; in.t_drum_in = 38; in.t_cond = 45; in.t_dis = 60; in.t_hs = 50; in.v_in = 230; in.t_amb = 23; in.t_drum_out = 35; in.fan_rpm = 2800; in.filter_in = 255; in.hp_switch_ok = 1; if (t > 10000 && m > floor_) m -= rate / 120; in.moist_pct = m;
    in.door_closed = in.door2 = t >= 5000; in.start_pressed = t >= 10000 && t < 12000; hp_step(&c, &in, &o); if (o.comp_hz > hmax) hmax = o.comp_hz; if (t > 20000 && (c.state == ST_COOL || c.state == ST_DONE)) { er = c.error; return (t - 10000) / 60000.f; } } return -1; }
static void gap(float room, float din, uint32_t rest_h, int first) {   // 시작 25초째 실내 - 드럼 입구
  HpCtrl c; HpIn in; HpOut o; static uint32_t t = 0; hp_init(&c, PRG_COTTON); if (!first) t += rest_h * 3600000u;
  for (uint32_t k = 0; k < 300; k++) { t += 500; memset(&in, 0, sizeof in); in.t_ms = t; in.t_amb = room; in.t_drum_in = o.comp ? 45 : din; in.t_cond = din; in.t_dis = 40; in.t_hs = 40; in.v_in = 230; in.t_drum_out = din; in.fan_rpm = 2800; in.filter_in = 255; in.hp_switch_ok = 1; in.moist_pct = 60;
    in.door_closed = in.door2 = k >= 10; in.start_pressed = k >= 20 && k < 24; hp_step(&c, &in, &o); } }
int main(void) {
  float a = run(PRG_COTTON, 1, -3), b = run(PRG_TOWEL, 1, 0.2f), s = run(PRG_SHIRT, 1, -3), i = run(PRG_IRON, 1, -3); printf("  기본 %.1f, 수건 %.1f, 셔츠 %.1f, 다림질 %.1f 분\n", a, b, s, i);
  { const float a2 = run(PRG_COTTON, 1, .2f); b = run(PRG_TOWEL, 1, .2f); ck("수건: 전극이 0 % 근처에서 더 안 내려가도 걸린 시간의 4 % 만큼 더 말리고 끝, 고장 없음", b > a2 + 1.9f && b < a2 + 2.9f && !er); } ck("셔츠 2 %, 다림질 6 % 에서 더 일찍", s < a && i < s);
  vd = 1; { float k = run(PRG_COTTON, 1, 0.2f); printf("  더 마름: %.1f 분 (보통 %.1f), 고장 %d\n", k, a, er); ck("더 마름: 5분 + 0 % 까지 걸린 시간의 12 % 더 (전극이 0 % 아래를 못 읽어도)", k > a + 11 && k < a + 13.5f && !er);
    const float n0 = (vd = 0, run(PRG_COTTON, .17f, 0.2f)), n1 = (vd = 1, run(PRG_COTTON, .17f, 0.2f)); printf("  아주 느린 짐 %.1f -> %.1f 분\n", n0, n1); ck("  더하는 시간 36분 상한, 최대 시간 안에서 고장 없이 끝", n1 - n0 > 34 && n1 - n0 < 37.5f && n1 < 420 && !er);
    ck("  다른 코스에는 안 붙음", fabsf(run(PRG_SHIRT, 1, -3) - s) < .1f && fabsf(run(PRG_TOWEL, 1, .2f) - b) < .1f); HpCtrl z; hp_init(&z, PRG_COTTON); ck("  다음 운전 기본 정도로 돌아감", (hp_more_dry(&z, 1), hp_init(&z, PRG_COTTON), !hp_is_more_dry()) && hp_set_timed(&z, 60) && !hp_more_dry(&z, 1)); } vd = 0;
  for (int w = 0; w < 3; w++) {   // 더하는 시간 도중 물통 가득 30분 (w 1), 문 5분 (w 2): 멈춘 시간은 안 세고 남은 만큼 이어서
    HpCtrl c; HpIn in; HpOut o; static uint32_t t = 0; float m = 60; uint32_t dry = 0, zero = 0, pz = 0; memset(&hp_log, 0, sizeof hp_log); hp_init(&c, PRG_COTTON); hp_more_dry(&c, 1); static float d0; int done = 0;
    for (uint32_t k = 0; k < 60000 && !done; k++) { t += 500; const uint8_t was = c.state; if (zero) pz += dry - zero >= 8u * 60000u ? 500 : 0; const uint32_t len = w == 1 ? 1800000u : 300000u; const int hold = w && pz > 0 && pz < len, st = k < 14 && k > 10 ? 1 : w && pz >= len && pz < len + 3000u && pz > len + 1000u;
      memset(&in, 0, sizeof in); in.t_ms = t; in.t_drum_in = 38; in.t_cond = 45; in.t_dis = 60; in.t_hs = 50; in.v_in = 230; in.t_amb = 23; in.t_drum_out = 35; in.fan_rpm = 2800; in.filter_in = 255; in.hp_switch_ok = 1; in.moist_pct = m; in.tank_full = w == 1 && hold; in.door_closed = in.door2 = k >= 8 && !(w == 2 && hold); in.start_pressed = (uint8_t)st;
      hp_step(&c, &in, &o); if (c.state == ST_RUN || c.state == ST_CONFIRM) { dry += 500; if (m > 0.2f) m -= 0.5f / 120; else if (!zero) zero = dry; } if (was != ST_COOL && c.state == ST_COOL) done = 1; }
    const float d = dry / 60000.f; if (!w) d0 = d; printf("  더 마름, 말린 시간 %.1f분%s\n", d, w == 1 ? " (물통 30분 멈춤)" : w ? " (문 5분)" : ""); ck("더하는 시간은 멈춘 동안 안 세고 이어서 돎", done && fabsf(d - d0) < 1.2f); }
  a = run(PRG_DUVET, 1.5f, -3); printf("  이불 %.1f 분\n", a); ck("이불: 겉이 40분에 말라도 120분까지", a >= 121 && a < 135 && !er);
  a = run(PRG_QUICK, 1.0f, 2.5f); printf("  소량 %.1f 분\n", a); ck("소량: 전극이 2.5 % 에서 멈춰도 60분에 정상으로 끝", a > 59.8f && a < 60.5f && !er); a = run(PRG_QUICK, 0.5f, -3); ck("  젖은 채 60분: 덜 말랐음 안내", a > 59.8f && a < 60.5f && er == ERR_TIMEOUT);
  run(PRG_DELICATE, .7f, -3);
#ifdef HP_10KG
  ck("섬세: 49 Hz 를 안 넘음", hmax > 48.9f && hmax < 49.1f);
#endif
  memset(&hp_log, 0, sizeof hp_log); gap(23, 24, 5, 0); ck("실내 센서 점검 기록: 1 K 차이는 안 적음", !hp_log.amb_gap_n); gap(13, 23, 2, 0); ck("  2시간 쉰 뒤의 10 K 는 안 적음 (앞 운전 열)", !hp_log.amb_gap_n);
  gap(13, 23, 5, 0); printf("  %.1f K, %u번, 쉰 %u분\n", hp_log.amb_gap, hp_log.amb_gap_n, hp_log.amb_gap_rest); ck("  5시간 쉰 뒤 10 K: 차이·횟수·쉰 분을 적고 운전은 그대로", hp_log.amb_gap_n == 1 && hp_log.amb_gap < -9 && hp_log.amb_gap_rest >= 298 && hp_log.amb_gap_rest <= 301);
  printf("전체 %d, 불합격 %d\n", n, bad); return bad != 0; }
