#include "hp_region.h"
#include <string.h>
#include <ctype.h>
#define MIN15 (15u * 60u * 1000u)
#define H24 (24u * 3600u * 1000u)
// PRG_COTTON 은 에코 제어 (45 Hz 상한) 코스. 한국은 "표준" (출고 기본·효율 시험), EU·UK 는 금지 단어 없이 "Eco"
const RegionSpec region_spec[RG_N] = {
  { { "표준", "다림질", "섬세", "셔츠·합성", "수건", "이불", "소량" }, 0, 0, MIN15, H24, "시간 건조" },
  { { "Eco Cotton", "Iron Dry", "Delicates", "Shirts & Synthetics", "Towels", "Bedding", "Quick" }, 0, 0, MIN15, H24, "Timed Dry" },
  { { "Eco Cotton", "Iron Dry", "Delicates", "Shirts & Synthetics", "Towels", "Bedding", "Quick" }, 0, 0, MIN15, H24, "Timed Dry" },
  { { "Normal", "Iron Dry", "Delicates", "Shirts & Synthetics", "Towels", "Bedding", "Quick" }, 0, 0, MIN15, H24, "Timed Dry" },   /* 인증 12-26: 북미 기본 코스 이름 Normal (DOE 시험 코스) */
  { { "Cotton", "Iron Dry", "Delicates", "Shirts & Synthetics", "Towels", "Bedding", "Quick" }, 0, 0, MIN15, H24, "Timed Dry" },   /* 호주 (35판): 140 g, 영어 이름, eco 글자 없음. 기본 코스 이름 Cotton 은 마케팅 권고·인증 잠정 수용 (AS/NZS 2442.1 본문 미확인). 이 칸만 고치면 바뀜. 켜면 나오는 코스 = 등급 시험 코스 */
};
uint8_t hp_region_eco(uint8_t region, uint8_t program, uint8_t timed) { return (region == RG_EU || region == RG_UK) && program == region_spec[region].default_program && !timed; }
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
  p->t_last_input = 0; p->wifi_on = region_spec[region].wifi_default_on; p->remote_armed = 0; p->powered = 1; p->t_delay_end = 0; p->was_running = 0; p->t_armed = 0; p->delay_on = 0; p->fault_hold = 0; p->sched_armed = 0; p->t_sched_armed = 0; p->was_started = 0;
}
void hp_power_input(HpPower* p, uint32_t t) { p->t_last_input = t; p->powered = 1; }
void hp_power_arm_remote(HpPower* p, uint32_t t, uint8_t door_closed) { hp_power_input(p, t); p->remote_armed = door_closed ? 1 : 0; p->t_armed = t; }
#define ARM_MAX (24u * 3600u * 1000u)   // 인증 의견: 원격 허용 24시간 뒤 해제 (규정 시한은 못 찾음, QA 최종)
int hp_power_remote_start(HpPower* p, uint32_t t, uint8_t door_closed, uint8_t blocked) {
  if (p->remote_armed && t - p->t_armed >= ARM_MAX) p->remote_armed = 0;
  if (blocked) { p->remote_armed = 0; return -1; }   // 12-25 인증·QA: 고장·화재 잠금이면 거절하고 앱에 알림
  if (!p->remote_armed || !door_closed || !p->wifi_on || !p->powered) return 0;
  hp_power_started(p); p->t_last_input = t; return 1;      // 인증 12-27: 예약도 같이 지움 (나중에 시작 신호가 또 나가지 않게). 한 번 쓰면 다시 기계 앞에서 허용해야 함. 시작 시각부터 다시 셈
}
int hp_power_set_delay(HpPower* p, uint8_t region, uint32_t t, uint32_t delay_ms) {
  if (delay_ms < 60000u || delay_ms > region_spec[region].delay_max_ms) return 0;   /* 인증 12-27: 1분 이상만 */
  p->t_delay_end = t + delay_ms; p->delay_on = 1; hp_power_input(p, t); return 1;
}
void hp_power_arm_sched(HpPower* p, uint32_t t, uint8_t door_closed) { hp_power_input(p, t); p->sched_armed = door_closed ? 1 : 0; p->t_sched_armed = t; }
void hp_power_started(HpPower* p) { p->remote_armed = 0; p->sched_armed = 0; p->delay_on = 0; p->t_delay_end = 0; }
void hp_power_door(HpPower* p, uint8_t door_closed) { if (!door_closed) { p->remote_armed = 0; p->sched_armed = 0; p->t_delay_end = 0; p->delay_on = 0; } }   // 12-25 인증 안전 의견: 문이 열리면 예약도 취소 (다시 시작 버튼)
void hp_power_fault(HpPower* p, uint8_t fault, uint8_t fire, float t_drum_out) {
  if (fault) { p->remote_armed = 0; p->sched_armed = 0; p->delay_on = 0; p->t_delay_end = 0; }
  p->fault_hold = fault && (fire || t_drum_out != t_drum_out || t_drum_out >= 55.0f);   // NaN 이면 식었는지 모름 -> 켜 둠
  if (p->fault_hold) p->powered = 1;
}
int hp_power_step(HpPower* p, uint8_t region, uint32_t t, uint8_t running) {
  int fire = 0;
  if (p->delay_on && (int32_t)(t - p->t_delay_end) >= 0) { hp_power_started(p); p->t_last_input = t; fire = 1; }   /* 인증 12-27: 원격 허용도 지움 */   // 예약 끝: 건조 시작 신호, 그 시각부터 다시 셈
  if (p->was_running && !running) p->t_last_input = t;   // 운전 끝 시각부터 15분 (완료 화면)
  p->was_running = running;
  if (p->remote_armed && t - p->t_armed >= ARM_MAX) p->remote_armed = 0;
  if (p->sched_armed && t - p->t_sched_armed >= ARM_MAX) p->sched_armed = 0;
  int waiting_remote = p->remote_armed && p->wifi_on;      // 원격 시작 대기 = 네트워크 대기 (2 W 이하 모드)
  if (!running && !p->delay_on && !waiting_remote && !p->fault_hold && !fire && t - p->t_last_input >= region_spec[region].auto_off_ms) p->powered = 0;
  return fire;
}
// 출고 지역의 냉매량 (서비스 확인 12-28). 자가 점검의 누설 문턱을 고름. 냉매량이 바뀌면 여기만 고침. 0 = 지역을 모름: 누설 판정 안 함
uint8_t hp_charge_g(uint8_t region) { return region == RG_NA ? 114u : region < RG_N ? 140u : 0u; }
