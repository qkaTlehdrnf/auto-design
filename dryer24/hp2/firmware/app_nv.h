// 저장 기록과 주 루프를 잇는 층: 켤 때 읽기, 매 주기 잠금 쓰기와 가열 금지, 시리얼 명령. 전장 12-27. RL78
// 순서: anv_boot (플래시 준비 뒤) -> app_init -> app_set_nv(&nv) -> 주기마다 app_step. app_step 이 hp_tick 바로 뒤에 anv_step 을 부르므로 잠금 판정과 표시 바이트 쓰기가 같은 주기
#ifndef APP_NV_H
#define APP_NV_H
#include "nv_lock.h"
// 운전 기록은 잠금을 쓴 뒤와 운전이 끝난 뒤, 모터가 선 상태에서만. 운전 도중 정전이면 그 운전의 횟수는 남지 않음 (잠금은 남음)
#define ANV_DET_MS  1000u      // 시리얼 감지 핀이 이만큼 이어져야 답함
typedef struct { uint16_t n_hp, n_safe; HpLog hp; SafeLog safe; } NvLogRec;   // 판 2 (38판): 두 묶음의 길이를 함께 저장 -> HpLog 끝에 칸을 더해도 SafeLog 가 밀리지 않음 (인증 68절). 칸은 여전히 끝에만 더할 것
#define SN_LEN 16u   // 제품 일련번호 15 글자까지 (A~Z, 0~9, -) 와 끝의 0
typedef struct { uint8_t region, inv; char sn[SN_LEN]; uint8_t need, need_inv; } NvBoard;   // sn: 35판. 34판 기록 (2 byte) 을 읽으면 sn 은 비어 있음
uint8_t anv_sn(const NvIo* io, char out[SN_LEN]);   // 1 = 있음. 서비스 메뉴와 앱이 읽는 자리. 기판 번호는 AppNv.unit
//   // NV_BOARD (34판): 출고 지역 RG_*, 그 값 ^ 0xFF. 칸은 끝에만 더할 것
typedef struct { uint8_t permit[16], factory[16]; } NvKeys;      // 기판마다 다름. 비었으면 (모두 0xFF) 명령 거부
typedef struct { NvLockM lk; const NvIo* io; uint32_t t_log, t_det, unit; uint16_t run_i; uint8_t state_prev, ntc_prev, ipm_prev, prot_prev, run_v, run_b, run_h, log_due, det, n, over; char line[24]; float tc[8]; } AppNv;
void anv_boot(AppNv* a, const NvIo* io, uint32_t unit);        // unit: 제품 번호 (명령 인증에 들어감)
uint8_t anv_need(const NvIo* io);                // 1 = 냉매 모듈을 바꾼 뒤 냉매 점검에 아직 합격하지 않음 (36판, svc_menu)
uint8_t anv_need_set(const NvIo* io, uint8_t on);
uint8_t anv_region(const NvIo* io);     // 저장된 출고 지역, 없거나 깨졌으면 0xFF. 켤 때 app_init 뒤 app_set_region(&app, anv_region(io)). 없으면 한국 설정으로 돌고 누설 판정은 안 함
void anv_step(AppNv* a, uint32_t t, uint8_t hp_state, float t_drum_out, float t_fire);
// 시리얼 한 글자. 바깥 단자의 UART 에서만 부를 것 (조작 기판·Wi-Fi 쪽에서 부르면 안 됨). detect: 감지 핀, rnd: 예측할 수 없는 32 비트. 반환: out 에 답이 있으면 길이
// LOCK?  -> "LOCK A=OK B=BLANK F=0 P=0 X=000000000000 E53 C1 H0"   C: E50 이면 fire_reasons.csv 의 까닭, E53 이면 1 새 기판·7 풀이 대기. H: 85 도를 넘은 흔적이 지금 남음   (열쇠 없음)
// NONCE  -> "N 1234ABCD"
// VER?   -> "VER 39 L2" (펌웨어 판, 제품에 쓰인 기록 판). 읽기만, 허가 없이. 넣는 도구 규칙: 파일 안의 "HD10-FW V<판> L<기록 판>" 에서 L 이 제품의 L 보다 낮으면 거절 (옛 판이 안전 점검 기록을 못 읽음)
// TEMP?  -> "T A23.4 I23.1 O23.0 C23.2 D23.3 F23.1 E23.0 S23.2" (방, 드럼 입구, 드럼 출구, 응축, 토출, 화재, 증발기 입구, 흡입. "--" = 끊김·없음). 읽기만, 허가 없이. 공장 방 센서 검사 (생산기술 12-28)
// PUMP S | E | X | ?  -> 공장 허가 중에만 (pump_test.h). 결과는 PUMP? 로 되풀이해 읽음
// REGION <0~3>  -> 공장 허가 중에만. REGION? -> "REGION 3 G114" 또는 값이 없으면 "ERR 8" = 공장 시험 불합격 (서비스 12-28)
// PERMIT <16 자리>, FREE <16 자리>  -> "OK" 또는 "ERR n" (n: LK_* 답)
uint8_t anv_cause(const AppNv* a, uint8_t code);   // 서비스 화면에서 코드 뒤에 보일 까닭 (c01~). 0 = 보이지 않음. 25 권선, 31 누설, 50 화재, 53 잠금 기록
uint8_t anv_serial(AppNv* a, uint32_t t, uint8_t detect, int ch, uint32_t rnd, char out[64]);
#endif
