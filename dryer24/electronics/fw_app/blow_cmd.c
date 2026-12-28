#include "blow_cmd.h"
BlowCmd blow_cmd(float pct, float kpa, float t, float g) {
  if (!(t > -30.0f && t < 110.0f)) t = BLOW_T_DEF;        // NaN 포함
  if (!(kpa >= 60.0f && kpa <= 108.0f)) kpa = 101.3f;
  if (!(pct > 0.0f)) pct = 0.0f;
  if (pct > 100.0f) pct = 100.0f;
  if (!(g >= BLOW_G_LO && g <= BLOW_G_HI)) g = 1.0f;
  BlowCmd b = { BLOW_Q_SET * pct * 0.01f / g, kpa / 101.3f * 293.15f / (273.15f + t) }; return b;
}
