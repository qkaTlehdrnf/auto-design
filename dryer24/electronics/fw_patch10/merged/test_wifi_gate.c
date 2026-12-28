#include "wifi_gate.h"
#include "panel_cmd.h"
#include "selftest_gate.h"
#include <stdio.h>
#include <string.h>
static int n, bad; static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격 %s\n", s); } }
int main(void) {
  HpPower p; hp_power_init(&p, RG_KR); hp_power_arm_remote(&p, 1000, 1); ck("예약 걸림", hp_power_set_delay(&p, RG_KR, 1000, 60000) && p.delay_on && p.remote_armed);
  ck("점검 아님: 그대로", !wg_rl78_step(&p, STL_NONE) && p.delay_on && p.remote_armed);
  ck("점검 열림: 예약·원격 지움", wg_rl78_step(&p, STL_GENERAL) && !p.delay_on && !p.remote_armed); int f = 0; for (uint32_t t = 2000; t < 200000; t += 50) { wg_rl78_step(&p, t < 100000 ? STL_GENERAL : STL_NONE); f += hp_power_step(&p, RG_KR, t, 0); }
  ck("걸렸던 예약이 점검 중·뒤에 시작하지 않음", !f); ck("점검 뒤 원격 시작 안 됨", hp_power_remote_start(&p, 200000, 1, 0) != 1);
  WifiGate g; wg_esp_init(&g); ck("켤 때 꺼짐", !wg_esp_step(&g, 0, 0, 1)); ck("점검 아님을 들으면 켬", wg_esp_step(&g, 1, 0, 1)); ck("점검 중 끔", !wg_esp_step(&g, 1, 1, 1)); ck("소식이 끊겨도 꺼진 채", !wg_esp_step(&g, 0, 0, 1));
  wg_esp_init(&g); ck("점검 중 ESP32 가 다시 켜져도 꺼짐", !wg_esp_step(&g, 0, 0, 1) && !wg_esp_step(&g, 1, 1, 1)); ck("점검 끝: 되돌림", wg_esp_step(&g, 1, 0, 1)); ck("사용자가 끈 Wi-Fi 는 안 켬", !wg_esp_step(&g, 1, 0, 0));
  printf("점검 중 원격 막기 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
