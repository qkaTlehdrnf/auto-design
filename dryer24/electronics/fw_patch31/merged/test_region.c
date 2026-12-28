#include "hp_ctrl.h"
#include "hp_region.h"
#include <stdio.h>
#include <assert.h>
int main(void) {
  for (int r = 0; r < RG_N; r++) for (int k = 0; k < PRG_N; k++) assert(hp_region_name_ok(r, region_spec[r].name[k], k == 0));
  assert(!hp_region_name_ok(RG_EU, "Eco Iron", 0)); assert(!hp_region_name_ok(RG_EU, "Eco Mix", 1)); assert(hp_region_name_ok(RG_EU, "Eco", 1)); assert(!hp_region_name_ok(RG_EU, "Cotton", 1));
  assert(!hp_region_name_ok(RG_EU, "Cotton Standard", 0)); assert(!hp_region_name_ok(RG_UK, "Daily 40", 0)); assert(hp_region_name_ok(RG_KR, "Standard", 0));
  for (int r = 0; r < RG_N; r++) { assert(region_spec[r].wifi_default_on == 0); assert(region_spec[r].default_program == 0); assert(region_spec[r].auto_off_ms <= 15u*60u*1000u); }
  HpPower p; hp_power_init(&p, RG_EU);
  hp_power_input(&p, 0); hp_power_step(&p, RG_EU, 14u*60u*1000u, 0); assert(p.powered);
  hp_power_step(&p, RG_EU, 15u*60u*1000u, 0); assert(!p.powered);                       // 15분 뒤 끔
  hp_power_input(&p, 0); hp_power_step(&p, RG_EU, 60u*60u*1000u, 1); assert(p.powered); // 운전 중엔 안 끔
  assert(!hp_power_remote_start(&p, 0, 1, 0));                                                  // 허용 없이 원격 시작 안 됨
  p.wifi_on = 1; hp_power_arm_remote(&p, 0, 1); hp_power_door(&p, 0); assert(!hp_power_remote_start(&p, 0, 1, 0));   // 허용 뒤 문 열림 -> 해제
  hp_power_arm_remote(&p, 0, 1); assert(hp_power_remote_start(&p, 0, 1, 0)); assert(!hp_power_remote_start(&p, 0, 1, 0)); // 한 번만
  assert(!hp_power_set_delay(&p, RG_KR, 0, 25u*3600u*1000u)); assert(hp_power_set_delay(&p, RG_KR, 0, 24u*3600u*1000u));
  hp_power_step(&p, RG_KR, 23u*3600u*1000u, 0); assert(p.powered);                       // 예약 대기 중엔 안 끔
  // 인증 12-25: 운전 끝, 예약 끝, 원격 시작 직후
  #define MIN (60u * 1000u)
  hp_power_init(&p, RG_UK); hp_power_input(&p, 0);
  for (uint32_t t = 0; t <= 150 * MIN; t += MIN) hp_power_step(&p, RG_UK, t, 1);
  hp_power_step(&p, RG_UK, 150 * MIN + 1000, 0); assert(p.powered);              // 끝난 지 1초: 켜짐 (완료 화면)
  hp_power_step(&p, RG_UK, 164 * MIN, 0); assert(p.powered);
  hp_power_step(&p, RG_UK, 165 * MIN + 1000, 0); assert(!p.powered);             // 끝난 뒤 15분: 끔
  hp_power_init(&p, RG_UK); hp_power_input(&p, 0); assert(hp_power_set_delay(&p, RG_UK, 0, 8 * 60 * MIN));
  assert(hp_power_step(&p, RG_UK, 8 * 60 * MIN, 0) == 1); assert(p.powered);       // 예약 끝: 시작 신호, 꺼지지 않음
  hp_power_step(&p, RG_UK, 8 * 60 * MIN + 1000, 0); assert(p.powered);
  hp_power_init(&p, RG_UK); p.wifi_on = 1; hp_power_arm_remote(&p, 0, 1);
  assert(hp_power_remote_start(&p, 10 * 60 * MIN, 1, 0)); hp_power_step(&p, RG_UK, 10 * 60 * MIN + 1000, 0); assert(p.powered);   // 원격 시작 직후
  hp_power_init(&p, RG_UK); p.wifi_on = 1; hp_power_arm_remote(&p, 0, 1); assert(!hp_power_remote_start(&p, 25 * 60 * MIN, 1, 0));  // 24시간 뒤 해제
  hp_power_init(&p, RG_UK); hp_power_input(&p, 0); assert(hp_power_set_delay(&p, RG_UK, 0, 8 * 60 * MIN));
  hp_power_door(&p, 0); hp_power_door(&p, 1); assert(hp_power_step(&p, RG_UK, 8 * 60 * MIN, 0) == 0);   // 예약 중 문 열림 -> 예약 취소, 시작 신호 없음
  hp_power_init(&p, RG_UK); p.wifi_on = 1; hp_power_arm_remote(&p, 0, 1);
  assert(hp_power_remote_start(&p, MIN, 1, 1) == -1); assert(!p.remote_armed); assert(hp_power_remote_start(&p, MIN, 1, 0) == 0);   // 고장·화재 잠금: 거절 + 허용 해제
  printf("region/power tests pass\n"); return 0;
}
