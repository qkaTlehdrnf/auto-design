// 드럼 벨트 끊김 (E22) 감지. RX26T 드럼 축에서 1 ms 마다 부른다. (전장 2026-12-26, 측정 전 초안)
// 원리: 정속 전류만으로는 빈 드럼 + 닳은 펠트와 끊긴 벨트가 전류 측정 오차 안에서 겹친다.
//       그래서 가속할 때 드는 전류를 본다. 벨트가 있으면 드럼 관성 때문에 약 10배 든다.
// 전류 0점은 드럼이 방향을 바꾸며 멈춘 3 s 마다 다시 잡아 뺀 값을 넣을 것 (정상과 끊김이 1.7배 -> 2.9배로 벌어짐)
#ifndef BELT_DETECT_H
#define BELT_DETECT_H
#include <stdint.h>
#define BELT_IQ_RAMP_A   0.043f  // 가속 평균 전류 문턱 (시제품에서 다시 정함)
#define BELT_IQ_RUN_A    0.035f  // 이보다 낮으면 가속 확인을 부름 (고장 판정 아님)
#define BELT_RUN_MS      3000u
#define BELT_KICK_GAP_MS 60000u  // 정상인데 전류가 낮은 드럼에서 확인을 되풀이하지 않게
#define BELT_KICK_RPM    200.0f  // 확인할 때 더하는 회전수, BELT_KICK_MS 동안 직선으로 올림
#define BELT_KICK_MS     100u
typedef struct {
  float iq_sum, iq_run; uint32_t n, low_ms, since_ok_ms; uint16_t kick_ms; uint8_t fails, started, ramp_valid;
} BeltDet;
typedef struct { float add_rpm; uint8_t broken; } BeltOut;   // add_rpm: 속도 지령에 더함
void belt_init(BeltDet *b);                                  // 전원 켤 때와 드럼 정지 때마다
// iq: 회전 방향 기준 토크 전류 (A), ramping: 정지에서 기동해 목표 회전수로 직선 가속하는 중 (기동 정렬·개방 루프 구간은 빼고)
BeltOut belt_step_1ms(BeltDet *b, float iq, uint8_t ramping);
#endif
