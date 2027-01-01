// RX26T: 모터가 정말 도는지 정하고 상태 묶음을 만든다 (전장 2026-12-26). 1 ms 마다 축별로, 100 ms 마다 묶음
// 센서리스 추정기는 회전자가 묶여도 그럴듯한 속도를 낼 수 있다 -> 추정 속도만 믿지 않고 역기전력 크기를 함께 본다
#ifndef RX_STATUS_H
#define RX_STATUS_H
#include <stdint.h>
#include "rl78_app.h"      // RxStat, link_pack
typedef struct { float ke_v_per_rpm; float turn_frac; uint16_t on_ms, off_ms; } AxisCfg;   // Ke: 상 꼭지 V/rpm
typedef struct { uint16_t cnt; uint8_t turning; float rpm; } AxisMon;
// 느린 쪽 확인: 도는 것으로 바꾸려면 on_ms, 안 도는 것으로 바꾸려면 off_ms 이어져야 함
void axis_mon_1ms(AxisMon* m, const AxisCfg* c, float rpm_cmd, float rpm_est, float emf_v, uint8_t driving);
// 회전자 잠김 (QA 12-27, R290 공기 길): 지령이 있는데 4초 동안 안 돌면 펄스를 끊고 30초 쉼. 3번이면 지령이 0 이 될 때까지 끊은 채. 1 = 펄스를 내지 말 것
#define STALL_MS 4000u
#define STALL_REST_MS 30000u
typedef struct { uint32_t ms, rest, idle; uint8_t n; } AxisStall;   // ms: 못 돈 채 흘린 시간. 지령을 잠깐 껐다 켜도 안 지워지고 30초 쉬어야 지워짐
uint8_t axis_stall_1ms(AxisStall* s, float cmd, uint8_t turning);
void rx_status_make(uint8_t f[LINK_LEN], uint8_t* seq, const AxisMon* drum, const AxisMon* blower, float v_in, float v15_fan, float v15_comp, float t_hs, uint8_t comp_stop);   // SD 를 모름 -> 낮지 않음 -> 제품은 시작 점검에서 거부
void rx_status_make_sd(uint8_t f[LINK_LEN], uint8_t* seq, const AxisMon* drum, const AxisMon* blower, float v_in, float v15_fan, float v15_comp, float t_hs, uint8_t comp_stop, uint8_t sd_low);   // 제품은 이것을 쓸 것. sd_low: SdSense.low
#endif
