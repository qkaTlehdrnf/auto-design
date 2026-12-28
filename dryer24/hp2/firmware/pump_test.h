// 공장 배수 펌프 시험 (생산기술 12-27). 공장 허가 (PERMIT, RAM 30분) 가 살아 있고 대기일 때만. 시리얼 단자의 명령으로 시작하고, 제품에서는 허가가 없어 안 열림
//  1. 펌프를 끈 채 물 80 mL 안팎: 물받이 "높음" 이 되어야 PUMP S 를 받음 (플로트 센서 확인을 겸함. 안 되면 NOWATER)
//  2. PUMP S : 펌프를 켬. 나머지를 10 mL/s 이하로 부음 (모두 300 mL). 붓기는 90초까지
//  3. PUMP E : 다 부었음. 낮음이 10초 이어지면 끝, 25초 안에 안 되면 불합격 (SLOW). 무게 판정은 지그가 함
//  PUMP X : 멈춤,  PUMP? : "PUMP OK 10000" (E 뒤 걸린 밀리초) / RUN / SLOW / NOWATER / STOP / NONE.  12-27 생산기술·QA: "10초 더 돌리기" (F) 는 거둠
#ifndef PUMP_TEST_H
#define PUMP_TEST_H
#include <stdint.h>
#define PUT_MAX_MS   25000u
#define PUT_POUR_MS  90000u     // 붓는 시간 상한
#define PUT_LOW_MS   10000u     // 다 부은 뒤 낮음이 이만큼 이어져야 끝 (흡입 수위까지 빼려고)
enum { PUT_NONE = 0, PUT_RUN, PUT_OK, PUT_SLOW, PUT_NOWATER, PUT_STOP };   // SLOW: 다 붓고 25초 안에 안 낮아짐, 또는 90초 안에 E 가 안 옴 = 불합격. STOP: 물통이 가득이거나 빠짐, 운전 시작, 허가 끝남
void put_reset(void);
uint8_t put_cmd(char c, uint8_t permit);              // 'S', 'E', 'X'. 1 = 받음
uint8_t put_step(uint32_t t, uint8_t ok, uint8_t sump_hi, uint8_t tank_full);   // 50 ms 마다. ok: 허가가 살아 있고 대기. 반환 1 = 펌프를 돌림
uint8_t put_result(uint32_t* ms);
#endif
