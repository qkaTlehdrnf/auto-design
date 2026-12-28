// 24인치 히트펌프 건조기 컨트롤러 (ESP32). 제어 규칙은 hp_ctrl.c (HIL 시험과 같은 코드).
// 핀
//   GPIO34 ADC : 드럼 입구 공기 NTC 10k B3950      GPIO35 ADC : 응축기 출구 배관 NTC 10k
//   GPIO36 ADC : 토출관 NTC 100k (고온형)            GPIO32 ADC : 수분 전극 (GPIO25 로 펄스 여기)
//   GPIO27 IN  : 도어 스위치 감시 (닫힘 LOW)          GPIO26 IN  : 시작 버튼
//   GPIO33 IN  : 물통 만수 플로트 (만수 LOW)          GPIO39 IN  : 고압 스위치 감시 (정상 HIGH, 차단은 배선이 직접)
//   GPIO16 OUT : 압축기 릴레이 (고압 스위치와 직렬)    GPIO17/18 OUT : 드럼 모터 정/역 릴레이 (인터록)
//   GPIO19 OUT : 보조 냉각팬 (MOSFET)                 GPIO21 OUT : 응축수 펌프 (트라이악)
//   GPIO22 PWM : BLDC 송풍기 속도 (25 kHz)            GPIO23 OUT : 부저
#include <Arduino.h>
#include <math.h>
extern "C" {
#include "hp_ctrl.h"
}
const int P_TIN = 34, P_TCOND = 35, P_TDIS = 36, P_MOIST = 32, P_MEXC = 25, P_DOOR = 27, P_BTN = 26,
          P_TANK = 33, P_HPS = 39, P_COMP = 16, P_FWD = 17, P_REV = 18, P_AUX = 19, P_PUMP = 21, P_FAN = 22, P_BUZ = 23;
HpCtrl ctrl;

float ntcC(int pin, float r25, float beta, float rup) {
  int raw = 0; for (int i = 0; i < 16; i++) raw += analogRead(pin);
  float v = raw / 16.0f / 4095.0f;
  if (v < 0.01f || v > 0.99f) return NAN;
  float r = rup * v / (1.0f - v);
  return 1.0f / (logf(r / r25) / beta + 1.0f / 298.15f) - 273.15f;
}
// 전극 비율 -> 수분율. 면 수건으로 교정한 표 (교정 전 기본값, 실기에서 다시 채움)
float moistPct() {
  digitalWrite(P_MEXC, HIGH); delayMicroseconds(200);
  float r = analogRead(P_MOIST) / 4095.0f; digitalWrite(P_MEXC, LOW);
  static const float R[] = {0.05f, 0.30f, 0.55f, 0.75f, 0.88f, 0.95f};
  static const float M[] = {60.f, 30.f, 15.f, 8.f, 3.f, 0.f};
  if (r <= R[0]) return M[0];
  for (int i = 1; i < 6; i++) if (r <= R[i]) return M[i - 1] + (M[i] - M[i - 1]) * (r - R[i - 1]) / (R[i] - R[i - 1]);
  return 0.f;
}
void setup() {
  int outs[] = {P_COMP, P_FWD, P_REV, P_AUX, P_PUMP, P_BUZ, P_MEXC};
  for (int p : outs) { pinMode(p, OUTPUT); digitalWrite(p, LOW); }
  pinMode(P_DOOR, INPUT_PULLUP); pinMode(P_BTN, INPUT_PULLUP); pinMode(P_TANK, INPUT_PULLUP); pinMode(P_HPS, INPUT);
  ledcAttach(P_FAN, 25000, 8);
  hp_init(&ctrl, PRG_COTTON);
}
void loop() {
  static uint32_t last = 0; uint32_t now = millis();
  if (now - last < 1000) return;
  last = now;
  HpIn in; HpOut o;
  in.t_ms = now; in.t_drum_in = ntcC(P_TIN, 10000, 3950, 10000); in.t_cond = ntcC(P_TCOND, 10000, 3950, 10000);
  in.t_dis = ntcC(P_TDIS, 100000, 4100, 4700); in.moist_pct = moistPct();
  in.door_closed = digitalRead(P_DOOR) == LOW; in.tank_full = digitalRead(P_TANK) == LOW;
  in.hp_switch_ok = digitalRead(P_HPS) == HIGH; in.start_pressed = digitalRead(P_BTN) == LOW;
  hp_step(&ctrl, &in, &o);
  digitalWrite(P_COMP, o.comp); digitalWrite(P_AUX, o.aux_fan); digitalWrite(P_PUMP, o.pump); digitalWrite(P_BUZ, o.buzzer);
  digitalWrite(P_FWD, LOW); digitalWrite(P_REV, LOW);        // 방향 바꿀 때 두 릴레이가 동시에 붙지 않게 먼저 끔
  if (o.drum_dir == 1) digitalWrite(P_FWD, HIGH); else if (o.drum_dir == 2) digitalWrite(P_REV, HIGH);
  ledcWrite(P_FAN, o.fan_pct * 255 / 100);
}
