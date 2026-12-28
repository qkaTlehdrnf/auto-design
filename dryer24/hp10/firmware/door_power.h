// 끔 상태에서 홀 센서 전원 끄기 (RL78, 1 ms 마다 불러도 됨). QA·인증 합의 12-26
// 1) 꺼진 동안과 켠 뒤 안정 시간 안의 값은 건조 제어에 넣지 않음 (run = 0 이면 app_step 을 부르지 말 것) -> B 채널의 가짜 '열림을 봤음' 이 안 생김
// 2) 깨운 누름은 시작이 아님: 시작 버튼을 뗐다가 다시 눌러야 함. 문을 닫는 것으로는 시작하지 않음
// 3) 회로 조건: 홀 전원이 꺼지거나 핀·선이 고장 나면 B 는 '열림' 으로 읽혀야 함 (닫힘 = 홀이 당기는 쪽, 저항은 열림 쪽)
#ifndef DOOR_POWER_H
#define DOOR_POWER_H
#include <stdint.h>
#define DP_SETTLE_MS 5u        // 홀 켜짐 시간 (부품 자료표로 확정) + RC 거르기 1 ms 의 5배
#define DP_KEEP_MS   30000u    // 마지막 문·버튼 변화 뒤 이만큼 켜 둠
#define DP_TEST_MS   10u       // 문이 닫힐 때마다 이만큼 끄고 신호선 단락을 봄 (빨래를 넣은 뒤, 시작 누름 앞)
#define DP_COLD_C    50.0f     // 드럼 출구·화재 센서가 이 아래일 때만 끔. 센서가 고장이면 끄지 않음
enum { HL_FILTER = 1, HL_FLOAT = 2, HL_DOOR_B = 4, HL_DRUM = 8, HL_TANK = 16 };   // 홀 센서 5개의 "출력이 낮음 (자석 있음)" 비트
typedef struct { uint32_t t_on, t_act, t_off; uint8_t on, a_prev, btn_prev, inited, start_free, test, low, cnt; } DoorPower;
typedef struct { uint8_t hall_on, run, start, low; } DoorPowerOut;   // hall_on: 핀, run: 1 이면 app_step 을 부름, start: app_step 에 넣을 시작 버튼
void door_power_init(DoorPower* p);
uint8_t dp_can_sleep(uint8_t idle_or_done, uint8_t fire_lock, uint8_t cooling, uint8_t preheat, uint8_t scheduled, float t_drum_out, float t_fire);
DoorPowerOut door_power_step(DoorPower* p, uint32_t t, uint8_t a_closed, uint8_t any_btn, uint8_t start_btn, uint8_t can_sleep, uint8_t hall_low);   // hall_low: 지금 낮은 홀 출력 (HL_*). 나가는 low: 전원을 끈 채 마지막으로 본 값 = 붙은 선
#endif
