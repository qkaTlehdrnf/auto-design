// E50 (과열) 소리의 크기와 무늬 (인증 141절 3, 디자인 LCD_REQ 12-31). 처음 10분 80 dBA, 그 뒤 65 dBA 로 1분에 한 번 5초.
//  줄이는 조건: 드럼 출구와 화재 센서가 둘 다 읽히고 둘 다 60 °C 아래. 아니면 80 을 30분까지 이음.
//  다시 80 (10분부터 다시 셈): 읽히는 센서가 70 °C 를 넘거나, 줄인 뒤 가장 낮은 값에서 10 K 오름.
//  서비스 모드에 들어가면 멈춤 (따로 번호 없음). 나올 때 E50 이 남아 있으면 65 dBA 무늬. 잠금은 소리와 상관없이 남음.
//  부저 구동: 2 = 전압을 다 걸기 (80 dBA), 1 = 줄여 걸기 (65 dBA), 0 = 끔. 소리 끄기 설정과 무관
#ifndef FIRE_SOUND_H
#define FIRE_SOUND_H
#include <math.h>
#include <stdint.h>
typedef struct { uint8_t on, quiet, svc; uint32_t t0, tq; float lo[2]; } FireSound;
static inline uint8_t fire_sound(FireSound* f, uint32_t t, uint8_t fire, uint8_t svc, float t_out, float t_fire) {
  if (!fire) { f->on = 0; return 0; }
  const float v[2] = {t_out, t_fire};
  if (!f->on) { f->on = 1; f->quiet = 0; f->svc = 0; f->t0 = t; }
  if (svc) { f->svc = 1; return 0; }
  if (f->svc) { f->svc = 0; f->quiet = 1; f->tq = t; f->lo[0] = f->lo[1] = NAN; }
  if (!f->quiet) {
    const uint8_t cool = v[0] < 60.0f && v[1] < 60.0f;   // NaN 이면 거짓
    if (t - f->t0 >= 1800000u || (t - f->t0 >= 600000u && cool)) { f->quiet = 1; f->tq = t; f->lo[0] = f->lo[1] = NAN; }
  }
  if (f->quiet) for (int i = 0; i < 2; i++) { if (isnan(v[i])) continue; if (isnan(f->lo[i]) || v[i] < f->lo[i]) f->lo[i] = v[i]; if (v[i] > 70.0f || v[i] >= f->lo[i] + 10.0f) { f->quiet = 0; f->t0 = t; } }
  return !f->quiet ? 2u : (t - f->tq) % 60000u < 5000u ? 1u : 0u;
}
#endif
