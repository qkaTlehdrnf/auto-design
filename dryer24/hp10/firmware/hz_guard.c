#include "hz_guard.h"
#include <math.h>
float hz_guard_1ms(HzGuard* g, float cmd, float est) {
  if (!(cmd > 0.0f)) { g->sum = 0; g->ms = 0; g->over_s = 0; g->limited = 0; g->mean = 0; g->peak = 0; return 0.0f; }
  g->sum += isfinite(est) ? est : 0.0f;   // 추정 고장은 comp_guard 가 봄
  if (++g->ms >= 1000u) {
    g->mean = g->sum / 1000.0f; g->sum = 0; g->ms = 0; if (g->mean > g->peak) g->peak = g->mean;
    if (g->mean > HG_MAX_HZ) { if (g->over_s < 255u) g->over_s++; } else g->over_s = 0;
    if (g->over_s >= HG_HOLD_S && !g->limited) { g->limited = 1; if (g->trips < 65535u) g->trips++; }
  }
  return g->limited && cmd > HG_SAFE_HZ ? HG_SAFE_HZ : cmd;
}
