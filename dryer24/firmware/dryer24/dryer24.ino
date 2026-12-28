// 24인치 배기식 건조기 컨트롤러 (ESP32 DevKit, Arduino 코어 2.x/3.x)
// 제어 규칙은 sim_dry.py 와 같다. 안전 장치(온도퓨즈, 하이리밋, 도어 스위치, K1 보조접점)는
// 배선으로 따로 걸려 있어서, 이 펌웨어가 멈추거나 SSR 이 붙어도 히터가 과열되지 않는다.
//
// 핀
//   GPIO34 ADC  : 배기 NTC 10k B3950 (위쪽 10k 풀업 3.3V)
//   GPIO35 ADC  : 히터 출구 NTC 100k B3950 유리봉형 (위쪽 10k 풀업)
//   GPIO32 ADC  : 수분 센서 전극봉 (1M 풀업, 측정 순간에만 GPIO25 로 여기)
//   GPIO25 OUT  : 수분 센서 여기 (전기분해 방지용 짧은 펄스)
//   GPIO27 IN   : 도어 스위치 감시 (닫힘 = LOW, 내부 풀업)  * 전원 차단은 스위치 자체가 함
//   GPIO26 IN   : 시작/정지 버튼 (LOW 활성)
//   GPIO16 OUT  : K1 모터 릴레이 (DPDT, 두 번째 접점이 히터 경로에 직렬)
//   GPIO17 OUT  : K2 히터 차단 릴레이 (평소 ON, 고장 시 OFF)
//   GPIO18 OUT  : SSR 히터 (25 A 제로크로스)
//   GPIO19 OUT  : 부저

#include <Arduino.h>
#include <math.h>

const int PIN_NTC_EXH = 34, PIN_NTC_HTR = 35, PIN_MOIST = 32, PIN_MOIST_EXC = 25;
const int PIN_DOOR = 27, PIN_BTN = 26, PIN_K1 = 16, PIN_K2 = 17, PIN_SSR = 18, PIN_BUZ = 19;

// 제어 상수 (sim_dry.py 와 같은 값)
const float EXH_OFF_C = 62.0, EXH_ON_C = 55.0;   // 배기 사이클링
const float HTR_CUT_C = 110.0, HTR_RES_C = 90.0; // 히터 출구 보호 (하이리밋 120 C 보다 먼저)
const float MOIST_DRY_RATIO = 0.80;              // 전극봉 ADC 비율이 이 값 이상이면 '건조' (교정 필요)
const uint32_t DRY_CONFIRM_MS = 60000;           // 60 초 연속 건조 판정
const int MAX_CYCLES = 3;                        // 배기 사이클링 3 회면 건조 끝으로 봄
const uint32_t COOL_MS = 5UL * 60 * 1000;        // 쿨다운 5 분
const uint32_t MAX_RUN_MS = 150UL * 60 * 1000;   // 최대 150 분
const uint32_t MIN_HEAT_TOGGLE_MS = 20000;       // SSR on/off 최소 간격
const int VENT_WARN_LIMIT = 3;                   // 히터 출구 보호가 3 회 넘게 걸리면 '배기 막힘' 경고

enum State { IDLE, DRYING, COOLDOWN, DONE, FAULT };
State st = IDLE;
uint32_t tStart, tCool, tDryOk, tLastToggle;
bool heaterCmd = false, htrHot = false, faultFlag = false;
int cycles = 0, ventWarn = 0;

float ntcC(int pin, float r25, float beta) {
  int raw = 0;
  for (int i = 0; i < 16; i++) raw += analogRead(pin);
  float v = raw / 16.0f / 4095.0f;
  if (v < 0.01f || v > 0.99f) return NAN;          // 단선/단락
  float r = 10000.0f * v / (1.0f - v);             // 풀업 10k, NTC 아래쪽
  return 1.0f / (logf(r / r25) / beta + 1.0f / 298.15f) - 273.15f;
}

float moistureRatio() {                            // 0 = 젖음(전극 사이 도통), 1 = 건조
  digitalWrite(PIN_MOIST_EXC, HIGH);
  delayMicroseconds(200);
  int raw = analogRead(PIN_MOIST);
  digitalWrite(PIN_MOIST_EXC, LOW);
  return raw / 4095.0f;
}

void setHeater(bool on) {
  digitalWrite(PIN_SSR, on ? HIGH : LOW);
}

void allOff() {
  setHeater(false);
  digitalWrite(PIN_K1, LOW);
}

void beep(int n) {
  for (int i = 0; i < n; i++) { digitalWrite(PIN_BUZ, HIGH); delay(150); digitalWrite(PIN_BUZ, LOW); delay(150); }
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_MOIST_EXC, OUTPUT); pinMode(PIN_DOOR, INPUT_PULLUP); pinMode(PIN_BTN, INPUT_PULLUP);
  pinMode(PIN_K1, OUTPUT); pinMode(PIN_K2, OUTPUT); pinMode(PIN_SSR, OUTPUT); pinMode(PIN_BUZ, OUTPUT);
  analogReadResolution(12);
  allOff();
  digitalWrite(PIN_K2, LOW);
}

bool buttonPressed() {
  static uint32_t last = 0;
  if (digitalRead(PIN_BTN) == LOW && millis() - last > 400) { last = millis(); return true; }
  return false;
}

void loop() {
  uint32_t now = millis();
  float tExh = ntcC(PIN_NTC_EXH, 10000.0f, 3950.0f);
  float tHtr = ntcC(PIN_NTC_HTR, 100000.0f, 3950.0f);
  bool doorClosed = digitalRead(PIN_DOOR) == LOW;
  bool btn = buttonPressed();

  // 센서 고장이나 문 열림은 어떤 상태에서도 정지
  if (st == DRYING || st == COOLDOWN) {
    if (isnan(tExh) || isnan(tHtr)) { faultFlag = true; st = COOLDOWN; tCool = now; setHeater(false); }  // 센서 고장: 히터 끄고 모터로 식힌 뒤 FAULT
    if (!doorClosed) { allOff(); st = IDLE; beep(1); }
    if (btn) { st = COOLDOWN; tCool = now; heaterCmd = false; }
  }

  switch (st) {
    case IDLE:
    case DONE:
      allOff(); digitalWrite(PIN_K2, LOW);
      if (btn && doorClosed) {
        st = DRYING; tStart = now; tDryOk = 0; cycles = 0; ventWarn = 0; htrHot = false; faultFlag = false;
        heaterCmd = true; tLastToggle = 0;
        digitalWrite(PIN_K1, HIGH);
        delay(1500);                       // 모터 기동 후 히터
        digitalWrite(PIN_K2, HIGH);
      }
      break;

    case DRYING: {
      // 1) 히터 출구 보호
      if (!htrHot && tHtr >= HTR_CUT_C) { htrHot = true; ventWarn++; }
      else if (htrHot && tHtr <= HTR_RES_C) htrHot = false;
      // 2) 배기 사이클링
      if (heaterCmd && tExh >= EXH_OFF_C) { heaterCmd = false; cycles++; }
      else if (!heaterCmd && tExh <= EXH_ON_C) heaterCmd = true;
      bool want = heaterCmd && !htrHot;
      static bool cur = false;
      if (want != cur && now - tLastToggle >= MIN_HEAT_TOGGLE_MS) { cur = want; tLastToggle = now; }
      if (htrHot) cur = false;             // 과열은 최소 간격 무시하고 즉시 끔
      setHeater(cur);
      // 3) 건조 판정
      float m = moistureRatio();
      if (m >= MOIST_DRY_RATIO) { if (!tDryOk) tDryOk = now; } else tDryOk = 0;
      bool dry = (tDryOk && now - tDryOk >= DRY_CONFIRM_MS) || cycles >= MAX_CYCLES;
      if (dry || now - tStart >= MAX_RUN_MS) { st = COOLDOWN; tCool = now; setHeater(false); }
      if (ventWarn > VENT_WARN_LIMIT) { static bool warned = false; if (!warned) { beep(5); warned = true; } }
      Serial.printf("t=%lus exh=%.1f htr=%.1f moist=%.2f heat=%d cyc=%d vent=%d\n",
                    (now - tStart) / 1000, tExh, tHtr, m, cur, cycles, ventWarn);
      break;
    }

    case COOLDOWN:
      setHeater(false); digitalWrite(PIN_K2, LOW);
      if (now - tCool >= COOL_MS) { allOff(); st = faultFlag ? FAULT : DONE; beep(3); }
      break;

    case FAULT:
      allOff(); digitalWrite(PIN_K2, LOW);
      beep(1); delay(1000);
      if (btn) { st = IDLE; faultFlag = false; }
      break;
  }
  delay(200);
}
