// 조작 버튼 규칙 (디자인·서비스·마케팅 12-27). 조작 기판에서 20 ms 이하마다. 시작 버튼은 여기 없음 (주 기판에 바로 들어가는 안전 입력)
// 짧은 누름은 손을 뗄 때, 2초 누름은 그 버튼 하나만 눌렸을 때. 두 개가 겹치면 모두 떨어질 때까지 아무 일도 안 함 (서비스 조합 5초만 셈)
#ifndef PANEL_KEYS_H
#define PANEL_KEYS_H
#include <stdint.h>
enum { K_SCHED = 1, K_DRY = 2, K_LOCK = 4, K_POWER = 8 };
enum { KE_SCHED = 1, KE_DRY = 2, KE_LOCK = 4, KE_POWER = 8, KE_QUIET = 16, KE_CREASE = 32, KE_SVC_IN = 64, KE_SVC_OUT = 128, KE_HOSE = 256 };   // KE_HOSE: "건조 정도" + "예약" 5초, 문 닫힘. 조작 기판은 지금 맞춤의 반대 값을 PC_HOSE 로 보냄 (받아들여지지 않으면 아무 표시 없음)
// 저소음 (예약 2초) 은 시제품 소음 판정까지 꺼 둠 (마케팅·디자인 12-27). 켤 때는 이 값만 1. 0 이면 예약은 오래 눌러도 보통 예약
#ifndef FEATURE_QUIET
#define FEATURE_QUIET 0
#endif
#define PK_BOUNCE_MS 40u
#define PK_LONG_MS   2000u
#define PK_COMBO_MS  5000u
#define PK_BOOT_MS   120000u     // 전원을 켠 뒤 이 안에 조합을 눌러야 함
#define PK_SVC_IDLE  1800000u    // 서비스 모드에서 입력이 없으면 나감
typedef struct { uint32_t t_boot, t_raw, t_down, t_combo, t_idle, t_hose; uint8_t hose_done, raw, key, sole, used, armed, boot, svc; } PanelKeys;
void pk_init(PanelKeys* p, uint32_t t);
// raw: 눌린 버튼 비트, locked: 버튼 잠금 켜짐, door_open: 문이 열림, busy: 서비스 단계가 진행 중 (송풍 확인 등). 반환: KE_* (잠금은 전원과 잠금 버튼만 통과)
uint16_t pk_step(PanelKeys* p, uint32_t t, uint8_t raw, uint8_t locked, uint8_t door_open, uint8_t busy);
#endif
