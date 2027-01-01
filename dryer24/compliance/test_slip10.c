// 인증 228절: 초안 10. 경계 (43~54 %) 와, 미끄럼이 창마다 오르내릴 때
#include "drum_hall.h"
#include <stdio.h>
static float go(float a, float b, uint32_t per, int one, uint8_t* c, uint8_t* note) { DrumHall d; drum_hall_init(&d); float th = .5f; uint32_t e = 0; int k = 0;
  for (uint32_t t = 100; t < 14400000u; t += 100) { const float q = ((t - 100) / per) & 1 ? b : a; uint8_t ne = 0; th += q * 46 / 60.f * 2 * .1f;
    if (th >= 1) { th -= 1; if (!(one && (k & 1))) { ne = 1; e = t; } k++; }
    if ((*c = drum_hall_step(&d, t, 1, 46, ne, e, t >= 700))) { *note = d.note; return t / 1000.f; } } *note = d.note; return 0; }
int main(void) { uint8_t c, n; for (float r = .40f; r < .565f; r += .01f) { float x = go(r, r, 1000, 0, &c, &n); printf("%.0f%%: %.0fs E%d 알림%d  ", r * 100, x, c, n); } puts("");
  float P[][2] = {{.5f,.7f},{.5f,.6f},{.48f,.8f},{.5f,.9f},{.6f,.9f},{.7f,1.f}}; uint32_t T[] = {20000, 30000, 60000, 7000};
  for (int i = 0; i < 6; i++) { printf("%.0f<->%.0f%%: ", P[i][0]*100, P[i][1]*100); for (int j = 0; j < 4; j++) { float x = go(P[i][0], P[i][1], T[j], 0, &c, &n); printf("%us마다 %.0fs E%d 알림%d | ", T[j]/1000, x, c, n); } puts(""); } return 0; }
