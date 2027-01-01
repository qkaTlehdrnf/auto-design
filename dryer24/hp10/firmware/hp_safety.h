// 시작 전 안전 회로 자체 점검 (전장 2026-12-26, QA·인증 요청). RL78/G23 에서 hp_step 바로 앞에 50 ms 이하 주기로 부름
// 회로: electronics/safety/safety_circuit.md. 15 V 두 곳은 RX26T 가 재어 통신으로 보냄 (통신이 끊기면 NAN)
#pragma once
#include "hp_ctrl.h"
#ifdef __cplusplus
extern "C" {
#endif
typedef struct {
  float v15_fan, v15_comp;   // 송풍·드럼 IPM 15 V, 압축기 IPM 15 V
  float t_fire;              // 화재 전용 NTC. MCU 도 읽음 (비교기 입력을 버퍼로)
  uint8_t cmp_fire;          // 화재 비교기 출력을 RL78 이 직접 읽음 (디지털 입력 1개). 1 = 넘어감
  uint8_t latch_q;           // 시작 래치 출력
  uint8_t hold;              // 예약 중이거나 원격 허용 중 (hp_region 의 t_delay_end || remote_armed). 누름을 점검한 뒤 운전 대신 대기로 감
  uint8_t go;                // 예약이 끝났거나 원격 시작이 옴 (한 번). 대기 중일 때만 듣고, 다시 점검한 뒤 운전
  uint8_t tco;               // 온도 퓨즈 (드럼 출구, 24 V 줄): 0 모름 (옵토 전원 꺼짐, 이 판에 없음), 1 이어짐, 2 끊김
  uint8_t wind_fit;          // 1 = 송풍기 권선 NTC 와 140 도 비교기가 있음
  uint8_t wind_open;         // t_wind 가 NAN 일 때: 1 끊김, 0 단락
  float t_wind;              // 송풍기 권선 C
  uint8_t sd;                // 압축기 IPM 의 SD: 0 이 판에 없음, 1 높음 (또는 모름), 2 낮음. 고압 줄 시험 때 낮아져야 하고, 평소에는 높아야 함 (인증 12-27)
} SafeIn;
typedef struct {
  uint8_t tst_hps;           // 1 = 고압 줄을 잠깐 끊음 (압축기 15 V 만 꺼져야 함)
  uint8_t tst_fire;          // 1 = 시험 저항으로 화재 비교기를 넘김 (둘 다 꺼져야 함)
  uint8_t latch_clr;         // 1 = 래치 지움. 켜는 출력은 없음
  uint8_t tst_wind;          // 1 = 시험 저항으로 권선 비교기를 넘김 (둘 다 꺼지고, 시험을 거둬도 꺼진 채여야 함)
  uint8_t wind_rst;          // 1 = 옵토 줄의 24 V 를 잠깐 끊어 권선 비교기의 붙듦을 풂 (RX26T 는 재우지 않음)
  uint8_t standby;           // 1 = 저전력 대기: 옵토 LED 전원을 끊고 (15 V 꺼짐) RX26T 를 재움. 래치 전원은 유지
  uint8_t hold_lost;         // 1 = 대기가 풀림 (문 열림, 래치 꺼짐, 고장). 예약·원격 허용을 지우고 앱에 알릴 것
  uint8_t hot_load;          // 1 = 정전으로 멈췄는데 드럼 출구가 50 °C 넘었음. 화면에 "빨래를 꺼내 펼쳐 식히세요" (H63). 문을 열면 지워짐
  uint8_t busy;              // 점검 중 (화면 "확인 중")
} SafeOut;
typedef enum { SF_NONE = 0, SF_OPEN_ON, SF_LATCH_STUCK, SF_CLOSED_ON, SF_NOT_ON, SF_HPS_CUT, SF_FIRE_CUT, SF_FIRE_LATCH, SF_LOST, SF_COMM, SF_NTC, SF_COMP_SW, SF_SD, SF_FET2_ON, SF_OPTO2_ON, SF_COMP_LINE, SF_N } SafeFail;
typedef struct { uint16_t fail_n[16], latch_noise_n; uint8_t last, fire_latch_bad; uint32_t hist; uint8_t lock; uint8_t fire_why, fire_why_n; uint16_t outage_n; uint8_t wind_why, wind_max; uint16_t wind_n; } SafeLog;
enum { FW_HOT = 1, FW_CMP, FW_LOST_HOT, FW_MARK, FW_TCO, FW_NTC, FW_RECORD };   // fire_why = 서비스 모드 c01~c07 (service/codes/fire_reasons.csv)
enum { WW_HOT = 1, WW_OPEN, WW_SHORT };                                             // wind_why: E25 가운데 권선 과열, 권선 센서 끊김, 단락. 0 이면 회전 문제
   // EEPROM. fail_n[이유], 화면 코드 E44, 화재 시험(SF_FIRE_*) 은 E45, 운전 중 SF_LOST·SF_COMM 은 E46 (화재 의심이면 E50), SF_NTC 는 E12. 단계: 1 문 열림 = SF_OPEN_ON, 2 누르기 전 = SF_LATCH_STUCK·SF_CLOSED_ON, 3 누른 직후 = 나머지
extern SafeLog safe_log;
void safe_init(void);
void safe_cancel(void);   // 서비스 점검을 거둠 (35판): 자체 점검 중에 붙들고 있던 누름을 버리고 래치를 지움. 안 부르면 그 누름이 뒤늦게 보통 건조를 시작함. 다시 돌리려면 문을 한 번 열어야 함
void safe_service_unlock(void);   // 서비스 모드에서만. 잠금: 최근 20번 점검 중 실패 3번 또는 연속 2번 (QA 12-26 잠정). lock 에는 화면 코드(44·45)가 남음
// in 을 고쳐 hp_step 에 넘길 것: 점검이 끝날 때까지 시작 누름을 잡아 두고, 화재 NTC 가 더 뜨거우면 그 값을 드럼 출구로 씀
void safe_step(HpCtrl* c, HpIn* in, const SafeIn* s, SafeOut* o);
#ifdef __cplusplus
}
#endif
