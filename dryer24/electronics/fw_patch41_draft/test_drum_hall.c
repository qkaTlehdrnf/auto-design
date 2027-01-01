#include "drum_hall.h"
#include <stdio.h>
#include <math.h>
// kind: 0 정상 1 벨트 끊김 2 걸림 3 회전 30 % 4 홀 고장 (신호 없음) 5 정상 + 잡음 신호 6 끊김 + 통신 없음 7 정상 90 % 8 자석 하나 떨어짐 (멈추면 안 됨)
static int run(int kind, float rpm, float ph0, uint32_t t0, uint32_t tf, uint32_t *lat) {
  DrumHall d; drum_hall_init(&d); float th = ph0, w = 0; uint32_t edge = t0; uint8_t ne = 0; int f = 0; uint32_t dt = 5; *lat = 0;
  for (uint32_t k = 0; k < 1200000u; k += dt) { uint32_t t = t0 + k, p = k % 276000u; uint8_t dir = p < 240000u ? 1 : p < 243000u ? 0 : p < 273000u ? 2 : 0;
    int bad = k >= tf; float tgt = dir ? rpm : 0; if (bad && (kind == 1 || kind == 2 || kind == 6)) tgt = 0; if (bad && kind == 3) tgt *= .3f; if (kind == 7) tgt *= .9f;
    float lim = rpm * dt / 1000.f; w += tgt - w > lim ? lim : tgt - w < -lim ? -lim : tgt - w; float o = th; th += w / 60.f * dt * .001f * 2.f;   // 자석 2개: th 1 = 반 바퀴
    if (floorf(th) != floorf(o) && !(bad && kind == 4) && !(bad && kind == 8 && ((long)floorf(th) & 1))) { edge = t; ne = 1; } if (th > 1000) th -= 1000;
    if (kind == 5 && k % 7300u < dt && dir) { edge = t; ne = 1; }
    if (k % 100u == 0) { f = drum_hall_step(&d, t, dir, rpm, ne, edge, bad && kind == 2 ? 0 : bad && kind == 6 ? 255 : 1); ne = 0;
      if (f) { *lat = k - tf; if (!bad || kind == 0 || kind == 5 || kind == 7 || kind == 8) return -f; return f; } } }
  if (kind == 8 && !d.half) return -1000;
  if ((kind == 0) && d.half) return -1001;
  return 0; }
// 초안 9 벨트 미끄럼: 반환 = 멈춘 시각 (ms, 0 = 안 멈춤). mk: 축이 돈다고 확인되기 시작한 시각, v: 드럼 회전 (rpm, 0 = 안 돎), ph: 첫 자석까지 (신호 간격의 몇 배), one: 자석 하나
static uint32_t spin9(uint32_t mk, float v, float ph, int one, int mok, uint32_t end, uint8_t* code) {
  DrumHall d; drum_hall_init(&d); float th = 1.0f - ph; uint32_t e = 0; int k = 0;
  for (uint32_t t = 100; t < end; t += 100) { uint8_t ne = 0; if (t >= mk) th += v / 60.0f * 2.0f * 0.1f; if (th >= 1.0f) { th -= 1.0f; if (!(one && (k & 1))) { ne = 1; e = t; } k++; }
    if ((*code = drum_hall_step(&d, t, 1, 46, ne, e, (uint8_t)(t < mk && mok != 255 ? 0 : mok)))) return t; }
  return 0; }
// 초안 10 조금 미끄러짐 (인증 227절의 test_slip9 를 따름): 반환 = 멈춘 초 (0 = 한 시간 동안 안 멈춤). swap: 정방향 240초·쉼 3·거꾸로 30·쉼 3, 거꾸로에서만 미끄러짐
static float slip10(float r, int one, int noise, int swap, uint8_t* code, uint8_t* note) {
  DrumHall d; drum_hall_init(&d); float th = .5f; uint32_t e = 0; int k = 0; uint32_t z = 7;
  for (uint32_t t = 100; t < 3600000u; t += 100) { uint8_t ne = 0; const uint32_t q = t % 276000u; const uint8_t dir = !swap || q < 240000u ? 1 : q < 243000u || q >= 273000u ? 0 : 2; float v = !swap || dir == 2 ? r : 1; if (!dir) v = 0;
    th += v * 46 / 60.f * 2 * .1f; if (th >= 1) { th -= 1; if (!(one && (k & 1))) { ne = 1; e = t; } k++; }
    z = z * 1103515245u + 12345u; if (noise && (z >> 16) % 70u == 0) { ne = 1; e = t; }
    if ((*code = drum_hall_step(&d, t, dir, 46, ne, e, 1))) { *note = d.note; return t / 1000.f; } }
  *note = d.note; return 0; }
int main(void) { const char *N[] = {"정상","벨트 끊김","걸림","회전 30 %로 미끄러짐","홀 고장","정상+잡음","끊김+통신 없음","정상 90 %", "자석 하나 떨어짐"}; int want[] = {0,22,23,22,22,0,22,0,0}, bad = 0, n = 0; float R[] = {20,30,46,50};
  for (int k = 0; k < 9; k++) { uint32_t mx = 0; for (int r = 0; r < 4; r++) for (int a = 0; a < 5; a++) for (int z = 0; z < 2; z++) for (int j = 0; j < 4; j++) {
      uint32_t T[] = {0, 100000u, 239500u, 250000u}, l; int g = run(k, R[r], a * .2f, z ? 0xFFFF0000u : 0u, T[j], &l); n++; if (g != want[k]) { bad++; if (bad < 12) printf("틀림 %s rpm %.0f 위상 %.1f 시각 %u: %d\n", N[k], R[r], a*.2f, T[j], g); } if (g > 0 && l > mx) mx = l; }
    printf("%s: 가장 늦은 감지 %.1f s\n", N[k], mx / 1000.f); }
  int n9 = 0; { uint8_t c; uint32_t x = spin9(700, 0, 1, 0, 1, 60000, &c); int ok = c == 22 && x >= 3500 && x <= 4000; n9 += !ok; printf("초안 9: 벨트가 처음부터 미끄러지면 %.1f s 에 E%d %s\n", x / 1000.0, c, ok ? "합격" : "불합격");
    int f = 0, m = 0; for (uint32_t mk = 300; mk <= 2900; mk += 200) for (float p = 0.05f; p < 1.01f; p += 0.05f) for (int o = 0; o < 2; o++) { f += spin9(mk, 46, p, o, 1, 60000, &c) != 0; m++; }
    n9 += f != 0; printf("  정상 기동 (늦은 기동, 자석 하나도) %d 가지 가운데 헛 E22 %d %s\n", m, f, f ? "불합격" : "합격");
    x = spin9(0, 0, 1, 0, 255, 60000, &c); ok = x >= 8000; n9 += !ok; printf("  통신이 없어 모르면 지금대로 %.1f s %s\n", x / 1000.0, ok ? "합격" : "불합격"); x = spin9(60000, 0, 1, 0, 0, 59000, &c); ok = c == 23 && x >= 8000; n9 += !ok; printf("  축이 안 돌면 E22 가 아님: %.1f s E%d %s\n", x / 1000.0, c, ok ? "합격" : "불합격"); }
{ uint8_t c, m; for (int i = 0; i <= 23; i++) { const float r = i * .05f; const float x = slip10(r, 0, 0, 0, &c, &m); const int half = i == 9 || i == 10, stop = r < .849f && !half, ok = stop ? c == 22 && x < 60 : !c && m == half; n9 += !ok; n++; if (!ok || i == 9 || i == 10 || i == 16 || i == 17 || i == 18) printf("초안 10: 드럼 %d %%: %.1f s E%d 알림 %d %s\n", i * 5, x, c, m, ok ? "합격" : "불합격"); }
    for (int i = 0; i < 4; i++) { const float r = .90f + .04f * i, x = slip10(r, 1, 0, 0, &c, &m); const int ok = !c && m; n9 += !ok; n++; printf("  자석 하나, 드럼 %.0f %%: %.1f s E%d 알림 %d %s\n", r * 100, x, c, m, ok ? "합격" : "불합격"); }
    { DrumHall d; drum_hall_init(&d); float th = .5f; uint32_t e = 0; uint8_t f = 0; for (uint32_t t = 100; t < 600000u && !f; t += 100) { uint8_t ne = 0; th += ((t + 14900u) / 20000u & 1u ? .5f : .9f) * 46 / 60.f * 2 * .1f; if (th >= 1) { th -= 1; ne = 1; e = t; } f = drum_hall_step(&d, t, 1, 46, ne, e, 1); if (t < 40000u && d.note) f = 99; }
      const int ok = f != 99 && d.note; n9 += !ok; n++; printf("  50 %% 와 90 %% 를 오감: E%d 알림 %d %s\n", f, d.note, ok ? "합격" : "불합격"); }
    { const float x = slip10(1, 0, 1, 1, &c, &m); const int ok = !c && !m; n9 += !ok; n++; printf("  정상 + 잡음 (평균 7초마다): %.1f s E%d 알림 %d %s\n", x, c, m, ok ? "합격" : "불합격"); }
    { const float x = slip10(.6f, 0, 0, 1, &c, &m); const int ok = c == 22 && x < 1000; n9 += !ok; n++; printf("  거꾸로 돌 때만 60 %%: %.0f s E%d %s\n", x, c, ok ? "합격" : "불합격"); } }
    bad += n9; printf("사례 %d, 불합격 %d\n", n, bad); return bad != 0; }
