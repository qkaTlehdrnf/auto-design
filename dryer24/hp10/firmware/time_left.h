// 남은 시간 표시 (첫 출시 필수, 마케팅·QA·법률 12-27). 화면에만 나감: 제어 (끝 판정, 회전수, 송풍, 최대 시간) 는 이 값을 읽지 않음
// 법률 (LAW-27): 지난 운전에 실제로 걸린 시간을 저장하거나 다음 시작 값으로 쓰지 않음. 첫 고침은 시작 5분 뒤부터 (양 어림 6분, 함수율 기울기 25분). 풍량 등급을 쓰지 않음.
//   빨래 양은 사람이 정한 문턱 몇 개로만 나눔 (학습·회귀 금지). 기울기도 두 점의 차이로만 구함
#ifndef TIME_LEFT_H
#define TIME_LEFT_H
#include <stdint.h>
#ifndef TL_LOAD
#define TL_LOAD 1                 // 빨래 양 어림 조각. 0 으로 빌드하면 최대 시간과 함수율만 씀
#endif
#define TL_CLS_MIN  6u            // 드럼 힘으로 양 단계를 정해 한 번 고치는 때 (디자인 12-27: 그 단계의 가장 많은 양으로)
#define TL_CALC_MIN 15u           // 양을 못 정하면 이때 "계산 중" 을 끄고 처음 값 그대로
#define TL_FIX_MIN  25u           // 그 뒤 함수율이 내려가는 빠르기로 고침
#define TL_WIN      15u           // 함수율이 내려가는 빠르기를 보는 폭 (분)
typedef struct {
  uint32_t t_prev, ms, cool_ms;   // ms: 말리는 시간만 (멈춤은 안 셈)
  float left, m, h[TL_WIN + 1u], tq_sum; uint16_t full, tq_n; uint8_t n, on, fixed, cls, was, slo; float dry_at;
 uint8_t hot, hold; uint32_t hot_t; } TimeLeft;
typedef struct { uint32_t t_ms; uint8_t state; float moist, target; uint16_t full_min, timed_min; float torque; uint16_t min_min, cls1, cls2; float more_k, more_add; uint16_t hot_min; uint8_t held_wait; uint16_t held_min; } TlIn;   // held_wait: 앞 운전의 남은 열일까 봐 보조 팬을 기다리는 중 (그동안 함수율로 안 고침). held_min: 그 뒤 팬이 켜진 섬세의 전체 시간 (고정 130). 한 번만 고치고 마를 때까지 그대로 셈 (마케팅 12-31)   // hot_min: 섬세가 더운 방으로 판단되면 새 시작 값 (고정), 아니면 0. 한 운전에 한 번만 씀
     // min_min: 코스 표. more_k, more_add: 마른 뒤 더 말리는 시간 = more_add 분 + more_k x 마르기까지 걸린 시간. cls1, cls2: 양이 3 kg, 7 kg 까지일 때의 전체 시간. 0 이면 양 어림을 안 쓰고 "계산 중" 도 없음

// state: hp_ctrl 의 ST_*. full_min: 그 코스 최대 양의 시간 (라벨 전부하 시간보다 짧지 않게, 인증). timed_min: 시간 건조면 고른 분, 아니면 0. torque: 드럼 토크 - 빈 드럼 토크 (N·m), 모르면 NAN
typedef struct { uint16_t min; uint8_t show, calc; } TlOut;   // show 0 = 안 보임. calc 1 = "계산 중" (코스 그림 깜박임). min 0 은 운전이 끝난 상태에서만
void tl_init(TimeLeft* x);
TlOut tl_step(TimeLeft* x, const TlIn* in);   // 주기마다
// 이불 뒤집기 알림 (디자인·성능 12-27): 말린 지 60분, 또는 45분 뒤에 함수율 30 % 에 먼저 닿을 때 한 번. 알림일 뿐 끝 판정에는 안 씀. show 1 = 이불·문 그림을 1초 주기로 같이 깜박임. beep = 이번 주기에 낼 소리 수 (처음 3, 5분 뒤 1). 10분이 지나거나 문을 열면 끝. 드럼과 가열은 그대로
#define FLIP_MIN 60u
#define FLIP_EARLY 45u
#define FLIP_PCT 30.0f
typedef struct { uint8_t st; uint32_t t0; } Flip;
void fl_step(Flip* f, uint8_t duvet, uint8_t state, uint32_t dry_ms, float moist, uint8_t* show, uint8_t* beep);
#endif
