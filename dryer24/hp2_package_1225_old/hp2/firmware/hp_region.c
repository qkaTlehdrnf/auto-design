#include "hp_region.h"
#include <string.h>
#include <ctype.h>
#define MIN15 (15u * 60u * 1000u)
#define H24 (24u * 3600u * 1000u)
// PRG_COTTON 은 에코 제어 (45 Hz 상한) 코스. 한국은 "표준" (출고 기본·효율 시험), EU·UK 는 금지 단어 없이 "Eco"
const RegionSpec region_spec[RG_N] = {
  { { "표준", "다림질", "섬세" }, 0, 0, MIN15, H24 },
  { { "Eco Cotton", "Iron Dry", "Delicates" }, 0, 0, MIN15, H24 },
  { { "Eco Cotton", "Iron Dry", "Delicates" }, 0, 0, MIN15, H24 },
  { { "Eco Cotton", "Iron Dry", "Delicates" }, 0, 0, MIN15, H24 },
};
static const char* BAN[] = { "standard", "normal", "daily", "regular" };
int hp_region_name_ok(uint8_t region, const char* name, uint8_t is_eco) {
  if (region != RG_EU && region != RG_UK) return 1;
  char low[64]; size_t n = strlen(name); if (n > 63) n = 63;
  for (size_t i = 0; i < n; i++) low[i] = (char)tolower((unsigned char)name[i]);
  low[n] = 0;
  for (unsigned k = 0; k < sizeof BAN / sizeof BAN[0]; k++) if (strstr(low, BAN[k])) return 0;
  const char* e = strstr(low, "eco");
  if (e && !is_eco) return 0;                                   // 에코 코스가 아닌데 eco
  if (is_eco) {                                                 // 에코 코스: "eco" + (선택) "cotton" 만
    if (!e) return 0;
    char rest[64]; size_t m = 0;
    for (size_t i = 0; low[i] && m < 63; i++) { if (&low[i] >= e && &low[i] < e + 3) continue; if (low[i] != ' ') rest[m++] = low[i]; }
    rest[m] = 0;
    if (m && strcmp(rest, "cotton") != 0) return 0;
  }
  return 1;
}
void hp_power_init(HpPower* p, uint8_t region) {
  p->t_last_input = 0; p->wifi_on = region_spec[region].wifi_default_on; p->remote_armed = 0; p->powered = 1; p->t_delay_end = 0; p->was_running = 0; p->t_armed = 0;
}
void hp_power_input(HpPower* p, uint32_t t) { p->t_last_input = t; p->powered = 1; }
void hp_power_arm_remote(HpPower* p, uint32_t t, uint8_t door_closed) { hp_power_input(p, t); p->remote_armed = door_closed ? 1 : 0; p->t_armed = t; }
#define ARM_MAX (24u * 3600u * 1000u)   // 인증 의견: 원격 허용 24시간 뒤 해제 (규정 시한은 못 찾음, QA 최종)
int hp_power_remote_start(HpPower* p, uint32_t t, uint8_t door_closed, uint8_t blocked) {
  if (p->remote_armed && t - p->t_armed >= ARM_MAX) p->remote_armed = 0;
  if (blocked) { p->remote_armed = 0; return -1; }   // 12-25 인증·QA: 고장·화재 잠금이면 거절하고 앱에 알림
  if (!p->remote_armed || !door_closed || !p->wifi_on || !p->powered) return 0;
  p->remote_armed = 0; p->t_last_input = t; return 1;      // 한 번 쓰면 다시 기계 앞에서 허용해야 함. 시작 시각부터 다시 셈
}
int hp_power_set_delay(HpPower* p, uint8_t region, uint32_t t, uint32_t delay_ms) {
  if (delay_ms > region_spec[region].delay_max_ms) return 0;
  p->t_delay_end = t + delay_ms; hp_power_input(p, t); return 1;
}
void hp_power_door(HpPower* p, uint8_t door_closed) { if (!door_closed) { p->remote_armed = 0; p->t_delay_end = 0; } }   // 12-25 인증 안전 의견: 문이 열리면 예약도 취소 (다시 시작 버튼)
int hp_power_step(HpPower* p, uint8_t region, uint32_t t, uint8_t running) {
  int fire = 0;
  if (p->t_delay_end && t >= p->t_delay_end) { p->t_delay_end = 0; p->t_last_input = t; fire = 1; }   // 예약 끝: 건조 시작 신호, 그 시각부터 다시 셈
  if (p->was_running && !running) p->t_last_input = t;   // 운전 끝 시각부터 15분 (완료 화면)
  p->was_running = running;
  if (p->remote_armed && t - p->t_armed >= ARM_MAX) p->remote_armed = 0;
  int waiting_remote = p->remote_armed && p->wifi_on;      // 원격 시작 대기 = 네트워크 대기 (2 W 이하 모드)
  if (!running && !p->t_delay_end && !waiting_remote && !fire && t - p->t_last_input >= region_spec[region].auto_off_ms) p->powered = 0;
  return fire;
}
