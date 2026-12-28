// E50 (화재 잠금) 해제 순서. QA 12-27: T20 마개 안 홀 단추를 5 초 유지 + 본체 시작 누름 + 온도 정상 + 화재 비교기 자체 시험 합격. RL78, 50 ms 마다
// 자석만으로는 풀리지 않음: 점검 단계 (버튼 조합) 가 열려 있고 문도 열려 있어야 시작함. 문이 열려 있으면 시작 래치가 켜지지 않아 아무것도 돌지 않음
#ifndef SVC_UNLOCK_H
#define SVC_UNLOCK_H
#include <stdint.h>
#define UL_HOLD_MS  5000u
#define UL_START_MS 30000u    // 5 초를 채운 뒤 이 안에 시작을 누를 것
#define UL_TEST_MS  1000u     // 비교기에 시험 저항을 넣고 이 안에 넘어가야 함
#define UL_COOL_C   50.0f     // 잠정: 드럼 출구와 화재 NTC 둘 다 이 아래
enum { UL_IDLE = 0, UL_HOLD, UL_WAIT_START, UL_TEST_ON, UL_TEST_OFF, UL_OK, UL_FAIL, UL_NEED_DET };   // OK 는 한 주기만: 부르는 쪽이 hp_service_clear_fire 를 부르고 횟수를 남김
typedef struct { uint32_t t0; uint8_t st, up_seen, start_was; } SvcUnlock;
typedef struct { uint8_t level_open, hall, start_btn, door_open, cmp_fire; float t_out, t_fire; uint8_t why, det_ok; } UlIn;   // level_open: 점검 단계가 열림. why: safe_log.fire_why, det_ok: lk_det_ok. 까닭이 c07 (기록 깨짐·지워짐) 이거나 모르면 (0) 검지기 "이상 없음" 답이 먼저 (QA·서비스 12-27): 없으면 UL_NEED_DET
void    ul_init(SvcUnlock* u);
uint8_t ul_step(SvcUnlock* u, uint32_t t, const UlIn* in, uint8_t* tst_fire);   // tst_fire: 1 이면 화재 비교기에 시험 저항
#endif
