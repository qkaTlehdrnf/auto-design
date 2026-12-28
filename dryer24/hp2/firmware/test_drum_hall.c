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
int main(void) { const char *N[] = {"정상","벨트 끊김","걸림","회전 30 %로 미끄러짐","홀 고장","정상+잡음","끊김+통신 없음","정상 90 %", "자석 하나 떨어짐"}; int want[] = {0,22,23,22,22,0,22,0,0}, bad = 0, n = 0; float R[] = {20,30,46,50};
  for (int k = 0; k < 9; k++) { uint32_t mx = 0; for (int r = 0; r < 4; r++) for (int a = 0; a < 5; a++) for (int z = 0; z < 2; z++) for (int j = 0; j < 4; j++) {
      uint32_t T[] = {0, 100000u, 239500u, 250000u}, l; int g = run(k, R[r], a * .2f, z ? 0xFFFF0000u : 0u, T[j], &l); n++; if (g != want[k]) { bad++; if (bad < 12) printf("틀림 %s rpm %.0f 위상 %.1f 시각 %u: %d\n", N[k], R[r], a*.2f, T[j], g); } if (g > 0 && l > mx) mx = l; }
    printf("%s: 가장 늦은 감지 %.1f s\n", N[k], mx / 1000.f); }
  printf("사례 %d, 불합격 %d\n", n, bad); return bad != 0; }
