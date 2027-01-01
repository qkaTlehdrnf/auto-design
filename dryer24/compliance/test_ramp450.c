// 인증 229절: 모터 지령 오름 a rpm/s 로 기동할 때 드럼 홀 판정·재시도 창이 맞는가. 축 "돎" = 지령의 절반을 200 ms (rx_status.c)
#include "drum_hall.h"
#include <stdio.h>
int main(void) { float A[] = {900, 450, 360, 300, 230, 200};
  for (int i = 0; i < 6; i++) { int f = 0, n = 0, late = 0; uint32_t ok_at = 0, e22 = 0;
    for (int slip = 0; slip < 2; slip++) for (int one = 0; one < 2; one++) for (float ph = 0; ph < 2; ph += .05f) {
      DrumHall d; drum_hall_init(&d); float th = ph; uint32_t e = 0, hi = 0; int k = (int)ph; uint8_t c = 0; float m = 0;
      for (uint32_t t = 10; t < 60000; t += 10) { m += A[i] * .01f; if (m > 1283) m = 1283; const uint8_t hot = m >= 641.5f; if (hot && !hi) hi = t; const uint8_t ok = hi && t - hi >= 200; if (ok && !ok_at) ok_at = t;
        uint8_t ne = 0; if (!slip) th += m / 27.9f / 60 * 2 * .01f; if ((int)th > k) { k = (int)th; if (!(one && (k & 1))) { ne = 1; e = t; } }
        if (t % 100 == 0 || ne) if ((c = drum_hall_step(&d, t, 1, 46, ne, e, ok))) { if (slip) e22 = t; break; } }
      if (!slip) { n++; f += c != 0; } }
    late = ok_at > 3000; printf("%4.0f rpm/s: 정속까지 %.2f s, 축 확인 %.2f s (재시도 창 3 s %s), 정상 %d 가운데 헛 E22 %d, 완전 미끄럼 E22 %.1f s\n", A[i], 1283 / A[i], ok_at / 1e3, late ? "넘음" : "안", n, f, e22 / 1e3); } return 0; }
