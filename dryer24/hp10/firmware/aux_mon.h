// 보조 팬 (24 V, 회전 신호 선 있는 품) 이 정말 도는지 봄. RL78, 전장 12-27. 멈추거나 끄지 않고 알림만: 점화 대책은 접점을 없애거나 성적서품으로 하는 것이고 팬은 둘째 겹
#ifndef AUX_MON_H
#define AUX_MON_H
#include <stdint.h>
#define AUX_START_MS 10000u   // 켠 뒤 이 동안은 안 봄
#define AUX_LOST_MS   5000u   // 그 뒤 최저 회전수 아래가 이만큼 이어지면 고장
#define AUX_MIN_RPM   400.0f  // 잠정: 팬 품번이 정해지면 최소 단 회전수의 절반으로
#define AUX_MIN_RPM2  800.0f  // 잠정: 서비스 "보조 팬" 항목에서 최대 단의 하한. 품번이 정해지면 최대 단 회전수의 절반으로
#define AUX_TEST_MS   20000u  // 그 항목에서 한 단을 도는 시간 (켠 뒤 15초에 판정하므로 20초)
#define AUX_PPR       2u      // 한 바퀴 신호 수 (흔한 값. 품번 자료표로 확인)
typedef struct { uint32_t on_ms, low_ms, win_ms; uint16_t pulses; float rpm; uint8_t was, fault; } AuxMon;
void    aux_mon_init(AuxMon* m);
uint8_t aux_mon_step(AuxMon* m, uint32_t t_ms, uint8_t cmd, uint16_t new_pulses);   // 1 = 고장. 다시 돌면 지워짐. fit 0 (신호 선 없는 판) 이면 부르지 말 것
#endif
