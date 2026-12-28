// 송풍기 토크 상수 스스로 재기 (RX26T). QA (가)·법률 12-26 진행 가능
// 조건 (법률): 운전이 끝나 송풍기가 원래 꺼질 때만 잰다. 재려고 일부러 끊지 않는다. 값은 토크 상수 보정에만 쓰고 송풍기 고장·벨트 판정에 쓰지 않는다. 기록은 기기 안에만 두고 서버로 보내지 않는다.
// 방법: 꺼지는 동안 전류 0 을 유지하면 지령 전압이 곧 역기전력이다. 여러 속도에서 |v| 와 w (전기각속도) 의 기울기 = lambda (죽은 시간 같은 고정 전압 오차는 절편으로 빠짐), Kt = 1.5 x 극쌍 x lambda. 부품 추가 없음
#ifndef KE_MEAS_H
#define KE_MEAS_H
#include <stdint.h>
typedef struct { float lam_nom, alpha, t_ref, w_lo, w_hi, i_max; } KeCfg;      // 사양서 값, 자석 온도 계수 (1/K, 음수), 기준 온도, 재는 전기각속도 범위, 전류 0 으로 볼 한도
typedef struct { double sw, sv, sww, swv, svv; uint32_t n; uint16_t runs; float gain; uint8_t active; } KeMeas;   // gain = 실제 / 사양 (기준 온도로 환산), runs = 받아들인 횟수
#define KE_G_LO 0.85f
#define KE_G_HI 1.15f
#define KE_MIN_N 500u          // 1 ms 표본
void ke_init(KeMeas* k, float gain_saved, uint16_t runs_saved);
void ke_begin(KeMeas* k, uint8_t normal_end);                                  // normal_end: 식힘까지 정상으로 끝나 꺼질 때만 1. 문 열림, 고장, 정전은 0
void ke_sample_1ms(KeMeas* k, const KeCfg* c, float vd, float vq, float id, float iq, float w);
uint8_t ke_end(KeMeas* k, const KeCfg* c, float t_magnet);                     // 1 = 받아들임 -> gain, runs 를 저장
// scale: RL78 이 정해 보낸 배율 (fw_app/cal_store.c 의 cal_run_ke). 공장 계수가 있으면 늘 1 이고 여기서 잰 값은 기록만 (QA 12-26)
float ke_kt(const KeCfg* c, float scale, float pole_pairs, float t_magnet);
#endif
