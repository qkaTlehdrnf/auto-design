// 드럼 전류 제한: 토크 상수 ±10 %, 저항 −20~+40 % (뜨거움) 에서 드럼 입력과 토크
#include "drum_ilim.h"
#include <math.h>
#include <stdio.h>
static int n, bad; static void ck(const char* s, float v, int ok) { n++; bad += !ok; printf("%s %s (%.2f)\n", ok ? "합격" : "불합격", s, (double)v); }
static float pw(float i, float rpm, float k, float r) { return 1.5f * DI_R_OHM * r * i * i + 1.5f * DI_KE * k * rpm * i + 3.5f; }
int main(void) {
  float worst = 0, worst90 = 0, nom = 0, tmin = 9, t90 = 9, t0 = 9; int mono = 1; float last = 9;
  for (int rpm = 0; rpm <= 1283; rpm += 10) {
    const float i = drum_ilim(1, (float)rpm, 98.0f), j = drum_ilim(1, (float)rpm, 90.0f); if (i > last + 1e-6f) mono = 0; last = i;
    nom = fmaxf(nom, pw(i, (float)rpm, 1, 1));
    for (float k = .925f; k < 1.08f; k += .075f) for (float r = .8f; r < 1.41f; r += .2f) { worst = fmaxf(worst, pw(i, (float)rpm, k, r)); worst90 = fmaxf(worst90, pw(j, (float)rpm, k, r)); }
    for (float k = .925f; k < 1.08f; k += .075f) { tmin = fminf(tmin, i / 1.41421f * 1.65f * k); t90 = fminf(t90, j / 1.41421f * 1.65f * k); if (rpm <= 800) t0 = fminf(t0, i / 1.41421f * 1.65f * k); }
  }
  ck("98 V 보통 모터: 드럼 입력 최대 280 W 안", nom, nom <= 280.0f);
  ck("98 V 나쁜 모터: 321 W 안 (압축기 최고 회전수와 겹쳐 PFC 꼭지 17.3 A)", worst, worst <= 321.0f);
  ck("90 V 나쁜 모터: 230 W 안", worst90, worst90 <= 230.0f);
  ck("약한 모터도 800 rpm 까지 1.68 N·m (젖은 10+10 kg) 이상, 찬 모터", t0, t0 >= 1.68f);
  ck("약한 모터도 정속에서 1.3 N·m 이상 (정속 0.79 를 빼고 0.5 가 가속에 남음)", tmin, tmin >= 1.3f);
  ck("90 V 에서도 정속 0.79 N·m 의 1.2배 이상", t90, t90 >= 0.948f);
  ck("회전수가 오르면 제한은 오르지 않음", 0, mono);
  ck("역회전도 같음", drum_ilim(1, -1000, 120), drum_ilim(1, -1000, 120) == drum_ilim(1, 1000, 120));
  ck("전압을 모르면 낮은 쪽", drum_ilim(1, 1283, NAN), drum_ilim(1, 1283, NAN) <= drum_ilim(1, 1283, 90) && drum_ilim(1, 1283, NAN) > 0.8f);
  ck("회전수를 모르면 정속 값보다 낮음", drum_ilim(1, NAN, 120), drum_ilim(1, NAN, 120) < drum_ilim(1, 1283, 120));
  ck("멈춘 드럼은 전류 제한 그대로", drum_ilim(1, 0, 120), drum_ilim(1, 0, 120) == DI_MAX_A);
  { const float tq = DI_MAX_A / 1.41421f * 1.774f; ck("센 모터의 벨트 줄 힘 239 N 안 (읽기 오차 10 % 면 263, 벨트 허용 290 N) (풀리 반지름 10 mm)", tq / 0.0100f, tq / 0.0100f <= 239.0f); ck("거꾸로는 DI_REV_A 까지만, 1000 rpm 위에서는 전력 제한이 함께", drum_ilim(-1, -100, 120), drum_ilim(-1, -100, 120) == DI_REV_A && drum_ilim(-1, -1283, 120) <= drum_ilim(1, 1283, 120)); }
  ck("드럼 46 rpm -> 모터 1,283", drum_motor_cmd(46), fabsf(drum_motor_cmd(46) - 1283.4f) < 1); ck("거꾸로도 같은 크기", drum_motor_cmd(-46), drum_motor_cmd(-46) == -drum_motor_cmd(46)); ck("60 rpm 을 지령해도 1,350 까지", drum_motor_cmd(60), drum_motor_cmd(60) == 1350 && drum_motor_cmd(-60) == -1350); ck("모르는 지령은 0", 0, drum_motor_cmd(NAN) == 0);
  { int up = 1; float p = 0; for (uint32_t t = 0; t <= 600; t++) { const float s = drum_ilim_soft(DI_MAX_A, t); if (s < p) up = 0; p = s; } ck("기동 전류는 내려가지 않고 오름", p, up && p == DI_MAX_A); ck("0.3초까지 0.25~0.35 N·m", DI_SOFT_A / 1.41421f * 1.65f, drum_ilim_soft(DI_MAX_A, 299) == DI_SOFT_A && fabsf(DI_SOFT_A / 1.41421f * 1.65f - .3f) < .05f); ck("0.5초에 상한", 0, drum_ilim_soft(DI_MAX_A, 500) == DI_MAX_A); ck("전력 제한이 더 낮으면 그것", 0, drum_ilim_soft(0.2f, 100) == 0.2f); }
  printf("드럼 전류 제한 %d, 불합격 %d\n", n, bad); return bad != 0; }
