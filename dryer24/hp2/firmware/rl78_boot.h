// RL78 전원 켤 때 순서 (설계 12-27, 전장 fw_patch21 의 요구). 하드웨어 main 은 클록·포트·플래시 드라이버 준비 뒤 이것 하나만 부르고, 그 뒤 50 ms 마다 app_step
#ifndef RL78_BOOT_H
#define RL78_BOOT_H
#include "rl78_app.h"
#include "app_nv.h"
// 순서를 바꾸지 말 것: anv_boot 가 hp_log·safe_log 를 플래시에서 읽고 잠금을 합침 -> app_init (기록을 지우지 않음) -> app_set_nv (빠지면 제품 빌드는 가열 금지로 남음) -> 지역
void rl78_boot(App* a, AppNv* nv, const NvIo* io, uint32_t unit, uint8_t program, uint8_t region);
#endif
