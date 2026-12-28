// 수분 전극 선 끊김 확인 (E19, 전장 12-26). 하드웨어는 만지지 않음
// 회로: RL78 핀 -> 470 k -> (읽는 점 TAP) -> 470 k -> 전극 A. 전극 B -> 200 k -> 0 V 로 붙든 전류 읽기 (드럼과 같은 전위). 전극 끝에서 A-B 사이 1 nF (C0G)
// 법률 12-26: 구동은 0 V 와 5 V 사이만 (0 V 아래로 안 내림), 두 전극의 역할을 바꾸지 않음, 펄스 응답은 이어짐·끊김 판정에만 씀 (수분 계산·보정·건조 끝 판정에 쓰지 않음)
// 한 번 시험: A 를 0 V 로 5 ms 이상 두었다가 5 V 로 올림. 0.4 ms 뒤 TAP 을 읽고, 올린 뒤 20 ms 와 내린 뒤 20 ms 의 전류 적분 차이의 절반을 전하로 봄 (상쇄: 오프셋, 전원 잡음)
//   선이 끊기면 A 가 바로 5 V 로 뛴다 (전선 용량 100 pF 뿐). 이어져 있으면 1 nF 를 채우느라 늦다. 젖은 빨래는 A 를 더 끌어내리므로 끊김으로 오인하지 않음
#ifndef MOIST_LINK_H
#define MOIST_LINK_H
#include <stdint.h>
#define ML_PERIOD_MS   600000u   // 운전 중 10 분마다 (QA)
#define ML_RETRY_MS    1000u     // 확정할 때까지 1 초 간격
#define ML_OPEN_N      5u        // 끊김이 이만큼 이어지면 확정
#define ML_UNK_MS      30000u    // 드럼이 도는데 이만큼 "모름" 만 이어지면 끊김 (멈춰 있을 때는 모름으로 둠)
#define ML_CV          5.0f      // 기준 전하 nC (1 nF x 5 V)
enum { ML_UNK = 0, ML_OK, ML_OPEN };
typedef struct { uint32_t t_try, t_ok, t_camp; uint8_t busy, n_open, open, st_was, dry_was, started; } MoistLink;
uint8_t ml_classify(float node_ratio, float q_nc);   // node_ratio = 전극 A 전압 / 5 V (= 2 x TAP / 5 V - 1), q_nc = 위 전하
void ml_init(MoistLink* m);
// 50 ms 마다. state: hp_ctrl ST_*, start: 시작 버튼, turning: 드럼 지령이 있음, has: 새 시험 결과가 왔음, res: ml_classify 값. 반환 1 = 지금 시험을 한 번 할 것. 결과는 m->open
// dry: 지금 '말랐다' 로 읽힘 (HpCtrl.t_dry_ok != 0). 막 말랐다고 읽은 때 다시 봐서, 10 분 사이에 끊긴 것을 '다 마름' 으로 끝내지 않음 (끝 판정까지 60 s 가 있음)
uint8_t ml_step(MoistLink* m, uint32_t t, uint8_t state, uint8_t start, uint8_t turning, uint8_t dry, uint8_t has, uint8_t res);
#endif
