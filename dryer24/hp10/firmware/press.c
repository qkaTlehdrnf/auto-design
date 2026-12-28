#include "press.h"
#include <string.h>
#include <math.h>
static uint8_t in_range(float k) { return k >= PR_MIN_KPA && k <= PR_MAX_KPA; }   // NaN 은 거짓
void press_init(Press* p, float s, uint8_t ok) { memset(p, 0, sizeof *p); p->saved_ok = ok && in_range(s); p->saved = p->saved_ok ? s : PR_SEA_KPA; }
void press_step_1s(Press* p, uint8_t ack, int32_t raw, float k) {
  const uint8_t ok = ack && in_range(k);
  if (ok && p->any && raw == p->raw) { if (p->same_s < 60000u) p->same_s++; } else if (ok) p->same_s = 0;
  if (ok) { p->bad_s = 0; p->raw = raw; p->any = 1; if (p->good_s < 60000u) p->good_s++; } else { p->good_s = 0; if (p->bad_s < 60000u) p->bad_s++; }
  if (p->bad_s >= PR_BAD_S || p->same_s >= PR_FROZEN_S) p->fault = 1;
  else if (ok && p->same_s == 0 && p->good_s >= 10u) p->fault = 0;
  if (!ok || p->fault) return;
  p->kpa = k;
  if (!p->done && p->good_s >= 10u) { p->done = 1; if (!p->saved_ok || fabsf(k - p->saved) >= PR_SAVE_KPA) { p->saved = k; p->saved_ok = 1; p->save_req = 1; } }
}
float press_use(const Press* p) { return !p->fault && p->kpa > 0.0f ? p->kpa : p->saved; }
uint8_t press_filter_ok(const Press* p) { return (!p->fault && p->kpa > 0.0f) || p->saved_ok; }
