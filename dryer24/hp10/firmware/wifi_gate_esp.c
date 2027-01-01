// ESP32 (ESP-IDF 5.x) 에서 wg_esp_step 의 결과를 무선에 적용. 이 파일은 실제 칩에서 빌드·시험하지 않음 (가짜 헤더로 문법만 확인)
#include "wifi_gate.h"
#include "esp_wifi.h"
#include "esp_err.h"
static int s_up = -1;   // -1: 아직 모름
int wifi_gate_apply(uint8_t want) {   // 100 ms 마다. 반환 1 = 바라는 상태가 됨. 연결 끊김 이벤트의 자동 재연결은 want 가 1 일 때만 할 것
  if (s_up == (int)want) return 1;
  const esp_err_t e = want ? esp_wifi_start() : esp_wifi_stop();   // stop 은 연결을 끊고 무선을 끔
  if (want && e == ESP_OK) (void)esp_wifi_set_ps(WIFI_PS_MIN_MODEM);   // 32판: 연결은 두고 모뎀만 쉼 (평균 0.8 -> 0.3 W 어림). 켤 때마다 다시 넣음. 실패해도 동작은 같고 전력만 더 듦. 원격 명령은 공유기의 DTIM 주기만큼 (보통 0.1~0.3초) 늦을 수 있음
  if (e == ESP_OK || (!want && e == ESP_ERR_WIFI_NOT_INIT)) { s_up = want; return 1; }
  return 0;   // 다음에 다시
}
