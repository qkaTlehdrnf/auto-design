// 남은 시간 표시 (마케팅·QA·법률 12-27). 곡선은 sim2 + 펌웨어 모의에 맞춘 간단한 식: 앞은 일정하게, 12 % 아래는 느리게
#include "hp_ctrl.h"
#include "time_left.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
static int n, bad; static void ck(const char* s, int ok) { n++; if (!ok) bad++; printf("%s %s\n", ok ? "합격" : "불합격", s); }
static TimeLeft x; static uint32_t t = 5000; static float m; static TlOut o; static int last;
typedef struct { float fix, half, end; int up30, z, low, firstfix, start; float real; } Res;
static float rate(float load) { const float r = load >= 5 ? 0.248f + (10 - load) * 0.0434f : load >= 2.5f ? 0.465f + (5 - load) * 0.154f : 0.85f + (2.5f - load) * 0.5f; return r; }   // %p/분, sim2 + 펌웨어 모의 (12-27)
static TlOut st(uint8_t s, float mo, int full, int timed, float tq) { t += 500; TlIn i = { t, s, mo, 0, (uint16_t)full, (uint16_t)timed, tq, 0, 100, 195 }; return tl_step(&x, &i); }
// blind: 30 % 위를 못 보는 전극, pause: 이때 (분) 문을 20분 염
static Res run(float load, int full, int blind, float noise, int known, int pause) {
  Res r = {0}; static float sh[2000]; int calc[2000], k = 0; m = 60; const float a = rate(load); float el = 0; int ph = 0; last = 9999; st(ST_IDLE, 60, full, 0, NAN);
  while (ph < 3 && k < 1990) {
    if (pause && k == pause) { const TlOut b = o; for (int q = 0; q < 2400; q++) o = st(ST_PAUSE_DOOR, m, full, 0, NAN); if (o.min != b.min) r.z += 100; }
    for (int q = 0; q < 120; q++) { m -= (k < 6 ? 0.5f * a : m > 12 ? a : a * (0.70f + 0.30f * (m > 0 ? m : 0) / 12)) / 120; float rd = blind && m > 30 ? 30 + (m - 30) * 0.05f : m; rd += noise * (2.0f * rand() / RAND_MAX - 1);
      if (ph == 0 && m <= 0.5f) { ph = 1; el = k; } if (ph == 1 && k >= el + 3) { ph = 2; el = k; } if (ph == 2 && k >= el + 3) ph = 3;
      o = st(ph == 0 ? ST_RUN : ph == 1 ? ST_CONFIRM : ST_COOL, rd, full, 0, known ? load * 1.6f * 9.81f * 0.27f * 0.3f : NAN);
      if (k == 0 && q == 0) r.start = o.min; if (o.show && o.min == 0) r.z++; if (o.min < 30 && m > 45) r.low++; if (o.min > last && last <= 30) r.up30 += o.min - last; last = o.min; }
    sh[k] = o.min; calc[k] = o.calc; if (!o.calc && !r.firstfix) r.firstfix = k + 1; k++; }
  r.real = k; for (int i = 0; i < k; i++) { const float e = sh[i] - (k - 1 - i); if (calc[i]) continue; if (i + 1 == r.firstfix) r.fix = 100 * e / (k - i); if (i > k / 2 && fabsf(e) > fabsf(r.half)) r.half = e; if (sh[i] <= 30 && fabsf(e) > fabsf(r.end)) r.end = e; }
  o = st(ST_DONE, m, full, 0, NAN); if (!(o.show && o.min == 0)) r.z += 1000; return r; }
int main(void) {
  const float L[5] = {1, 2.5f, 5, 7.5f, 10}; int ok = 1, okb = 1, okn = 1, z = 0, up = 0, low = 0;
  for (int i = 0; i < 5; i++) for (int mode = 0; mode < 3; mode++) { Res r = run(L[i], 260, mode > 0, 1, mode < 2, 0); printf("  %4.1f kg %s 실제 %3.0f분: 첫 고침 %d분에 %+.0f%%, 절반 뒤 %+.0f분, 30분부터 %+.0f분\n", L[i], mode == 0 ? "전극 좋음     " : mode == 1 ? "30% 위 못 봄  " : "못 보고 양 모름", r.real, r.firstfix, r.fix, r.half, r.end);
      z += r.z; up += r.up30; low += r.low; if (r.start != 260) ok = 0; if (r.firstfix < 6) ok = 0; if (mode < 2 && (fabsf(r.half) > (mode ? 90 : 15) || fabsf(r.end) > (mode ? 15 : 10))) okb = 0; if (mode == 2 && fabsf(r.end) > 15) okn = 0; }
  ck("시작 값은 늘 최대 양의 시간, 첫 고침은 5분 뒤 (법률)", ok); ck("절반 뒤 15분, 30분 표시부터 10분 안. 전극이 젖은 쪽을 못 보면 90·15분 (모의 곡선)", okb); ck("양을 몰라도 30분 표시부터 15분 안", okn);
  ck("0분은 끝난 뒤에만", !z); ck("30분 아래에서 늘어남 10분 이하", up <= 10); ck("젖은 채 30분 아래로 안 감", !low);
  Res a = run(1, 260, 0, 0, 1, 0), b = run(10, 260, 0, 0, 1, 0), c = run(1, 260, 0, 0, 1, 0); ck("앞 운전이 길든 짧든 시작 값이 같음: 지난 시간을 안 씀 (법률)", a.start == 260 && b.start == 260 && c.start == 260 && a.fix == c.fix && a.end == c.end);
  Res p = run(5, 260, 0, 0, 1, 60); ck("문을 20분 연 동안 멈춤", !p.z && fabsf(p.end) <= 10);
  Res q = run(1, 40, 0, 1, 1, 0); printf("  소량 코스 40분: 실제 %.0f, 첫 고침 %d분, 끝 %+.0f분\n", q.real, q.firstfix, q.end); ck("짧은 코스도 40분에서 시작, 6분 뒤에 고침", q.start == 40 && q.firstfix >= 6 && q.firstfix <= 15);
  st(ST_IDLE, 60, 260, 0, NAN); o = st(ST_RUN, 60, 260, 90, NAN); int s0 = o.min; for (int i = 0; i < 60 * 120; i++) o = st(ST_RUN, 60, 260, 90, NAN); ck("시간 건조: 고른 시간대로, 계산 중 없음", s0 == 95 && o.min == 35 && !o.calc);
  for (int i = 0; i < 25 * 120; i++) o = st(ST_RUN, 60, 260, 90, NAN); for (int i = 0; i < 10 * 120; i++) { o = st(ST_COOL, 60, 260, 90, NAN); if (!o.min) z++; } ck("식힘이 길어져도 1분에서 기다림", !z && o.min == 1);
  o = st(ST_DONE, 60, 260, 90, NAN); ck("끝: 0분", o.show && !o.min); o = st(ST_CREASE, 0, 260, 0, NAN); ck("구김 방지 동안 0분 그대로", o.show && !o.min); o = st(ST_FAULT, 0, 260, 0, NAN); ck("고장이면 안 보임", !o.show);
  // 40판 (마케팅 12-31): 보조 팬을 기다렸다 켠 섬세. 26분에 한 번만 늘고, 압축기가 쉬어 기울기가 느려져도 그대로 셈 (모의 128분의 함수율을 줄인 꼴)
  tl_init(&x); { int ups = 0, l = 999, late = 0; for (int k = 0; k < 128; k++) for (int q = 0; q < 120; q++) { const float m = k + q / 120.f, mm = m < 36 ? 60 - m * .5f : m < 60 ? 42 - (m - 36) * .12f : 39 - (m - 60) * .63f; t += 500; TlIn i = { t, ST_RUN, mm > .5f ? mm : .5f, 1, 90, 0, NAN, 0, 0, 0, 0, 5.0f, 0, k >= 5 && k < 26, (uint16_t)(k >= 26 ? 130 : 0) }; o = tl_step(&x, &i); if (o.min > l) ups++; l = o.min; if (k >= 27 && k < 120 && abs(o.min - (128 - k)) > 10) late++; } ck("기다린 섬세: 한 번만 늘고 실제와 10분 안", ups == 1 && !late); if (ups != 1 || late) printf("  늘어난 횟수 %d, 10분 넘게 다른 주기 %d\n", ups, late); }
  tl_init(&x); { int up2 = 0, bad2 = 0, l = 999; float mm = 60; for (int k = 0; k < 125; k++) for (int q = 0; q < 120; q++) { mm -= 0.75f / 120; t += 500; TlIn i = { t, ST_RUN, mm > -3 ? mm : -3, 0, 190, 0, 1.0f, 120, 0, 0 }; o = tl_step(&x, &i); if (!k && !q && (o.min != 190 || o.calc)) bad2++; if (o.min + k < 118) bad2++; if (o.min > l) up2 += o.min - l; l = o.min; } ck("이불: 3:10 에서 시작, 양 어림 안 씀, 최소 120분보다 짧게 안 보임", !bad2 && up2 <= 5); }
  tl_init(&x); { int l = 999, up2 = 0, at0 = 0, big = 0; float mm = 60; for (int k = 0; k < 230; k++) for (int q = 0; q < 120; q++) { mm -= 0.3f / 120; t += 500; TlIn i = { t, ST_RUN, mm > 0.2f ? mm : 0.2f, 0, 260, 0, NAN, 0, 100, 195, 0.12f, 5.0f }; o = tl_step(&x, &i); if (o.min > l) up2 += o.min - l; l = o.min; if (k == 199 && !q) at0 = o.min; const int real = 234 - k; if (k > 130 && abs(o.min - real) > 18) big++; }
    printf("  더 마름: 0 %% 에 닿을 때 %d분 (실제 34), 끝 %d분\n", at0, l); ck("더 마름: 0 % 뒤 전극이 멈춰도 남은 시간이 18분 안에서 맞고 늘지 않음", !big && up2 <= 5 && l <= 10); }
  { Flip f = {0}; uint8_t sh, be; int b = 0, on = 0, first = -1, at5 = -1, op = 0; for (int s_ = 0; s_ < 5400; s_++) { fl_step(&f, 1, ST_RUN, s_ * 1000u, 50, &sh, &be); if (be && first < 0) first = s_; else if (be) at5 = s_; b += be; on += sh; } ck("이불 뒤집기: 60분에 3번, 65분에 1번, 70분에 끝, 한 번만", b == 4 && first == 3600 && at5 == 3900 && on == 600);
    f.st = 0; for (int s_ = 0; s_ < 5400; s_++) { fl_step(&f, 1, s_ > 3700 && s_ < 3800 ? ST_PAUSE_DOOR : ST_RUN, s_ * 1000u, 50, &sh, &be); if (s_ > 3700) op += sh + be; } ck("  문을 열면 바로 끝, 다시 안 나옴", !op); f.st = 0; b = 0; for (int s_ = 0; s_ < 5400; s_++) { fl_step(&f, 0, ST_RUN, s_ * 1000u, 50, &sh, &be); b += sh + be; } ck("  다른 코스에서는 없음", !b);
    f.st = 0; first = -1; b = 0; for (int s_ = 0; s_ < 5400; s_++) { fl_step(&f, 1, ST_RUN, s_ * 1000u, s_ > 1200 ? 25 : 50, &sh, &be); b += be; if (be && first < 0) first = s_; } ck("  20분에 30 % 로 읽혀도 45분에야 알림", first == 2700 && b == 4); }
  printf("전체 %d, 불합격 %d\n", n, bad); return bad != 0; }
