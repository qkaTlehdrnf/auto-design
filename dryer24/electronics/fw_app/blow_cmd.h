// 송풍기 지령 값 (RL78 -> RX26T). 목표 풍량은 여기 한 곳에서만 바꾼다
// 바꾸면 공장 기준 회전수 (hp_factory_ref) 도 같은 풍량으로 다시 재야 함. 안 그러면 H01·H09 가 틀어짐
#ifndef BLOW_CMD_H
#define BLOW_CMD_H
#include <stdint.h>
#ifndef BLOW_Q_SET
#define BLOW_Q_SET 285.0f      // m³/h. QA 확정 12-26: 목표 285, 실제 풍량 판정 270~309
#endif
#define BLOW_T_DEF 45.0f       // 공기 온도 센서가 고장이면 이 값
typedef struct { float q_m3h, rho_ratio; } BlowCmd;       // rho_ratio: 101.3 kPa, 20 °C 를 1 로
BlowCmd blow_cmd(float fan_pct, float kpa, float t_air_c, float gain);
// gain: 이 제품의 풍량 계수 = 실제 풍량 / RX26T 가 어림한 풍량. cal_store 가 고른 값을 넣음 (cal_flow_gain)
#define BLOW_G_LO 0.89f
#define BLOW_G_HI 1.11f
#endif
