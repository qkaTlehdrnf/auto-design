// 물이 물통에 안 들어갈 때 (QA 필수 12-27) 와 송풍 먼저 30 s (인증 12-27). 물의 양을 함께 셈: 물받이 -> 펌프 -> 물통 또는 (막혔으면) 하우징 -> 넘침 호스 -> 물받이
#include "hp_ctrl.h"
#include "codes.h"
#include <stdio.h>
#include <string.h>
static HpCtrl c; static HpIn in; static HpOut o; static uint32_t T = 1000; static int bad = 0, n = 0;
#define CK(m, x) do { n++; if (!(x)) { bad++; printf("  불합격 %s (상태 %d, %d/%d, %.0f분)\n", m, o.state, o.error, o.err_detail, T / 60000.0); } } while (0)
static float sump, house, tank, hmax, flow = 20, back = 12, HI = 50, LO = 30; static float dead = 0, hose = 0, inq = .6f, leakq = 0; static int fl = -1, smax, npump; static int blocked, taken, pumped, moved, aux;   // mL (펌프가 못 빼는 물을 뺀 값), mL/s. 높음까지 50 mL 는 QA·설계가 고치는 목표 (12-27). 낮음과 유량은 가정
static int hi;
static void go(float sec) {
  for (int k = 0; k < sec * 5; k++, T += 200) {
    if (o.comp) sump += inq * .2f;
    if (o.pump) { pumped = 1; float q = sump < flow * .2f ? sump : flow * .2f; sump -= q; if (blocked || taken) house += q; else { hose += q; if (hose > dead) { tank += hose - dead; hose = dead; } } }
    else { float q = leakq > 0 && leakq * .2f < hose ? leakq * .2f : hose; sump += q; hose -= q; }   // 체크 밸브가 없으면 펌프가 멈출 때 호스의 물이 되돌아옴 (dead mL)
    float r = house < back * .2f ? house : back * .2f; house -= r; sump += r; if (house > hmax) hmax = house;
    hi = sump > HI ? 1 : sump < LO ? 0 : hi;
    in.sump_hi = (uint8_t)(fl >= 0 ? fl : hi); if (sump > smax) smax = (int)sump; { static uint8_t pw; npump += o.pump && !pw; pw = o.pump; } in.tank_full = taken || tank > 6100; in.t_ms = T; hp_step(&c, &in, &o); moved |= o.drum_dir || o.comp; aux |= o.aux_fan && !o.comp && o.state == ST_RUN;
  }
}
static void press(void) { in.start_pressed = 1; go(.4f); in.start_pressed = 0; go(.4f); }
static void door(int d) { in.door_closed = in.door2 = (uint8_t)d; }
static void fresh(void) {
  T += 10u * 3600000u; memset(&in, 0, sizeof in); memset(&o, 0, sizeof o); in.t_drum_in = 40; in.t_cond = 45; in.t_dis = 60; in.t_hs = 40; in.t_drum_out = 30; in.t_amb = 23; in.v_in = 230; in.moist_pct = 60; in.filter_in = 1; in.hp_switch_ok = 1; in.preheat_ok = 1;
  sump = house = tank = hmax = 0; flow = 20; blocked = taken = hi = 0; hp_init(&c, PRG_COTTON); door(1); go(1); door(0); go(2); door(1); go(3);
}
#define H02 (o.state == ST_PAUSE_TANK && o.error == ERR_NONE && code_show(o.error, o.err_detail, 0, 1, 0, 0, 0, o.blow_only, 0, 0) == C_TANK)
#define TILL(cond, max) do { for (int k_ = 0; k_ < (max) && !(cond); k_++) go(1); } while (0)
#define EMPTY do { taken = 1; go(30); taken = 0; tank = 0; go(5); } while (0)
int main(void) {
  memset(&hp_log, 0, sizeof hp_log); uint32_t t0;
  puts("송풍 먼저 30 s"); fresh(); press(); CK("시작", o.state == ST_RUN); moved = 0; go(28); CK("28 s: 송풍만, 드럼·압축기 안 움직임", o.fan_pct == 100 && !moved); go(4); CK("32 s: 드럼 돎", o.drum_dir); TILL(o.comp, 300); CK("압축기 켜짐", o.comp);
  fresh(); in.t_cond = 70; press(); aux = 0; go(29); CK("응축기가 뜨거워도 섞는 동안 보조 팬 끔", !aux && o.fan_pct); in.t_cond = 45; go(300);
  fresh(); in.fan_rpm = 9000; hp_log.h09_pend = 0; press(); go(29); in.fan_rpm = 2500; go(45); CK("섞는 동안의 회전수는 필터 판정에 안 씀", !hp_log.h09_pend && !c.warn_filter); in.fan_rpm = 0; go(200);
  door(0); go(20); door(1); go(1); press(); go(1); CK("20 s 문 열었다 다시: 바로 드럼", o.state == ST_RUN && o.drum_dir);
  door(0); go(120); door(1); go(1); press(); moved = 0; go(25); CK("2분 멈춘 뒤: 다시 송풍 먼저", o.fan_pct && !moved); door(0); go(3); door(1); go(1); press(); moved = 0; go(25); CK("30 s 를 못 채우고 끊김: 처음부터", o.fan_pct && !moved); go(8); CK("  그 뒤 드럼", o.drum_dir);
  puts("정상 배수"); fresh(); press(); go(9000); CK("2시간 반: 멈춤 없음", o.state == ST_RUN && tank > 3000); printf("  물통 %.0f mL, 물받이 %.0f mL\n", tank, sump);
  puts("물통 가득"); tank = 6090; TILL(H02, 1200); CK("H02", H02); { float a = tank; pumped = 0; go(600); CK("  멈춘 뒤 펌프 안 돎, 물통에 더 안 들어감", !pumped && tank == a); sump = 80; go(300); CK("  물받이가 높아도 펌프·E21 없음", hi && !pumped && H02); }
  EMPTY; press(); go(100); CK("  비우고 끼우고 누르면 이어서, 남은 물 퍼냄", o.state == ST_RUN && !hi && tank > 0);
  puts("물 구멍이 막힘 (빈 통, 플로트가 위에 붙음)"); fresh(); press(); go(600); blocked = 1; t0 = T; TILL(o.state != ST_RUN, 7200); printf("  막힌 뒤 %.0f분에 멈춤, 하우징에 가장 많이 고인 물 %.0f mL\n", (T - t0) / 60000.0, hmax); CK("H02 로 멈춤", H02 && !o.comp); go(2); CK("  송풍 식힘", o.fan_pct == 60); go(580); CK("  9분 40초: 아직 송풍, 압축기·펌프 안 돎", o.fan_pct == 60 && !o.comp && !o.pump); go(30); CK("  10분 뒤 송풍 끔 (QA)", !o.fan_pct && H02);
  go(400); pumped = moved = 0; go(1800); press(); go(60); CK("  비우지 않고 누르면 안 돎", H02 && !pumped && !moved); door(0); go(5); door(1); go(1); press(); go(5); CK("  문만 여닫아도 안 돎", H02 && !o.comp);
  EMPTY; press(); go(15); CK("  비우고 끼우면 다시 돎", o.state == ST_RUN); TILL(o.state != ST_RUN, 7200); CK("  그래도 막혀 있으면 E21", o.error == ERR_SENSOR && o.err_detail == C_PUMP_JAM && !o.comp);
  fresh(); press(); go(600); blocked = 1; TILL(o.state != ST_RUN, 7200); EMPTY; blocked = 0; press(); go(3600); CK("  비우면서 풀렸으면 정상으로 이어짐", o.state == ST_RUN && o.comp && tank > 500);
  puts("펌프 멈춤"); fresh(); press(); go(600); flow = 0; t0 = T; TILL(o.state != ST_RUN, 7200); printf("  %.0f분에 멈춤\n", (T - t0) / 60000.0); CK("처음은 H02", H02); EMPTY; press(); go(1); TILL(o.state != ST_RUN, 600); CK("다시 E21", o.err_detail == C_PUMP_JAM);
  puts("되돌아오는 물의 빠르기를 바꿔도"); { int e = 0; float w = 0; for (float b = 2; b < 40; b *= 1.5f) for (float f = 8; f < 45; f *= 1.5f) { fresh(); flow = f; back = b; press(); go(600); hmax = 0; blocked = 1; t0 = T; TILL(o.state != ST_RUN, 7200); if (!H02) { e++; printf("  놓침: 되돌아옴 %.1f, 펌프 %.0f\n", b, f); } if (hmax > w) w = hmax; } back = 12; printf("  하우징에 고인 물 최대 %.0f mL\n", w); CK("모두 H02", !e); }
  { int e = 0; float w = 0; HI = 70; LO = 42; for (float b = 2; b < 40; b *= 1.5f) for (float f = 12; f < 45; f *= 1.5f) { fresh(); flow = f; back = b; press(); go(600); hmax = 0; blocked = 1; TILL(o.state != ST_RUN, 7200); e += !H02; if (hmax > w) w = hmax; } back = 12; HI = 50; LO = 30; printf("  여유 70 mL: 놓침 %d, 하우징 최대 %.0f mL\n", e, w); CK("여유 70 mL 에서도 모두 H02", !e); }
  puts("플로트가 안 움직임 (물 나옴 0.6 mL/s)"); for (int k = 0; k < 2; k++) { fl = k ? 255 : 0; fresh(); flow = 14; press(); go(600); smax = npump = 0; go(7200); printf("  %s: 물받이 최고 %d mL, 두 시간에 펌프 %d번\n", k ? "신호 없음" : "아래에 걸림", smax, npump); CK("예비 시간으로 넘침 (약 200 mL) 전에 퍼냄", o.state == ST_RUN && smax < 170); } fl = -1; smax = 0;
  puts("높음 자리의 부피 (펌프가 멈춘 수위에서 높음까지) 가 작으면"); for (HI = 20; HI <= 240; HI += HI < 40 ? 10 : 40) { LO = HI * .4f; fresh(); press(); go(3600); int on = 0; for (int k = 0; k < 3600; k++) { go(1); on += o.comp; } printf("  %.0f mL: 막히지 않은 정상품의 압축기 운전 비율 %d %%, 상태 %d\n", HI, on / 36, o.state); if (HI > 35) CK("  40 mL 이상이면 정상 운전", on == 3600); }
  HI = 50; LO = 30;
  puts("배수 호스: 제품 쪽 이음이 닫힌 채 10 kg 운전"); fresh(); press(); flow = 0; t0 = T; TILL(o.state != ST_RUN, 7200); printf("  %.0f분에 멈춤, 물받이 %.0f mL\n", (T - t0) / 60000.0, sump); CK("H02, 까닭 c02, 압축기 멈춤", H02 && hp_log.tank_why == TW_BLOCK && !o.comp);
  go(1); EMPTY; flow = 20; press(); go(7200); CK("  이음을 꽂고 물통을 뺐다 끼우면 이어짐", o.state == ST_RUN && o.comp);
  puts("배수 호스 끝 1.0 m: 유량이 줄고 호스 물이 되돌아올 때 (10 kg, 6 L 나올 때까지)");
  const int DD[4] = {0, 24, 30, 60}; for (int id = 0, d; id < 4 && (d = DD[id], 1); id++) { printf("  되돌아오는 물 %d mL:", d); for (float f = 2; f <= 20; f += f < 10 ? 1 : 2) { fresh(); hose = 0; dead = (float)d; flow = f; press(); int stop = 0, on = 0, k; for (k = 0; k < 14400 && tank < 5900 && !stop; k++) { go(1); on += o.comp; stop = o.state != ST_RUN; } printf(" %.0f%s", f, stop ? "x" : on * 100 / k > 97 ? "o" : "~"); if (f >= 14 && d <= 30) CK("초당 14 mL 이상이면 헛멈춤 없음", !stop); } puts(""); } dead = hose = 0;
  puts("물받이 높음 하나하나"); fresh(); press(); go(600); flow = 1; sump = 58; { float a = T; int c0 = 1, pm = 0; TILL(!o.comp, 20); CK("높음: 펌프 바로 켬, 10초 돌려도 높으면 압축기 꺼짐, 송풍 계속", T - a >= 9000 && T - a <= 13000 && o.pump && o.fan_pct == 100 && c0); (void)pm; }
  puts("넘침 쪽 2차 감지 (1차 플로트가 아래에 걸린 채 펌프 고장)"); fl = 0; fresh(); hp_sump2(0); press(); go(600); hp_sump2(1); go(3); CK("젖으면 바로 E21: 압축기 정지, 펌프, 송풍", !o.comp && o.pump && o.fan_pct && o.error == ERR_SENSOR && o.err_detail == C_PUMP_JAM); go(70); CK("  펌프는 60초까지", !o.pump); hp_sump2(255); fl = -1;
  puts("작은 물받이 (펌프 멈춤 수위에서 높음까지), 호스 물 24 mL, 펌프 14 mL/s, 물 나옴 초당 0.38 (평균) / 0.83 mL (가장 많을 때)");
  { const float V[5] = {14, 30, 50, 70, 120}, Q[2] = {.38f, .83f}, B[3] = {.1f, .7f, 0}; const char* bn[3] = {"구멍 4분", "구멍 34초", "막이 없음"};
    for (int v = 0; v < 5; v++) for (int q = 0; q < 2; q++) { printf("  %3.0f mL, 물 %.2f:", V[v], Q[q]); for (int b = 0; b < 3; b++) { HI = V[v]; LO = HI * .6f; fresh(); hose = 0; dead = 24; flow = 14; inq = Q[q]; leakq = B[b]; press(); int on = 0, n2 = 0, w = 0; int nk = 0; for (int k = 0; k < 7200 && o.state == ST_RUN && tank < 5900; k++, nk++) { go(1); on += o.comp || k < 200; n2 += hi && !w; w = hi; } const int stop = o.state != ST_RUN; printf("  [%s] %s, 높음 %d번", bn[b], stop ? "멈춤" : "계속", n2);
      if (V[v] >= 50 && b < 2) CK("  50 mL 이상, 역류 막이 있음: 압축기가 한 번도 안 멈춤", !stop && on == nk); } puts(""); } HI = 50; LO = 30; dead = hose = leakq = 0; inq = .6f; }
  printf("물통·송풍 먼저 %d, 불합격 %d\n", n, bad); return bad != 0;
}
