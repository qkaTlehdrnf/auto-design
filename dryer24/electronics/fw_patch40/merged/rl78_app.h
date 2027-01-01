// RL78 주 프로그램의 제어 부분 (전장 2026-12-26, 뼈대). 50 ms 마다 app_step 한 번
// 순서: RX26T 상태 받기 -> 온도 변환 -> 송풍기 감시 -> 시작 전·운전 중 안전 점검 -> hp_tick (설계 hp_main.c: 드럼 홀, 고장 우선순위, 건조 제어) -> RX26T 지령
// 하드웨어를 직접 만지지 않는다. 핀·ADC·UART·감시 타이머는 부르는 쪽 (아직 없음)
#ifndef RL78_APP_H
#define RL78_APP_H
#include "app_nv.h"
#include "door_power.h"
#include "hp_safety.h"
#include "hp_main.h"
#include "fire_sound.h"
#include "time_left.h"
#ifndef DEL_HOT_ICON
#define DEL_HOT_ICON 1   // 더운 방 섬세의 온도계 그림 (법률 확인됨 12-28). 0 이면 뺌
#endif
#include "ntc_mix.h"
#include "press.h"
#include "hp_region.h"
#include "moist_link.h"
#include "aux_mon.h"
#include "tank_sense.h"
#define ALT_KPA 89.9f              // 약 1,000 m. 이 아래면 최대 시간을 늘림 (성능·QA 12-26)
#define APP_TICK_MS      50u
#define LINK_LOST_MS     300u     // 새 상태가 이만큼 안 오면 통신 끊김 (E46 은 hp_safety 가 판정)
#define BLOWER_START_MS  10000u   // 켠 뒤 이 동안은 안 봄
#define BLOWER_LOST_MS   3000u    // 그 뒤 최저 회전수 아래가 이만큼 이어지면 E25
#define BLOWER_MIN_RPM   500.0f
#define LINK_LEN         16u
// RX26T -> RL78, 100 ms 마다. 0xA5, 순번, 상태비트, v_in(0.1V) , v15_fan, v15_comp(0.1V), 케이스(0.1C, 0x7FFF=모름), 송풍 rpm, CRC16 (작은 자리 먼저)
enum { RXF_DRUM_TURN = 1, RXF_COMP_STOP = 2, RXF_COMP_PWR = 4, RXF_SD_LOW = 8 };   // COMP_PWR: 그 멈춤이 전원 끊김 때문 (QA: 고장으로 세지 않음)
#define IN_LOW_V 85.0f            // comp_guard.h 의 CG_IN_LOW_V 와 같은 값
#define IN_LOW_LOOK_MS 1000u
   // COMP_STOP: 지령이 있는데 압축기가 멈춤 (comp_guard). 지령이 0 이 될 때까지 켜져 있음
//        // 드럼 모터가 지령의 절반 넘게 도는 것을 RX26T 가 확인
typedef struct { uint8_t seq, flags; float v_in, v15_fan, v15_comp, t_hs, fan_rpm; } RxStat;
void link_pack(uint8_t f[LINK_LEN], const RxStat* s);
int  link_unpack(const uint8_t f[LINK_LEN], RxStat* s);   // 1 = 합격
// 압축기가 멈춘 순간의 기록 묶음 (멈춘 뒤 10번 보냄, 상태 묶음 사이에): 0xA6, 까닭, 회전수(0.1Hz), 상전류 꼭지(0.01A), 버스(0.1V), 기록 번호, CRC16
void stop_pack(uint8_t f[LINK_LEN], uint8_t id, uint8_t why, float hz, float amp, float vbus);
int  stop_unpack(const uint8_t f[LINK_LEN], uint8_t* id, uint8_t* why, float* hz, float* amp, float* vbus);
typedef struct {
  uint32_t t_ms;
  float r_drum_in, r_drum_out, r_cond, r_dis, r_amb, r_fire, r_shell; uint8_t shell_fit;   // r_shell: 압축기 몸통, shell_fit: 기판 설정 (1 = 몸통 NTC 와 비교기 있음). 당김 1 kohm
    // NTC 전압 비율 0~1
  float moist_pct;
  uint8_t door_a, door_b, tank_full, hp_switch_ok, start_btn, filter_in, cmp_fire, latch_q, hold, go;
  uint8_t sump_hi, preheat_ok, sump2;                                 // 물받이 플로트 (hp_ctrl.h), sump2 = 넘침 쪽 감지 (0 마름, 1 젖음, 2 센서 없음), plock_allow() 의 결과 (서비스·공장 모드면 0)
  uint8_t hall_new; uint32_t hall_ms;                          // 홀 인터럽트: 지난번 뒤 새 신호, 그 시각
  const uint8_t* frame;                                        // 새로 받은 묶음, 없으면 NULL
  float drum_rpm;                                              // RX26T 에 보낸 드럼 지령 rpm 과 같은 값 (0 = 46). 다르면 정상 제품이 E22 로 멈춤
  uint8_t sd_fit;            // 기판 설정: 1 = 끊는 신호가 압축기 IPM 의 SD 핀에도 감. RX26T 가 SD 를 읽어 RXF_SD_LOW 로 알림
  uint8_t press_ack; int32_t press_raw; float press_kpa;       // 대기압 센서: 마지막 읽기 (1 s 마다 새로 읽을 것)
  // 설계 12-26 (인증·QA 필수): 예약·원격·15분 자동 끔을 hp_power 로 잇는 입력. 조작 기판 명령 (panel_cmd 가 받아들인 것만) 을 그대로 넣음
  uint8_t remote_req;        // PC_REMOTE_START 받음
  uint8_t arm_remote_btn;    // 기계 앞 "원격 허용" 버튼 누름 (문 닫힘일 때만 허용됨)
  uint8_t arm_sched_btn;     // 인증 12-27: 기계 앞 "앱 예약 허용" 버튼 (원격 허용과 따로)
  uint8_t delay_local;       // 1 = 예약을 본체 조작부에서 맞춤 (사람이 앞에 있음, 허용 필요 없음). 0 = 앱 (sched_armed 필요)
  uint16_t delay_min;        // PC_SCHEDULE 받음 (분, 0 = 없음)
  uint8_t wifi_set;          // 0 그대로, 1 사용자가 Wi-Fi 켬, 2 끔
  uint8_t st_level;          // selftest_gate 의 단계 (STL_NONE = 0 이 아니면 자가 점검 중: 예약·원격 거절, Wi-Fi 명령 끔)
  uint8_t moist_fit, moist_new; float moist_node, moist_q;     // 전극 연결 시험 (moist_link.h): 회로 있음 (제품은 늘 1), 새 결과가 왔음, 전극 A 전압 비율, 전하 nC
  uint8_t aux_fit; uint16_t aux_pulses;                        // 보조 팬 회전 신호 (aux_mon.h): 선 있음 (제품은 늘 1), 지난 호출 뒤 센 신호 수
  uint8_t ipm_fit; uint16_t ipm_pulses;                        // 방열판 팬 회전 신호 (안전 저압, RL78 입력): 선 있음 (제품은 늘 1), 지난 호출 뒤 센 신호 수
  uint8_t tco_fit, tco_a, tco_b;                               // 온도 퓨즈: 판에 있음, 앞쪽 24 V 있음, 뒤쪽 24 V 있음
  uint8_t wind_fit; float r_wind;                              // 송풍기 권선 NTC (100 kohm, 당김 10 kohm), 전압 비율
  uint8_t ntc3_fit;                                            // 1 = 드럼 입구·출구·권선 센서의 저항이 서로 다른 판 (E54 점검). 제품은 늘 1
  uint8_t hall_low;                                            // door_power 의 low: 홀 전원을 껐는데도 "자석 있음" 으로 읽힌 선 (HL_*). 0 = 정상
  uint8_t ntc_recheck;                                         // 콘솔 "센서 자리 다시 확인": 1 이면 옛 확인을 지움 (생산기술·QA 12-27). 서비스 모드를 끝낼 때도 저절로 지워짐
  uint8_t tank_fit; float tank_v1, tank_v2;                    // 물통 아날로그 홀 둘 (위 z825.2, 아래 z817.2): 판에 있음 (제품은 늘 1), 5 V 에 대한 비율. 1 이면 tank_full 은 안 봄
  char tank_cal;                                               // 서비스 SI_TANK_ZERO 면 'Z', SI_TANK_EMPTY 면 'E', 없으면 0
  uint8_t svc_h57_clr;                                         // 서비스 항목 SI_NOT_DRY_CLEAR (17) 를 받음 (T20 서비스 버튼 단계에서만): H57 횟수를 지움
  uint8_t svc_aux;                                             // 서비스 항목 SI_AUX_FAN (16) 의 차례가 도는 동안 1 (svc_menu 가 넣음). 0 -> 1 에서 한 번 시작, 0 이 되면 중단
  uint8_t hose_cmd;                                            // PC_HOSE 받음: 0 없음, 1 물통으로, 2 배수 호스로 (panel_cmd 가 받아들인 것만)
  uint8_t ntc2_fit; float r_evap_in, r_suction;                // 증발기 입구·흡입 관 NTC (10 kohm, 당김 24.9 kohm): 판에 있음 (제품은 늘 1). 냉매 자가 점검에만 씀
  float drum_nm;                                               // 드럼 토크 - 빈 드럼 토크 (N·m). 0 이하 = 모름 (RX26T 상전류 묶음을 잇기 전). 남은 시간 표시에만 씀
} AppIn;
#ifndef AMB_FIX_C
#define AMB_FIX_C 0.0f   // 실내 센서 자리 보정 (바닥 공기가 방보다 낮으면 +). QA CFD·시제품 뒤에 정함
#endif
typedef struct { HpOut hp; SafeOut safe; uint8_t ipm_fault;   /* E26 방열판 팬 멈춤: 다른 번호가 없을 때만 보임. 건조는 이어 돎 (95 °C 감속, 105 °C 정지가 맡음) */
  uint8_t code_alt;    /* 1 = app_code 를 남은 시간과 번갈아 보일 것 (건조가 이어지는 동안의 E26). 소리 없음 */
  uint8_t aux_alt;   /* 다 마르고 끝난 뒤 E27 을 한 번 알리는 동안 (LCD_REQ): 1 = 지금 0:00 을, 2 = 지금 E27 을 보일 차례 (3초씩, app_code 도 맞춰 줌). 소리·깜박임·온도계 없음 */
  int16_t r04_x10;   /* 서비스 r04 방 온도, 0.1 °C 단위 정수 (25.3 °C = 253, r25 처럼 0.1 단위로 세 자리에). 제어가 쓰는 값 그대로, 화면 범위 -9.9~99.9 로 자름, 못 읽으면 R04_NONE = "---" (인증 87절) */
  uint8_t aux_test, aux_left;  /* 서비스 "보조 팬" 항목: ATR_* (1 합격, 2 최대 단 신호 안 맞음, 3 느린 단, 4 둘 다, 5 도중에 멈춤, 6 시작 못 함, 7 최대로 도는 중, 8 느린 단으로 도는 중). aux_left: 도는 중 남은 초 (40~1, 화면 -40~-01), 아니면 0. 결과는 서비스 메뉴를 나가거나 항목을 새로 시작할 때까지 유지 */
  uint8_t prot_lock; /* 1 = 보호 정지 반복으로 시작이 막힘 (풀릴 때까지). 앱에 계속 보이고, 시작 삼각형을 끄고, 앱의 원격·예약 버튼은 흐리게 */
  uint8_t prot_on;   /* 1 = 막힌 채 켜졌거나 (5초, 소리 없음) 시작·예약을 누른 뒤 5초: E34 를 보임 (app_code 도 맞춰 줌) */
  uint8_t prot_beep; /* 1 = 이번 주기에 거절 소리 한 번 (시작·예약을 누른 때만) */
  uint8_t dry2;      /* 최대 시간까지 안 마른 운전이 두 번 이어짐 (H07 두 번, 막지 않음). 1 = 두 번째 운전의 끝 화면, 2 = 켤 때 5초, 3 = 그 밖 (앱에만). 1 과 2 에서는 hp.error·err_detail 이 H57 을 가리킴 */
  uint8_t end_filter; /* 1 = 정상으로 끝난 화면: 0:00 과 함께 필터 그림을 깜박임 없이. 끝난 까닭이 정상이면 늘 같음: 코스·걸린 시간·방 온도·기동 횟수로 가르지 말 것 (법률, EP2333149). 이때 온도계는 끔 */
  uint8_t aux_on;    /* 1 = 화면이 켜진 뒤 5초, E27 을 깜박임 없이 (인증 82절, 고칠 때까지 켤 때마다). 코스 그림·시작 표시·조작은 평소대로 */
  uint8_t aux_beep;  /* 1 = 이번 주기에 짧은 소리 한 번 (H05 와 같은 소리, 끝 음악 대신) */
  uint8_t aux_end;   /* 1 = 보조 팬이 고장 난 채 덜 마르고 끝남. E27 만 깜박임 없이 (H05·H06·H07·H67 대신), 0:00 과 온도계·필터 그림 끔. 사라지고 다시 보이는 규칙은 hot_end 와 같음 */
  uint8_t room_wait, hot_slow, left_blink;   /* 섬세 (디자인·법률 12-28, LCD_REQ): room_wait 1 = 방 온도 판단 전, 섬세 그림을 2초 주기로 깜박임. hot_slow 1 = 더운 방이라 천천히 말림, 온도계를 깜박임 없이 켬 (번호·소리 없음, 필터 그림과 안내는 이 때문에 켜지 말 것, 다른 제어에 쓰지 말 것). left_blink 1 = 1:45 로 바뀐 뒤 3초, 숫자를 깜박임 */
  uint8_t charge_g;   /* r38: 자가 점검이 쓰는 냉매량 (114, 140). 0 = 지역 값이 없음, 화면 "---" */
  uint8_t tank_chk, hose, hose_ok, hose_beep, tank_cal_r;   /* tank_cal_r: 서비스 맞춤 결과, 이번 주기만 (0 없음, 1 됨, 2~6 까닭, tk_cal) */   /* tank_chk: H68 물통 확인. hose: 배수 호스 맞춤 (P 1). hose_ok: 지금 바꿀 수 있음 (panel_cmd 의 hose_ok 로). hose_beep: 이번 주기에 바뀜 -> 소리와 "P 1/P 0" 3초 */ uint8_t mot_fault, link_ok, hall_half, press_fault, moist_test, timed_check; uint8_t powered, wifi_on, delay_on, remote_armed, sched_armed;   uint8_t aux_fault, aux_note;   /* aux_fault: 보조 팬이 안 돎 (E27, 멈추지 않음). aux_note: 1 = 더운 방 시작이라 H05 와 번갈아 E27 을 보일 것 (QA 12-27) */ uint8_t shell_wait, shell_c;   // 서비스 12-27: E49 로 시작을 거절한 뒤 3초 동안 1 = 거절음, 온도계 그림과 몸통 온도 (shell_c, °C). 그 뒤 다시 E49
 uint8_t ntc_mix; float ntc_t[3]; uint8_t ntc_odd;   /* 다른 센서들과 3 K 넘게 달라 기준에서 뺀 센서 비트: 1 응축, 2 실내, 4 화재, 8 토출, 16 몸통 */   /* 서비스 화면: E54 까닭 (NM_*), 드럼 입구·출구·권선이 읽은 온도 */ uint8_t alarm_lv;   /* E50 소리 (fire_sound.h): 2 = 80 dBA, 1 = 65 dBA, 0 = 끔. 부저에는 이 칸을 낼 것 */ uint8_t alarm_refc;   /* E31 부저 (서비스·QA·인증 12-27): 0.2초씩 세 번, 1.4초 쉼, 되풀이. 이 칸 그대로 부저에 낼 것. 소리 끄기 설정과 무관. E50 은 hp.alarm_fire 로 계속 울림 */ uint8_t hall_short; /* 1 = 필터나 플로트의 신호선이 접지에 붙음. 서비스 기록용 */ uint8_t tank;   /* 1 = 화면의 물통 (H02): 센서가 가득이거나 물통 멈춤 상태. 물이 안 들어가 멈춘 때는 센서가 가득이 아님 (서비스 12-27) */ uint8_t eco;   /* 화면의 "eco" 칸을 그대로 이 값으로 (인증 12-27): EU·UK 기본 코스를 고른 때부터 운전 끝까지 */ TlOut left; uint8_t flip, flip_beep;   /* 이불 뒤집기 알림: time_left.h */ uint8_t dry_lv, tank_soon; uint8_t hot_block, hot_end;   /* 32판: 섬세를 더운 방이라 안 시작함 / 덜 말리고 끝냄 (1 거의 마름, 2 조금 젖음, 3 젖음). 문구와 표시는 디자인·서비스가 정함, E 표시 금지. hot_end 일 때 끝 소리는 짧게 한 번 */    /* dry_lv: 건조 정도 1 다림질, 2 기본, 3 더 마름 (0 = 정도가 없는 코스). tank_soon 1 = 물통 그림을 깜박임 없이 켬: 더 마름 + 양 "큼" 이면 끝나기 전에 찰 수 있음 (디자인·인증). 소리·번호 없음 */   /* 남은 시간 (time_left.h): show, calc, 분. 화면과 앱에만 */ } AppOut;   /* 설계 12-26: powered 0 = 15분 자동 끔 (부르는 쪽이 대기 0.3 W 로), wifi_on 0 = ESP32 무선 끔 */   // moist_test: 1 = 전극 연결 시험을 한 번 할 것. timed_check: 끊긴 채 시간 건조를 상한까지 돎 -> "다 말랐는지 확인하세요"
//   // hall_half: 1 = 자석 하나 빠짐 의심. EEPROM 기록만, 멈추지 않음 (서비스·법률 12-26)
enum { ATR_NONE = 0, ATR_PASS = 1, ATR_BAD_HIGH = 2, ATR_BAD_LOW = 3, ATR_BAD_BOTH = 4, ATR_STOP = 5, ATR_BLOCK = 6, ATR_HIGH, ATR_LOW };   // 1~6 은 화면 결과 번호 그대로 (LCD_REQ)
#define R04_NONE 32767
#ifndef AUX_BAD_BLOCK
#define AUX_BAD_BLOCK 0   // 보조 팬 고장 (E27) 인 채: 0 막지 않음, 1 예약·원격만 거절 (E26 과 같음), 2 본체 시작도 막음. 인증 판정 대기 (12-31)
#endif
typedef struct { uint8_t region_ok, ae_run, ae_wet; uint32_t ae_t, ae_on, at_ms, prot_ms; uint8_t prot_bp, prot_p, d2_seen, clr_p; uint8_t at_st, at_was, at_bad; NtcMix mix; uint32_t wait_ms, off_ms; uint8_t wait_on, wait_long, pass, mix_last; uint32_t io_ms, chk_ms; uint8_t prev_lv, tst_fire_prev; uint8_t prev_ref; uint32_t ref_ms, ipm_ms; AuxMon ax, ipm; float shell_c; uint8_t trip_deny;   /* E39: 거절된 예약·원격 뒤의 시작 누름 버리기 */ HpMain m; RxStat rx; uint32_t rx_ms, blow_on_ms, blow_low_ms; uint32_t in_low_ms, refc_ms; uint8_t in_low, rx_any, blow_on, blow_low, blow_dead; uint16_t bad_frames; Press pr; uint32_t pr_ms; MoistLink ml; float moist_use; uint32_t ml_ms; uint8_t ml_hold; HpPower pw; uint8_t region, prev_start, prev_door;  FireSound fsnd; TimeLeft tl; Flip fl; uint32_t pw_t; uint8_t pw_prev, pw_seen, door_was; uint8_t tk, sb_prev; } App;   // pw_t: 화면이 켜진 때   // moist_use: 건조 제어에 넘긴 수분
#define MOIST_SETTLE_MS 200u   // 연결 시험 결과가 온 뒤 이 동안의 수분 값은 버림 (법률 12-26)
#define MOIST_HOLD_MAX  1500u  // 결과가 안 와도 이만큼 뒤에는 다시 읽음
//   // pr.save_req 가 1 이면 pr.saved 를 EEPROM 에. press_fault = E48 (자가 점검에서만 표시)
void app_init(App* a, uint8_t program);        // 전원 켤 때 (hp_log·safe_log 를 EEPROM 에서 읽은 뒤)
void app_set_nv(AppNv* nv);                    // anv_boot 한 것. 제품은 꼭 부를 것: 안 부르면 가열 금지로 남음
void app_press_saved(App* a, float kpa, uint8_t ok);   // app_init 바로 뒤, EEPROM 에 저장한 기압
void app_new_program(App* a, uint8_t program); // 코스 고를 때. 모터 고장 판정도 지움
uint16_t app_set_timed(App* a, uint16_t min);   // app_new_program 뒤 대기에서만. 반환 = 받아들인 분 (화면에 이 값을 보임)
uint8_t app_more_dry(App* a, uint8_t on);
void app_set_region(App* a, uint8_t region);   // 설계 12-26: 출고 지역 (RG_KR·EU·UK·NA). app_init 은 RG_KR
uint8_t app_product_build(void);   // 1 = 제품 빌드. 출하 시험에서 읽어 0 이면 불합격
void app_touch(App* a);   // 화면이 다이얼·버튼 조작을 받을 때마다 부를 것 (시작 버튼은 app_step 이 스스로 봄): 켤 때 5초 보이는 E27 을 바로 지움. 켜는 전원 버튼 자신은 빼고
void svc_r04_text(int16_t x10, char out[4]);   // r04 세 자리 (LCD_REQ 79줄): 253 = 25.3 °C, 085 = 8.5, -05 = -0.5, 못 읽으면 ---. 이때 ° 획과 쌍점은 끔 (다른 온도 항목은 1 °C 단위라 ° 켬)
void app_step(App* a, const AppIn* in, AppOut* out);
uint8_t app_code(const AppOut* o);   // 고객 화면에 낼 번호 (codes.h). 화면 쪽은 code_show 를 직접 부르지 말고 이것만 쓸 것. 0 = 없음
#endif
