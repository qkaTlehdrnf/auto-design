#include "ke_meas.h"
#include <stdio.h>
#include <math.h>
#include <string.h>
static int bad, n; static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격 %s\n", s); } }
static uint32_t rs = 5; static float rnd(void) { rs = rs*1664525u + 1013904223u; return (float)(rs >> 8)/8388608.f - 1.f; }
static const KeCfg C = {0.050f, -0.002f, 25.f, 400.f, 1500.f, 0.05f};
static uint8_t coast(KeMeas* k, float g, float tm, float t_read, float v_err, float dead, uint8_t normal, float w0, float refc) { ke_begin(k, normal); float w = w0, lam = C.lam_nom*g*(1 + C.alpha*(tm-25)); while (w > 20) { ke_sample_1ms(k, &C, rnd()*.3f, lam*w*(1+v_err)+dead+rnd()*.5f, refc+rnd()*.02f, rnd()*.02f, w); w -= w*.00025f + .05f; } return ke_end(k, &C, t_read); }
int main(void) { KeMeas k; float worst = 0;
  for (int i = 0; i < 27; i++) { float g = .92f + .08f*(i%3), dT = (i/3%3-1)*8.f, ve = (i/9-1)*.01f; ke_init(&k, 1, 0); for (int r = 0; r < 20; r++) coast(&k, g, 45, 45+dT, ve, .6f, 1, 1200, 0); float e = fabsf(k.gain/g - 1); if (e > worst) worst = e; } ck("전압 ±1 %, 온도 ±8 K, 죽은 시간 0.6 V", worst < .03f); printf("토크 상수 오차 최악 %.1f %%\n", worst*100);
  ke_init(&k, 1, 0); ck("비정상 종료는 안 잼", !coast(&k, .95f, 45, 45, 0, 0, 0, 1200, 0) && k.gain == 1 && k.runs == 0); ck("너무 느리게 시작", !coast(&k, .95f, 45, 45, 0, 0, 1, 380, 0)); ck("전류가 남음", !coast(&k, .95f, 45, 45, 0, 0, 1, 1200, .2f)); ck("범위 밖은 버림", !coast(&k, 1.4f, 45, 45, 0, 0, 1, 1200, 0) && k.gain == 1); ck("온도 고장", !coast(&k, .95f, 45, NAN, 0, 0, 1, 1200, 0));
  ck("정상", coast(&k, .95f, 45, 45, 0, 0, 1, 1200, 0) && fabsf(k.gain-.95f) < .01f); ck("NaN 전압", (ke_begin(&k, 1), ke_sample_1ms(&k, &C, NAN, 1, 0, 0, 800), k.n == 0)); ke_init(&k, NAN, 3); ck("저장값 깨짐", k.gain == 1); ke_init(&k, .95f, 0xFFFF); ck("빈 EEPROM", k.gain == 1); ck("Kt", fabsf(ke_kt(&C, 1, 4, 25) - .3f) < 1e-4f);
  printf("토크 상수 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
