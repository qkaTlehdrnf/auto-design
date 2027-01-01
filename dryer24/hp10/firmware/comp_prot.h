// RX26T: 압축기 전류 보호 (전장 12-26, 인증·QA 요청, 클래스 B 대상). 1 ms 마다. 몸통 밖 보호기를 없앤 자리를 맡는다
// 느린 과부하, 한 상 빠짐, 모두 빠짐, 전류 읽기 고장. 순간 과전류는 IPM, 회전 잃음과 기동 실패는 comp_guard 가 본다
// 이 칩이 틀려도 하드웨어 느린 차단 (comp_protect/) 이 따로 끊는다
#ifndef COMP_PROT_H
#define COMP_PROT_H
#include <stdint.h>
#define CP_CONT_A    3.2f      // 이 실효 전류까지는 계속 됨 (정상 최대 2.7 A). 압축기가 정해지면 Ke 로 다시 정함
#define CP_TAU_S     60.0f     // 열 모형 시정수. 4.5 A 면 처음부터 약 42 초
#define CP_FAST_A    5.0f      // 이만큼 2 초면 바로
#define CP_MIN_A     0.15f     // 도는데 세 상이 모두 이 아래면 빠짐
// 까닭 11 (WHY_SLOWCUT, hp_ctrl.c): IPM 의 SD 가 100 ms 넘게 눌림 = 하드웨어 느린 차단. sd_sense.c
#define CP_OFFSET_A  0.5f      // 끈 동안 읽은 값이 이보다 크면 전류 읽기 고장
enum { CP_OK = 0, CP_OVERLOAD, CP_PHASE, CP_OPEN, CP_SENSOR };   // comp_guard 의 까닭 (CS_*) 뒤에 7~10 으로 보냄: cp_why(). RL78 은 7 (과부하) 을 회전 잃음처럼 2번에 끝냄 (hp_ctrl.c)
typedef struct { float heat; uint16_t fast, phase, open, sens; uint8_t trip; } CompProt;   // heat 는 멈춰도 저절로 식기만 하고 지워지지 않음
// rms[3]: 앞 전기각 한 바퀴의 상전류 실효값, inst_sum: 세 상 순간값의 합, on: PWM 을 내는 중, dc: 권선 예열 중. 반환 0 = 정상, 그 밖 = comp_guard 에 CG_F_FAULT 를 넣을 것
uint8_t comp_prot_1ms(CompProt* p, const float rms[3], float inst_sum, uint8_t on, uint8_t dc);
void comp_prot_ack(CompProt* p);        // 지령이 0 이 된 뒤 comp_guard 가 풀릴 때만. 열은 남김
uint8_t cp_why(const CompProt* p);
uint8_t cp_heat_pct(const CompProt* p);   // 100 = 끊는 자리
// 상전류 묶음 (RX26T -> RL78, 상태 묶음과 번갈아 100 ms 마다): 0xA8, 순번, 압축기·송풍기·드럼 상전류 실효 (0.01 A), 상 차이 % x3, 압축기 열 %, CRC16. 공장 콘솔과 RL78 이 읽음
typedef struct { uint8_t seq, imb[3], heat; float a[3]; } CurStat;
#define CUR_LEN 16u
void cur_pack(uint8_t f[CUR_LEN], const CurStat* s);
int  cur_unpack(const uint8_t f[CUR_LEN], CurStat* s);   // 1 = 합격
uint8_t cp_imbalance(const float rms[3]);                // (가장 큰 상 - 가장 작은 상) / 가장 큰 상, %
// 과열 정지 (36판, 인증 65절): 팬, RL78, 통신과 상관없이 이 칩이 스스로 끊음. 105 °C 가 0.5 초 이어지면 끊고 85 °C 아래에서 풂. 송풍기·드럼도 같은 방열판이라 부르는 쪽이 hot 이면 세 모터 PWM 을 모두 끌 것
// 온도를 모르면 (NTC 끊김) 여기서는 안 끊음: RL78 이 E18 로 새 시작을 막고 팬을 전속으로 돌림
#define IPM_HOT_C   105.0f
#define IPM_COOL_C   85.0f
#define IPM_HOT_MS  500u
typedef struct { uint16_t n; uint8_t hot; } IpmHot;
uint8_t ipm_hot_1ms(IpmHot* h, float t_hs);
#endif
