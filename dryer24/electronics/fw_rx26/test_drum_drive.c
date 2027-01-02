// 드럼 모터 지령 (41판 초안 10): 속도 제어 + 간단한 모터·드럼 모형에 drum_drive 를 그대로 붙여 전류가 상한을 넘지 않는지, 기동·반전·걸림을 봄. 모형 값은 가정
#include "drum_drive.h"
#include <math.h>
#include <stdio.h>
#include <string.h>
static int n, bad; static void ck(const char* s, float v, int ok) { n++; bad += !ok; printf("%s %s (%.2f)\n", ok ? "합격" : "불합격", s, (double)v); }
static DrumDrive d; static float w, integ, iq, kt, load, imax_seen, over; static int jam, naive, wind, wet; static float jump;   // wind: 적분을 안 묶음, jump: 축이 지령보다 앞선 최대 rpm
 static uint32_t t;   // w: 모터 rpm, load: 모터 축 N·m, naive: 상한을 안 거침 (시험이 정말 보는지)
static void boot(void) { memset(&d, 0, sizeof d); w = integ = iq = imax_seen = over = 0; jam = wet = 0; kt = 1.65f / 1.41421f; load = .79f; t = 0; }
static void ms(float cmd, float v, int ok) {
  if (wet && fabsf(w) > 650) load = 1.07f;   // 젖은 10+10 kg: 처음 들어 올릴 때만 뭉친 토크, 돌고 나면 고른 짐 (0.95 x 1.13)
  drum_drive_1ms(&d, cmd, w, w * DM_KE, v, (uint8_t)ok);
  if (!d.pwm) { integ = 0; iq = 0; } else { const float e = d.ref - w; integ += e * .0005f; if (wind) { if (integ > 20) integ = 20; if (integ < -20) integ = -20; } const float c = e * .02f + integ; iq = naive ? c : wind ? drum_drive_iq(&d, c) : drum_drive_pi(&d, e * .02f, &integ); if (fabsf(w) > 1 && fabsf(w) - fabsf(d.ref) > jump) jump = fabsf(w) - fabsf(d.ref); }
  const float lim = drum_ilim(d.dir, w, v) + 1e-4f; if (fabsf(iq) > lim) over++; if (fabsf(iq) > imax_seen) imax_seen = fabsf(iq);
  const float tq = iq * kt, J = 1.1e-3f; float a = tq; if (fabsf(w) > 1) a -= w > 0 ? load : -load; else a = fabsf(tq) > load ? tq - (tq > 0 ? load : -load) : 0;
  const float o = w; if (jam) w = 0; else { w += a / J * 9.549f * .001f; if (o * w < 0 && fabsf(tq) < load) w = 0; if (fabsf(w) <= 1 && fabsf(tq) < load) w = 0; } t++; }
static void go(uint32_t k, float cmd) { while (k--) ms(cmd, 120, 1); }
int main(void) {
  boot(); go(3500, 46); ck("보통 짐: 3.5초 안에 정속 1,283", w, fabsf(w - 1283) < 30 && d.mon.turning); ck("  전류가 상한을 넘은 적 없음", over, over == 0);
  go(3000, 0); ck("  지령 0: 전류 0, 멈춤", w, !d.pwm && w == 0 && iq == 0); go(3500, -46); ck("  거꾸로 정속", w, fabsf(w + 1283) < 30 && over == 0);
  boot(); wet = 1; load = 1.68f; kt *= .925f; go(3000, 46); ck("찬 약한 모터 + 젖은 10+10 kg (1.68): 3초 안에 돈다고 확인", w, d.mon.turning && over == 0);
  boot(); wet = 1; load = 1.792f; kt *= .925f; go(3000, 46); ck("롤러 가지 (1.74) 에 +3 % 를 더한 짐, 찬 약한 모터: 3초 안에 돈다고 확인 (QA 01-02)", w, d.mon.turning && over == 0);
  boot(); wet = 1; load = 1.605f; kt *= .82f; go(3000, 46); ck("뜨거운 (80 °C) 약한 모터 + 90 % 까지 마른 때 (1.605): 3초 안에 돈다고 확인", w, d.mon.turning && over == 0);
  for (int k = 0; k < 4; k++) { boot(); const float v = k & 1 ? 90 : 120; load = k & 2 ? (k & 1 ? 1.47f : 1.68f) : .79f; if (k & 2) { kt *= .925f; wet = 1; } uint32_t a0 = 0, f0 = 0, t2 = 0, t9 = 0; for (int i = 0; i < 6000; i++) { ms(46, v, 1); if (!a0 && d.mon.turning) a0 = t; if (!f0 && w > 1270) f0 = t; if (!t2 && w >= 200) t2 = t; if (!t9 && w >= 1100) t9 = t; }
    printf("  %s, %.0f V: 정속의 절반 확인 %.2f s, 정속 %.2f s, 200→1,100 rpm 오름 %.0f rpm/s, 6초 뒤 %.0f rpm\n", k & 2 ? "약한 모터 + 젖은 빨래 (120 V 1.68, 90 V 1.47 N·m)" : "보통 짐", v, a0 / 1000.0, f0 / 1000.0, t9 ? 900000.0 / (t9 - t2) : 0, w); if (k != 3) ck("  실제 축의 오름 500 rpm/s 아래", t9 ? 900000.f / (t9 - t2) : 0, t9 && 900000.f / (t9 - t2) < 500); ck("  재시도 판정 3초 안에 확인", a0 / 1000.f, a0 && a0 < 2800); ck("  지령의 오름 450 rpm/s 이하", DD_RAMP_RPM_S, DD_RAMP_RPM_S <= 450); }
  boot(); go(3000, 46); { float m = 0; for (int i = 0; i < 400; i++) { const float p = w; ms(-46, 120, 1); if (d.pwm && d.dir < 0 && p > DD_STOP_RPM) m = 1; } ck("쉬지 않고 방향이 뒤집혀도 느려진 뒤에만 거꾸로 전류", m, m == 0); } go(3000, -46); ck("  그 뒤 거꾸로 정속", w, fabsf(w + 1283) < 30);
  boot(); jam = 1; { uint32_t on = 0; for (int k = 0; k < 3; k++) { for (int i = 0; i < 3000; i++) { ms(46, 120, 1); on += d.pwm; } go(3000, 0); } ck("걸림: 3초 시도 세 번은 다 나감", on / 1000.f, on >= 8990); ck("  걸린 채 전류 상한", imax_seen, imax_seen <= DI_MAX_A + 1e-4f); }
  boot(); jam = 1; { uint32_t on = 0; for (int i = 0; i < 600000; i++) { ms(46, 120, 1); on += d.pwm; } ck("본체 칩이 지령을 안 끊어도 4초에 끊고 다시 안 냄", on / 1000.f, on <= 4001); go(3000, 0); on = 0; for (int i = 0; i < 1000; i++) { ms(46, 120, 1); on += d.pwm; } ck("  지령이 3초 0 이면 다시", on / 1000.f, on > 990); }
  boot(); jam = 1; { uint32_t on = 0; for (int k = 0; k < 200; k++) { for (int i = 0; i < 1000; i++) { ms(46, 120, 1); on += d.pwm; } go(500, 0); } ck("짧게 껐다 켜도 모두 4초까지만", on / 1000.f, on <= 4001); }
  boot(); go(3000, 46); ms(46, 120, 0); ck("15 V·버스·과전류 이상: 바로 끊음", iq, !d.pwm && iq == 0); go(3500, 46); ck("  사라지면 처음부터 천천히", w, fabsf(w - 1283) < 30 && over == 0);
  boot(); for (int i = 0; i < 3000; i++) ms(46, 90, 1); ck("90 V: 제한 안에서 정속", w, fabsf(w - 1283) < 60 && over == 0);
  boot(); go(3000, 46); ck("모르는 전류 지령은 0", 0, drum_drive_iq(&d, NAN) == 0 && drum_drive_iq(&d, INFINITY) == 0); ck("  큰 지령은 상한", drum_drive_iq(&d, 9), drum_drive_iq(&d, 9) == d.i_max && drum_drive_iq(&d, -9) == -d.i_max && d.i_max <= DI_MAX_A);
  boot(); drum_drive_1ms(&d, NAN, 0, 0, 120, 1); ck("모르는 지령: 안 켬", 0, !d.pwm); drum_drive_1ms(&d, 46, NAN, NAN, 120, 1); ck("회전수를 모르면 새로 안 켬", 0, !d.pwm);
  boot(); naive = 1; jam = 1; go(3000, 46); naive = 0; ck("(확인) 상한을 안 거치면 이 시험이 잡음", imax_seen, over > 0 && imax_seen > DI_MAX_A);
  for (int k = 0; k < 4; k++) { boot(); load = k & 1 ? 1.68f : .79f; wind = k > 1; jump = 0; go(4000, 46); if (k < 2) ck("처음 움직일 때 지령보다 튀지 않음", jump, jump < 30 && over == 0 && d.mon.turning); else ck("  (확인) 적분을 안 묶으면 튐", jump, jump > 100); } wind = 0;
  { float q = 5; drum_drive_pi(&d, 0, &q); ck("적분은 상한까지만", q, q == d.i_max); q = NAN; ck("  모르는 값이면 0", 0, drum_drive_pi(&d, 0, &q) == 0 && q == 0); go(3000, 0); q = 1; ck("  전류를 안 줄 때는 적분 0", 0, drum_drive_pi(&d, 1, &q) == 0 && q == 0); }
  printf("드럼 모터 지령 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
