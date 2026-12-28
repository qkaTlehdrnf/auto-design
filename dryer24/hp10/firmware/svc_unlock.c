#include "svc_unlock.h"
#include <math.h>
#include <string.h>
void ul_init(SvcUnlock* u) { memset(u, 0, sizeof *u); u->start_was = 1; }
static int cool(float x) { return !isnan(x) && x > -40.0f && x < UL_COOL_C; }
uint8_t ul_step(SvcUnlock* u, uint32_t t, const UlIn* in, uint8_t* tst) {
  *tst = 0;
  const uint8_t edge = in->start_btn && !u->start_was; u->start_was = in->start_btn ? 1 : 0;
  if (!in->level_open || !in->door_open || !cool(in->t_out) || !cool(in->t_fire)) { const uint8_t sw = u->start_was; ul_init(u); u->start_was = sw; return u->st; }
  if ((in->why == 0 || in->why == 7) && !in->det_ok) { const uint8_t sw = u->start_was; ul_init(u); u->start_was = sw; return UL_NEED_DET; }   // 답 전에 누른 것은 세지 않음
  if (u->st == UL_OK || u->st == UL_FAIL) { u->st = UL_IDLE; u->up_seen = 0; }   // 다시 하려면 자석을 떼었다가 처음부터
  if (!in->hall) { u->up_seen = 1; if (u->st == UL_HOLD) u->st = UL_IDLE; }
  switch (u->st) {
    case UL_IDLE: if (in->hall && u->up_seen) { u->st = UL_HOLD; u->t0 = t; } break;
    case UL_HOLD: if (t - u->t0 >= UL_HOLD_MS) { u->st = UL_WAIT_START; u->t0 = t; } break;
    case UL_WAIT_START:
      if (t - u->t0 >= UL_START_MS) { u->st = UL_IDLE; u->up_seen = 0; }
      else if (edge) { if (in->cmp_fire) u->st = UL_FAIL; else { u->st = UL_TEST_ON; u->t0 = t; *tst = 1; } } break;   // 시험 전부터 넘어가 있으면 고장이거나 뜨거움
    case UL_TEST_ON: *tst = 1; if (in->cmp_fire) { u->st = UL_TEST_OFF; u->t0 = t; *tst = 0; } else if (t - u->t0 >= UL_TEST_MS) { u->st = UL_FAIL; *tst = 0; } break;
    case UL_TEST_OFF: if (!in->cmp_fire) u->st = UL_OK; else if (t - u->t0 >= UL_TEST_MS) u->st = UL_FAIL; break;
    default: ul_init(u);
  }
  return u->st;
}
