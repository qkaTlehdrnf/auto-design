// 안전 잠금 기록과 "비었음 = 가열 금지". QA·인증·생산기술 12-27. RL78
// 기판은 빈 채로 나감 -> 가열 금지 (송풍은 됨). 출하 시험이 콘솔 인증 뒤 임시 허가로 운전하고, 합격하면 "안 잠김" 을 두 벌 씀. 보수용 기판은 기사가 누설 확인과 송풍 확인 뒤 씀
#ifndef NV_LOCK_H
#define NV_LOCK_H
// 정전에도 잠금이 사라지지 않게 (QA 12-27): 가열은 "두 벌 모두 맞고 서로 같고, 안 잠김이고, 표시 블록이 비었을 때" 만. 하나라도 어긋나면 금지 (E53)
// 쓰는 순서: 표시 1 바이트 (지우기 없이 바로) -> 한 벌 -> 다른 벌 -> 되읽기 -> 표시 지움. 표시의 첫 바이트가 들어간 뒤에는 어디서 꺼져도 금지로 끝남
#include "nv_map.h"
#include "hp_ctrl.h"
#include "hp_safety.h"
#define LK_VER 1u
#define LK_PERMIT_MS (30u * 60000u)
#define LK_RETRY_MS  1000u
#define LK_HOT_C     85.0f          // 드럼 출구나 화재 센서가 이 위면 표시를 미리 씀
#define LK_HOT_OFF_C 75.0f          // 둘 다 이 아래로
#define LK_HOT_OFF_MS 60000u        // 이만큼 이어지면 지움
#define LK_NONCE_MS  30000u         // 난수를 준 뒤 이 안에 답할 것
#define LK_FAIL_MAX  5u             // 이만큼 틀리면
#define LK_FAIL_MS   (10u * 60000u) // 이동안 안 받음
enum { LK_OK = 0, LK_NO_AUTH, LK_NOT_BLANK, LK_LOCKED, LK_CHECK, LK_WRITE };   // 명령의 답
enum { LK_CMD_PERMIT = 1, LK_CMD_FACTORY = 2 };
enum { LK_OLD_YES = 1, LK_OLD_NO, LK_OLD_UNKNOWN };     // "옛 기판 잠금: 있음 / 없음 / 모름". 모름은 있음과 같은 길
#define LK_BLOW_MS  120000u
#define LK_BLOW_RPM 500.0f
#define LK_OPEN_MS  600000u         // 송풍을 마친 표시의 수명 (QA 12-27)
#define LK_DET_MS   1800000u        // 검지기 "이상 없음" 답의 수명 (잠정 30분, 전원이 꺼지면 바로 사라짐). E50 c07 해제와 "안 잠김" 쓰기가 함께 씀 (서비스·QA 12-27)
#define LK_BTN_MS   2000u
#define LK_COOL_C   50.0f
typedef struct { uint32_t run_min, boots, date, tool; uint16_t n; uint8_t old, cause_ok, entry, was; } LkSvcRec;   // 기사가 쓴 기록 (NV_FACTORY): 누적 운전 분, 전원 켠 횟수, 날짜 (모르면 0), 도구 번호 (기록용, 막는 데 안 씀), 쓴 횟수, 고른 답, 원인 점검, 들어온 방법, 그때 상태
typedef struct { uint32_t t0, t_done, t_btn, t_det; uint8_t det, blowing, open, up, down, go; } LkSvc;   // 서비스 쓰기 차례. RAM 에만: 전원이 꺼지면 처음부터
typedef struct { uint8_t refrig_level, detector_ok, door_closed, fan_cmd, svc_btn; float fan_rpm, t_in, t_out; } LkSvcIn;   // door_closed: 두 채널 모두 닫힘 1, 모두 열림 0, 다르면 2. svc_btn: T20 마개 안 단추 (RL78 전용 선)
typedef struct { NvLock have, want; uint8_t st, slot[2], flag, fail_n, nonce_on, permit, permit_n, ok, ok_n; uint32_t t_permit, t_permit_n, t_retry, t_fail, t_nonce, nonce; uint16_t fail_w; uint32_t t_cool; uint8_t armed, hot, pend; } NvLockM;
// mac: 기기 키로 AES-CMAC 앞 8 바이트 (하드웨어 코드가 채움). 입력은 난수 4, 명령 1, 제품 번호 4 바이트
typedef void (*LkMac)(uint8_t key, const uint8_t* m, uint8_t n, uint8_t out[8]);   // key: 명령 번호. 열쇠가 명령마다 다름 -> 전기함 공급사는 허가 열쇠만 받아 "안 잠김" 을 쓸 수 없음 (생산기술 12-27)
typedef struct { uint8_t shipped; } NvShip;   // NV_SHIP. 출하 완료 표시: 공장이나 기사가 "안 잠김" 을 처음 쓸 때 함께. 다른 칸은 끝에 더할 것. 조작 기판에서 복사하지 말 것
uint8_t lk_shipped(const NvIo* io);
void    lk_boot(NvLockM* m, const NvIo* io, HpLog* h, SafeLog* s);             // 전원 켤 때, hp_log·safe_log 를 읽은 뒤. 두 곳 가운데 하나라도 잠겼으면 잠김
uint8_t lk_step(NvLockM* m, const NvIo* io, uint32_t t, HpLog* h, SafeLog* s); // hp_step 바로 뒤, 같은 주기에. 판정한 주기에는 표시 1 바이트만, 두 벌은 다음 주기에. 1 = 방금 NV_LOCK 을 썼으니 이제 NV_LOG 를 쓸 것. 쓰기에 실패하면 잠금을 되돌려 유지하고 1초마다 다시
void    lk_prearm(NvLockM* m, const NvIo* io, uint32_t t, float t_drum_out, float t_fire);   // lk_step 뒤, 매 주기
uint8_t lk_heat_ok(const NvLockM* m);                                          // 0 이면 hp_heat_block(1)
uint8_t lk_factory_mark(const NvLockM* m);                                     // 1 = 임시 허가 중: 화면에 공장 표시
void    lk_challenge(NvLockM* m, uint32_t t, uint32_t rnd);                    // 콘솔이 물을 때마다 새 난수
uint8_t lk_permit(NvLockM* m, uint32_t t, uint32_t unit, const uint8_t mac[8], LkMac f);                       // 두 벌 다 비었을 때만. RAM 에만, 30분
uint8_t lk_factory_write(NvLockM* m, const NvIo* io, uint32_t t, uint32_t unit, const uint8_t mac[8], LkMac f);  // 비었을 때만. 쓰다 끊긴 기판은 깨진 것으로 보고 서비스 절차로
uint8_t lk_code(const NvLockM* m);                                             // ERRD_LOCK_BLANK (53) 또는 0
uint8_t lk_why(const NvLockM* m);                                              // 53 의 까닭: 1 새 기판, 7 E50 c07 을 푼 뒤 남은 순서를 기다림 (플래시에 남음). 0 = 53 아님
// 서비스 (서버·열쇠 없음, 앱·Wi-Fi 로는 안 됨). 서비스·인증·QA 12-27 순서: 냉매 단계 (selftest_gate) 에서 검지기 "이상 없음" 대답 -> 문 닫고 송풍 2분이 실제로 돎 (지령과 회전수)
// -> 문을 열고 마개 안 단추를 뗀 상태 -> 2초 누름 -> 뗌. 송풍을 마친 표시는 문을 열거나 단계를 나가도 남고 10분이나 전원 끊김에 사라짐
// 반환 0 아직, 1 송풍 마침 (문을 열고 단추를), 2 단추까지 됨: 이 주기에 lk_service_write 를 부를 것
uint8_t lk_svc_step(LkSvc* v, uint32_t t, const LkSvcIn* in);   // 화재 잠금이 켜져 있는 동안에도 부를 것 (검지기 답을 받아 두려고)
uint8_t lk_det_ok(const LkSvc* v, uint32_t t);   // svc_unlock 의 det_ok 로
enum { LK_P_DET = 1, LK_P_BLOW, LK_P_BTN };
uint8_t lk_svc_stage(const LkSvc* v, uint32_t t);   // 서비스 화면 P1 검지기 답, P2 송풍, P3 단추. 화면 53 (또는 E50 c07) 일 때만 보일 것
// 비었을 때 (또는 깨졌을 때: 이때는 "없음" 이라고 답해도 원인 점검이 필요) 만. 읽히는 기록은 잠겼든 아니든 절대 안 바꿈. cause_ok: 상 저항·절연 합격 + 그 잠금의 원인 점검
uint8_t lk_service_write(NvLockM* m, const NvIo* io, LkSvc* v, const LkSvcRec* r, const HpLog* h, const SafeLog* s);
#endif
