// 점검 중 원격 막기 (인증·QA 12-26). RL78 쪽은 예약·원격 허용을 지우고, ESP32 쪽은 Wi-Fi 를 끈다. 안전은 RL78 쪽만으로 지켜져야 함
#ifndef WIFI_GATE_H
#define WIFI_GATE_H
#include <stdint.h>
#include "hp_region.h"
// RL78: 50 ms 마다. level = stg_step 반환. 반환 1 = ESP32 상태 묶음에 "점검 중" 비트를 넣을 것
uint8_t wg_rl78_step(HpPower* p, uint8_t level);
// ESP32: 켜면 꺼진 채 시작하고, RL78 에서 "점검 중 아님" 을 받은 뒤에만 켬. 점검 중에 RL78 소식이 끊기거나 ESP32 가 다시 켜져도 꺼진 채 유지
typedef struct { uint8_t heard, svc, on; } WifiGate;
void wg_esp_init(WifiGate* g);
uint8_t wg_esp_step(WifiGate* g, uint8_t rx_new, uint8_t rx_svc, uint8_t user_on);   // 반환 = 지금 Wi-Fi 를 켜 둘지. rx_new: CRC 가 맞는 RL78 상태 묶음이 새로 왔음
#endif
