// 시험용: 센서 저항 -> 자리의 전압 비율. pm[자리] = 꽂힌 센서 (바꿔 꽂힘 시험)
#pragma once
#include "sensor_const.h"
#include "ntc_mix.h"
#include <math.h>
static int pm[3] = {NS_IN, NS_OUT, NS_WIND};
static float pl_r(int k, float T) { static const float R[] = {NTC_AIR_OHM, NTC_OUT_OHM, NTC_WIND_OHM}, B[] = {NTC_AIR_B, NTC_OUT_B, NTC_WIND_B}; return R[k] * expf(B[k] * (1 / (T + 273.15f) - 1 / 298.15f)); }
static float pl_seat(int s, float T) { static const float U[] = {RUP_AIR_OHM, RUP_OUT_OHM, RUP_WIND_OHM}; const float x = pl_r(pm[s], T); return x / (x + U[s]); }
