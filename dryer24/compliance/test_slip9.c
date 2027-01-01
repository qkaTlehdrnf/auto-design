// 인증 227절: 초안 9 벨트 미끄럼. 드럼이 지령의 r 배로만 돌 때 (축은 돈다고 확인), 신호 끊김·잡음이 섞일 때 언제 서는가
#include "drum_hall.h"
#include <stdio.h>
static float go(float r, int one, int mode, uint32_t t0, uint8_t* code, uint8_t* half) {   // mode 1: 2.9초마다 통신 255 한 번, 2: 2.9초마다 축 0 한 번, 3: 드럼 멈춤 + 2.5초마다 잡음. t0: 이때부터 미끄러짐
  DrumHall d; drum_hall_init(&d); float th = .5f; uint32_t e = 0; int k = 0;
  for (uint32_t t = 100; t < 3600000u; t += 100) { const float q = t < t0 ? 1.f : r; uint8_t ne = 0; th += q * 46 / 60.f * 2 * .1f;
    if (th >= 1) { th -= 1; if (!(one && (k & 1))) { ne = 1; e = t; } k++; }
    if (mode == 3 && t >= t0 && t % 2500 == 0) { ne = 1; e = t; }
    uint8_t ok = t < 700 ? 0 : 1; if (mode == 1 && t % 2900 == 0) ok = 255; if (mode == 2 && t % 2900 == 0) ok = 0;
    if ((*code = drum_hall_step(&d, t, 1, 46, ne, e, ok))) { *half = d.half; return (t - (t0 > 100 ? t0 : 0)) / 1000.f; } }
  *half = d.half; return 0; }
int main(void) { uint8_t c, h; float x;
  for (float r = 0; r < 1.16f; r += .05f) { x = go(r, 0, 0, 100, &c, &h); printf("드럼 %3.0f %% : %6.1f s E%d 기록 %d | 자석 하나: ", r * 100, x, c, h); x = go(r, 1, 0, 100, &c, &h); printf("%6.1f s E%d 기록 %d\n", x, c, h); }
  for (int m = 1; m < 4; m++) { x = go(0, 0, m, 100, &c, &h); printf("완전 미끄럼 방해 %d 처음부터: %.1f s E%d", m, x, c); x = go(0, 0, m, 600000, &c, &h); printf(" | 도는 중: %.1f s E%d\n", x, c); }
  x = go(0, 0, 0, 600000, &c, &h); printf("도는 중 완전 미끄럼: %.1f s E%d\n", x, c); return 0; }
