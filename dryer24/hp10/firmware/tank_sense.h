// 물통 센서 (전장 12-27, 33판): 플로트 자석 하나를 높이가 8 mm 다른 아날로그 홀 둘로 읽어 "뺌 / 안 참 / 가득" 을 가름
// 부호: + = 빈 통 쪽. 표와 계산은 electronics/sensor/tank_full_hall.md, two_hall.py (측정 없음)
// 원칙 (인증): 끊김, 단락, 한쪽 고장, 공장 값 없음, 자석 없음 가운데 어느 것도 "안 참" 으로 읽히지 않는다
// 펌프 횟수는 물통이 가득인지 볼 때만 쓴다. 빨래 양, 함수율, 남은 시간에 쓰지 말 것. 두 홀로 잰 물 높이도 같음 (법률, EP3253914B1)
// 물통 있음은 세기 (절댓값) 로만. 극 방향은 가득 판정에만 쓰고 통 종류를 가르는 데 쓰지 말 것. 물통의 물을 꺼내 쓰는 기능을 만들지 말 것 (법률, DE502021004205D1)
#ifndef TANK_SENSE_H
#define TANK_SENSE_H
#include <stdint.h>
#include "nv_map.h"
enum { TK_OK = 0, TK_FULL, TK_OUT, TK_BAD };   // BAD 는 H02 로 멈춤, OUT 은 H69
#define TK_MT       50.0f      // 5 V, 100 mV/mT, 비율 입력: mT = (비율 - 0 점) x 50
#define TK_LO       0.06f      // 0.3 V 아래 = 단락·끊김
#define TK_HI       0.94f      // 4.7 V 위
#define TK_IN_MT    3.0f       // 하나라도 이보다 세면 물통 있음 (계산: 있으면 6.3 이상, 뺌이면 0.55 이하)
#define TK_HYS_MT   3.0f       // 가득에서 안 참으로 돌아오는 폭
#define TK_SEEN_MT  5.0f       // 위 홀이 살아 있다는 증거: 물통을 끼운 뒤 이만큼을 한 번이라도 봄
#define TK_ODD_MT   1.5f       // 아래 홀이 + 3 넘는데 (자석이 아래) 위 홀이 이보다 작으면 있을 수 없는 조합
#define TK_SEAT_OUT 0.60f      // 끝까지 끼운 세기의 이만큼 아래면 덜 끼움 (H69). 12-28 다시 셈 (sensor/seat_check2.py): 끝까지 끼운 통이 앞뒤 ±1.5 mm 등 모든 흩어짐이 나쁘게 겹쳐도 0.618 이상 = 헛 H69 없음. 덜 끼움 5 mm 17 %, 6 mm 1.5 %, 7 mm 0 % 가 "있음"
#define TK_SEAT_IN  0.61f
#define TK_JUMP_MT  4.0f       // 50 ms 에 위 홀만 이만큼 뛰면 고장
#define TK_HOLD_MS  1000u      // 이만큼 이어져야 바뀜
#define TK_THR_SVC  1.0f       // 기준 통 없이 맞출 때의 가득 문턱
#define TK_TOP_N    14u        // 자석이 아래 홀을 지난 뒤 펌프가 이만큼 돌아도 가득이 아니면 위 홀 고장으로 봄 (정상 약 8번)
#ifndef TANK_CHK_N
#define TANK_CHK_N  130u       // H68: 물통을 끼운 뒤 펌프 횟수 (QA 12-27: 6.67 L / 51 mL. 정상 최대 약 111)
#endif
#ifndef TANK_CHK_STOP
#define TANK_CHK_STOP 1        // 넘친 물이 물받이로 돌아와 H02 가 되는 시험에 합격하기 전에는 1 (멈춤), 합격 뒤 0 (안내만). QA·서비스 12-27
#endif
typedef struct { float z1, z2, thr, k; uint32_t mark; } TankCal;   // 0 점 둘 (비율), 가득 문턱 (mT), 이 제품의 세기 (틈 차이. 0.85~1.15)
#define TK_MARK 0x544B3333u
typedef struct { float b1, b2; uint8_t st, cal, hose, chk; uint16_t n; float v1, v2; } TankView;   // 서비스: r33 n, r34 hose, r35 v1 (V), r36 v2, r37 cal (0 이면 가득으로 멈춤)
void tk_boot(const NvIo* io);                                    // 전원 켤 때. io 가 0 이면 저장 없이 (시험)
uint8_t tk_step(uint32_t t, float v1, float v2, uint32_t pumps); // 50 ms 마다. pumps: hp_pump_starts()
void tk_nv(uint8_t still);                                       // tk_step 뒤. still: 모터가 모두 선 대기 (지우기는 이때만)
void tk_ack(void);                                               // H68 을 보고 시작을 누름: 물통을 뺄 때까지 다시 안 냄
uint8_t tk_hose(uint8_t on);                                     // 배수 호스 맞춤. 1 = 바뀜
int tk_cal(char c);                                              // 'Z' 물통 뺀 채 0 점, 그다음 'S' 공장 기준 통 (자석 z825.2) 또는 'E' 서비스에서 빈 물통. 0 = 됨, 그 밖은 까닭
TankView tk_view(void);
#endif
