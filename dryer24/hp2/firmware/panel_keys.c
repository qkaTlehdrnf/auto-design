#include "panel_keys.h"
#include <string.h>
void pk_init(PanelKeys* p, uint32_t t) { memset(p, 0, sizeof *p); p->t_boot = p->t_raw = p->t_idle = t; p->boot = 1; }
uint16_t pk_step(PanelKeys* p, uint32_t t, uint8_t raw, uint8_t locked, uint8_t door_open, uint8_t busy) {
  uint16_t ev = 0;
  if (p->boot && t - p->t_boot >= PK_BOOT_MS) p->boot = 0;
  if (raw != p->raw) { p->raw = raw; p->t_raw = t; }
  const uint8_t was = p->key;
  if (t - p->t_raw >= PK_BOUNCE_MS) p->key = p->raw;
  if (!p->armed) { if (!p->key && t - p->t_boot >= PK_BOUNCE_MS && t - p->t_raw >= PK_BOUNCE_MS) p->armed = 1; return 0; }   // 켤 때부터 눌려 있던 (붙은·젖은) 버튼: 모두 떨어진 것을 한 번 본 뒤부터
  if (p->key != was) p->t_idle = t;
  if (p->key && !was) { p->sole = p->key; p->used = 0; p->t_down = t; }
  if (p->key & ~p->sole) { p->sole = 0; p->used = 1; }                     // 버튼이 더 눌림
  if (p->key && (p->key & (p->key - 1u))) { p->sole = 0; p->used = 1; }    // 처음부터 둘
  // 서비스 조합: 딱 두 버튼, 문 열림, 켠 뒤 2분 안에 누르기 시작. 버튼 잠금과 상관없음
  if (p->key == (K_DRY | K_LOCK) && door_open && !p->svc) {
    if (!p->t_combo) { if (p->boot) p->t_combo = t ? t : 1; }
    else if (t - p->t_combo >= PK_COMBO_MS) { p->svc = 1; p->t_combo = 0; p->boot = 0; ev |= KE_SVC_IN; }
  } else p->t_combo = 0;
  // 배수 호스 조합 (QA·디자인 12-27): 딱 두 버튼, 문 닫힘, 5초. 켠 뒤 시간 제한 없음. 버튼 잠금 중에는 안 됨. 한 번 되면 다 뗄 때까지 다시 안 됨
  if (p->key == (K_DRY | K_SCHED) && !door_open && !p->svc && !locked && !p->hose_done) {
    if (!p->t_hose) p->t_hose = t ? t : 1; else if (t - p->t_hose >= PK_COMBO_MS) { p->hose_done = 1; ev |= KE_HOSE; }
  } else p->t_hose = 0;
  if (!p->key) p->hose_done = 0;
  if (p->sole && !p->used && p->key == p->sole && t - p->t_down >= PK_LONG_MS && ((FEATURE_QUIET && p->sole == K_SCHED) || p->sole == K_DRY)) {
    p->used = 1; if (!locked && !p->svc) ev |= p->sole == K_SCHED ? KE_QUIET : KE_CREASE;
  }
  if (!p->key && was) {
    if (!p->used && p->sole && (!locked || p->sole == K_LOCK || p->sole == K_POWER)) ev |= p->sole;   // 짧은 누름 비트는 버튼 비트와 같음
    p->sole = 0;
  }
  if (p->svc) { if (busy) p->t_idle = t; if ((ev & KE_POWER) || t - p->t_idle >= PK_SVC_IDLE) { p->svc = 0; ev |= KE_SVC_OUT; } }
  return ev;
}
