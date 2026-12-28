#include "svc_inputs.h"
uint8_t svi_next(uint8_t i) { return (uint8_t)((i + 1u) % SVI_N); }
void svi_text(uint8_t i, const AppIn* in, char o[3]) {
  static const char N[SVI_N + 1u] = "FLtAb";
  const uint8_t v[SVI_N] = { in->filter_in == 1, in->sump_hi == 1, in->tank_full == 1, in->door_a == 1, in->door_b == 1 };   // 날것 그대로: 고장 처리로 바꾼 값이 아님
  i %= SVI_N; o[0] = N[i]; o[1] = v[i] ? '1' : '0'; o[2] = 0;
}
