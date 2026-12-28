// hp_main (주 루프 연결) 시험, 설계 12-26. 홀 신호와 송풍 회전수를 흉내 내어 hp_tick 만 부른다.
// 합격: 정상 운전 고장 0, 벨트 끊김·드럼 걸림 뒤 20 s 안에 압축기 끔 (QA 12-26 15 -> 20 s) + 식힘 송풍 + 22/23, 송풍기 멈춤 -> 4 s 안에 모두 끔 (25, 3 s 확인),
//       회전수를 아예 못 받는 경우 (fan_rpm 0 내내) 거짓 고장 0, 문 열고 닫기 뒤에도 거짓 0.
#include "hp_main.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
static float g_rpm = 46.f;
static int bad = 0, n = 0; static float worst = 0;
// kind: 0 정상, 1 벨트 (모터는 돎), 2 걸림, 3 송풍기 멈춤, 4 회전수 모름 (정상), 5 정상 + 문 열고 닫기
static void run(int kind, uint32_t tf) {
  static HpMain m; HpIn in; HpMainIn mi; memset(&hp_log, 0, sizeof hp_log); hp_main_init(&m, PRG_COTTON);
  float w = 0, th = 0; uint32_t edge = 0; int ran = 0, off = 0, alloff = 0; float lat = -1;
  for (uint32_t t = 0; t < 5400000u; t += 100) {
    memset(&in, 0, sizeof in); memset(&mi, 0, sizeof mi);
    in.t_ms = t; in.t_drum_in = 55; in.t_cond = 50; in.t_dis = 60; in.t_hs = 50; in.v_in = 230; in.t_amb = 23; in.t_drum_out = 40; in.filter_in = 255; in.hp_switch_ok = 1; in.moist_pct = 40;
    int dopen = kind == 5 && t >= 1200000u && t < 1260000u;
    in.door_closed = in.door2 = t >= 5000 && !dopen; in.start_pressed = (t >= 10000 && t < 12000) || (kind == 5 && t >= 1270000u && t < 1272000u);
    int stop = tf && t >= tf;
    uint8_t dir = (in.door_closed && in.door2) ? m.o.drum_dir : 0;
    int drum_stop = stop && (kind == 1 || kind == 2);
    float tg = dir && !drum_stop ? g_rpm : 0.f; float dw = tg - w; if (dw > 4.6f) dw = 4.6f; if (dw < -4.6f) dw = -4.6f; w += dw;
    float a = th; th += w / 60.f * .1f * 2.f; mi.new_edge = floorf(th) != floorf(a); if (mi.new_edge) edge = t; mi.edge_ms = edge;
    mi.motor_ok = (kind == 2 && stop) ? 0 : 1; mi.drive_15v = 1; mi.drum_rpm = g_rpm;
    in.fan_rpm = (kind == 4) ? 0.f : (m.o.fan_pct && !(kind == 3 && stop) ? 2800.f : 0.f);
    hp_tick(&m, &in, &mi);
    if (!stop) { ran |= m.o.comp; if (m.o.error) { bad++; printf("틀림 kind%d tf%u: 정상인데 고장 %d/%d t%u\n", kind, tf, m.o.error, m.o.err_detail, t); return; } }
    else {
      if (!m.o.comp && !off) { off = 1; lat = (t - tf) / 1000.f; }
      if (off && m.o.comp) { bad++; printf("틀림 kind%d: 압축기 다시 켜짐\n", kind); return; }
      if (kind == 3 && !alloff && !m.o.comp && !m.o.fan_pct && !m.o.drum_dir) alloff = 1;
      if ((kind == 1 || kind == 2) && t == tf + 60000u && !m.o.fan_pct) { bad++; printf("틀림 kind%d: 식힘 송풍 없음\n", kind); return; }
    }
  }
  n++;
  if (!ran) { bad++; printf("틀림 kind%d: 압축기 안 돎\n", kind); return; }
  if (tf) {
    float lim = kind == 3 ? 4.0f : 20.0f;   // 송풍기: 3 s 확인 + 1 tick
    if (!off || lat > lim) { bad++; printf("틀림 kind%d tf%u: 꺼짐 %.1f s\n", kind, tf, lat); }
    uint8_t want = kind == 1 ? 22 : kind == 2 ? 23 : 25;
    if (m.o.err_detail != want) { bad++; printf("틀림 kind%d: 세부 %d (기대 %d)\n", kind, m.o.err_detail, want); }
    if (kind == 3 && !alloff) { bad++; printf("틀림 kind3: 모두 끄지 않음\n"); }
    if (kind != 3 && lat > worst) worst = lat;
  }
}
int main(void) {   // QA 12-26: 코스별 드럼 지령 회전수 x 홀 판정 거짓 0, 끊김·걸림 20 s 안
  float R[] = {20, 25, 28, 30, 35, 40, 46, 50};
  for (int r = 0; r < 8; r++) { g_rpm = R[r]; worst = 0; int b0 = bad; run(0, 0); run(5, 0); for (int k = 0; k < 20; k++) { uint32_t tf = 900000u + (uint32_t)k * 13700u; run(1, tf); run(2, tf); } printf("%2.0f rpm: 최악 %.1f s, 불합격 %d\n", R[r], worst, bad - b0); }
  printf("코스 회전수 시험 %d, 불합격 %d\n", n, bad); return bad != 0;
}
