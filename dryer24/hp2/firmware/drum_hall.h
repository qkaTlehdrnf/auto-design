// 드럼 회전 홀 센서 감시 (RL78, 100 ms 마다). QA 12-26: 필수, 주 감지. 전장 2026-12-26, 실물 시험 전
// 드럼 뒤쪽 자석 2개 (180도, 무게 균형) + 본체 홀 1개. 결과를 HpIn.mot_fault 에 넣는다.
#ifndef DRUM_HALL_H
#define DRUM_HALL_H
#include <stdint.h>
#define DH_MAGNETS     2u
#define DH_NO_TURN_MS  3000u    // QA 12-26: 신호 없음 한도 = max(3 s, 정속 신호 간격 x 3.5). QA 안은 x 3 이었으나 자석 하나만 남고 회전이 10 % 느리면 한도의 74 % 라 3.5 로 (64 %)
#define DH_SETTLE_MS   5000u    // QA 12-26: 기동·방향 전환 뒤 이 동안은 판정하지 않음 (잠정)
#define DH_MIN_GAP_MS  300u     // 46 rpm 이면 신호 간격 652 ms. 이보다 빠른 신호는 잡음으로 버림
#define DH_SLIP_WIN_MS 20000u   // 미끄러짐: 20 s 동안 센 회전이 기대의 40 % 아래. 자석 하나가 떨어지면 꼭 50 % 라서 그보다 낮게 (그 경우는 half 로 알려 자가 점검 E47)
typedef struct { uint32_t t_on, t_last, t_win, t_raw; uint16_t edges; uint8_t on, fault, dir, seen, half, raw; } DrumHall;
typedef struct { uint8_t n, lvl; } DhPin;
// 따로 끄고 켤 수 있음. 정지 판정에만 쓰고 빨래양·회전수·열·남은 시간 계산에는 쓰지 말 것 (법률 12-26). 신호가 없으면 멈추는 기본 기능은 둘 다 0 이어도 그대로
#ifndef DH_GAP_CHECK
#define DH_GAP_CHECK   1        // 간격 검사 (법률 진행 가능, QA 최종 12-26): 앞 신호와의 간격이 예상의 1배 ±35 % 또는 2배 ±30 % (자석 하나 빠짐, 기록만) 일 때만 '돈다' 로 봄
#endif
#ifndef DH_SLIP_CHECK
#define DH_SLIP_CHECK  1        // 20 s 동안 센 신호를 지령과 비교 (미끄러짐, 자석 하나 빠짐 기록).
#endif
#define DH_PULSE_MS    4u       // 1 ms 마다 읽어 이만큼 이어진 신호만 자석으로 봄 (버스트·정전기 거르기). 자석 신호 폭은 실물로 확인할 것
void drum_hall_init(DrumHall *d);
uint8_t drum_hall_pin_1ms(DhPin *p, uint8_t active);   // 1 = 새 자석 신호 확정 (이때 시각을 edge_ms 로)
// run_dir: hp_step 이 마지막으로 낸 drum_dir (문·15 V 차단 중에는 0 을 넣을 것), rpm_cmd: 드럼 지령 rpm (기동 뒤)
// edge_ms: 마지막 홀 신호 시각 (인터럽트가 기록), new_edge: 지난번 뒤 새 신호가 있었는지, motor_ok: RX26T 가 모터 회전을 확인 (1/0, 255 통신 없음)
// 반환: 0 또는 22 (모터는 도는데 드럼이 안 돎 = 벨트), 23 (둘 다 안 돎 = 걸림). 한 번 정하면 drum_hall_init 까지 유지
uint8_t drum_hall_step(DrumHall *d, uint32_t t, uint8_t run_dir, float rpm_cmd, uint8_t new_edge, uint32_t edge_ms, uint8_t motor_ok);
#endif
