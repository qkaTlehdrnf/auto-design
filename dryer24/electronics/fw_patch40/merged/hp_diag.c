#include "hp_diag.h"
#include <math.h>
// 냉매 회로 문턱값: hp10 sim2 특징표 (diag/sig_d5.json, 증발기 Ø5 2회로, 45 Hz, 빈 드럼, 실내 23/35 C) + NTC 오차 각 ±1 K. 계산값이라 시제품 충전 시험 뒤 다시 정함
// 냉매 회로 불합격 (누설이나 막힘, 어느 쪽인지는 말하지 않음; 법률 12-31) = 흡입 과열도 + (토출관 - 응축 중간 관). 과열도 하나 (옛 문턱 14 K) 로는 30 % 부족을 놓침
#define S_REFC_140 23.0f  // 실내 23 C. 정상 17.4, 30 % 부족 28.3 (오차 ±4)
#define S_REFC_114 29.0f  // 실내 23 C. 정상 23.1, 30 % 부족 35.0. 140 g 문턱을 쓰면 정상 제품이 E31 로 읽힘
#define S_PER_K     0.41f // 실내 1 K 마다
#define X_CAP      4.0f   // 응축기 출구 관 - 드럼 출구 공기. 정상 7~10 K, 관이 막히면 1 K 아래
#ifndef COND_NTC_MID
#define COND_NTC_MID 1        // 1 = 응축 NTC 가 응축기 중간 관 (QA 동의 12-26, 고압 보호용). 0 = 예전 출구 관
#endif
#define X_CAP_MID 12.6f   // 실내 23 C. 중간 관이면 관이 막힐 때 값이 오른다. 정상 9.8~10.3, 안지름 -20 % 13.8 (겹침: 23 C 에서는 E31 로 나올 수 있음, 조치는 더 안전한 쪽)
#define X_CAP_PER_K 0.18f // 실내 1 K 마다. 35 C 에서 14.8 (정상 11.3~12.3, 막힘 16.0~17.4)
#define DT_FLOW    7.4f   // 이보다 크면 냉매 판정을 안 함 (필터 판정에는 쓰지 않음). 드럼 입구 - 출구 공기 (빈 드럼), 실내 23 C. 정상 4~5 K, 바람 -35 % 이면 7~8 K. 실내 35 C 는 정상도 6.7 K 까지라 온도로 올림
#define DT_PER_K  0.115f
static void add(DiagOut* o, uint8_t c) { for (int i = 0; i < o->n; i++) if (o->code[i] == c) return; if (o->n < 8) o->code[o->n++] = c; }
void hp_diag(const DiagIn* in, DiagOut* o) {
  o->n = 0; o->sh = o->x_liq = o->dt_air = o->s_refc = NAN; o->refc_skipped = 0;
  if (in->v_in < 90.0f || in->v_in > 264.0f) { add(o, C_LINE); return; }
  if (!in->door_closed) { add(o, C_DOOR); return; }          // 문이 열리면 하드웨어가 구동 전원을 끊어 다음 단계가 의미 없음
  if (in->ipm_fault) { add(o, C_IPM); return; }
  int bad = 0;
  for (int i = 0; i < NTC_N; i++) if (isnan(in->t0[i])) { add(o, (uint8_t)(C_NTC + i)); bad = 1; }
  if (in->cold && !bad) {                                    // 식은 상태: 모두 실내 온도여야 함. 가운데 값에서 5 K 넘게 벗어난 센서
    float s[NTC_N]; for (int i = 0; i < NTC_N; i++) s[i] = in->t0[i];
    for (int i = 0; i < NTC_N; i++) for (int j = i + 1; j < NTC_N; j++) if (s[j] < s[i]) { float q = s[i]; s[i] = s[j]; s[j] = q; }
    for (int i = 0; i < NTC_N; i++) if (fabsf(in->t0[i] - s[NTC_N / 2]) > 5.0f) { add(o, (uint8_t)(C_NTC + i)); bad = 1; }
  }
  if (in->tank_full) add(o, in->float_moved ? C_TANK : C_FLOAT);
  if (in->moist_ohm_open < 5.0e6f || in->moist_ohm_short > 2.0e5f) add(o, C_MOIST);
  if (in->pump_mA < 40.0f) add(o, C_PUMP_OPEN); else if (in->pump_mA > 900.0f) add(o, C_PUMP_JAM);
  if (in->drum_rpm_pct < 50.0f) add(o, in->drum_W > 60.0f ? C_DRUM_JAM : C_DRUM_MOTOR); else if (!in->drum_hall_ok) add(o, in->drum_accel_pct < 30.0f ? C_BELT : C_DRUM_HALL);   // 드럼이 돌면 가속 전류만으로는 벨트를 탓하지 않음 (QA 12-26: 홀 필수, 전류는 보조).   // 정속 전력은 정상과 끊김이 1.3배뿐 (전장 12-26). 정역 기동 가속 전류는 약 4배 (계산), 끊김 14 % 이하, 닳은 펠트 46 % (전장 계산), 문턱은 시제품에서
  int blow_ok = in->blow_rpm_pct >= 80.0f; if (!blow_ok) add(o, C_BLOWER);
  if (in->ipm_fan_pct < 50.0f) add(o, C_IPM_FAN);
  if (in->aux_fan_mA < 40.0f) add(o, C_AUX_FAN);
  if (!in->hp_switch_ok) { add(o, in->hp_tripped ? C_HP_OPEN : C_HP_WIRING); return; }    // 열린 채면 압축기가 못 돈다
  if (in->comp_rpm_pct < 80.0f) { add(o, C_COMP_NOSTART); return; }
  if (bad || !blow_ok) return;                               // 센서·송풍이 나쁘면 냉매 판정을 하지 않음 (멀쩡한 모듈을 바꾸는 일을 막음)
  o->sh = in->t[NTC_SUCTION] - in->t[NTC_EVAP_IN];
  o->x_liq = in->t[NTC_COND_OUT] - in->t[NTC_AIR_OUT];
  o->s_refc = o->sh + in->t[NTC_DISCHARGE] - in->t[NTC_COND_OUT];
  const float da = in->t[NTC_AMB] - 23.0f; const float s_th = (in->charge_g < 127.0f ? S_REFC_114 : S_REFC_140) + S_PER_K * da;
  o->dt_air = in->t[NTC_AIR_IN] - in->t[NTC_AIR_OUT];
  int low_w = in->blow_W < 0.80f * 64.0f;
  if (!COND_NTC_MID && o->x_liq < X_CAP) { add(o, C_CAPILLARY); return; }     // 관 막힘을 먼저: 바람이 줄면 이 값이 오히려 커지므로 겹치지 않음
  // 필터 막힘은 송풍 회전수와 전력으로만 판정함. 온도 차와 방 온도로 필터 번호를 내지 않음 (LAW-29, EP2333149B1, 법률 12-28)
  if (low_w) { add(o, C_FILTER); o->refc_skipped = 2; return; }   // 필터 청소 뒤에도 같으면 C04 코일 청소 (상위 메뉴에서 바꿈)
  if (o->dt_air > DT_FLOW + DT_PER_K * da) { o->refc_skipped = 2; return; }   // 온도 차만 크면 까닭을 말하지 않고 냉매 판정만 안 함
  if (COND_NTC_MID && o->x_liq > X_CAP_MID + X_CAP_PER_K * da) { add(o, C_CAPILLARY); return; }   // 막힘을 먼저: 막혀도 s_refc 가 조금 오름
  if (!(in->charge_g >= 100.0f && in->charge_g <= 150.0f)) { o->refc_skipped = 1; return; }   // 냉매량을 모르면 어느 문턱도 맞지 않음: 140 문턱은 114 g 정상을 E31 로, 114 문턱은 140 g 의 30 % 부족을 놓침. 화면에 "판정 안 함" 을 보일 것
  if (o->s_refc > s_th) add(o, C_REFC);   // 번호 이름 "냉매 회로 불합격 (누설이나 막힘)". 문턱은 고정 값만: 출하 때 값이나 지난 값과 견주지 말 것, 온도가 "떨어졌다" 는 변화로 판정하지 말 것 (법률 12-31, US8595953·AU2011308251 청구항 8)
}
