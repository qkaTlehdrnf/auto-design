// E54 판정 (전장 12-27): 세 자리에 세 값의 센서를 꽂는 27 가지 모두, 온도와 공차 끝
#include "ntc_mix.h"
#include "ntc_plant.h"
#include <stdio.h>
static int n, bad; static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격 %s\n", s); } }
int main(void) {
  static const float R[] = {NTC_AIR_OHM, NTC_OUT_OHM, NTC_WIND_OHM}, B[] = {NTC_AIR_B, NTC_OUT_B, NTC_WIND_B}, U[] = {RUP_AIR_OHM, RUP_OUT_OHM, RUP_WIND_OHM}, BT[] = {.0075f, .005f, .015f};
  long miss = 0, wcode = 0, falsep = 0, tot = 0, okn = 0;
  for (int T = -25; T <= 60; T += 5) for (int c = 0; c < 27; c++) { const int p[3] = {c % 3, c / 3 % 3, c / 9}; int nb = 0, first = 0; for (int s = 2; s >= 0; s--) if (p[s] != s) { nb++; first = s; }
    for (int m = 0; m < 128; m++) for (int off = -2; off <= 2; off += 2) for (int ex = 0; ex <= 30; ex += 10) { float r[3], t[3], ref[5] = {(float)T, T + 1.f, T - 1.f, T + .5f, NAN};
      for (int s = 0; s < 3; s++) { const int k = p[s]; const float Tr = T + off * .5f + (s == NS_WIND ? ex : 0) + 273.15f; const float x = R[k] * (m >> s & 1 ? 1.01f : .99f) * expf(B[k] * (m >> (3 + s) & 1 ? 1 + BT[k] : 1 - BT[k]) * (1 / Tr - 1 / 298.15f)), u = U[s] * (m >> 6 ? 1.01f : .99f); r[s] = x / (x + u); }
      const int j = ntc_mix_judge(r, ref, 5, t, 0); tot++;
      if (ex && p[2] != 2) continue;   // 권선이 데워진 채 권선 자리에 다른 값: 아래에서 따로
      if (!nb) { okn += j == 1; falsep += j != 1; if (j != 1 && falsep < 4) printf("맞게 꽂음 %d C j %d t %.0f %.0f %.0f ex %d\n", T, j, t[0], t[1], t[2], ex); } else { if (j < 2) { miss++; if (miss < 6) printf("놓침 %d C %d%d%d j %d t %.0f %.0f %.0f\n", T, p[0], p[1], p[2], j, t[0], t[1], t[2]); } else if (j - 2 != (nb > 1 ? NM_MULTI : NM_IN + first)) wcode++; } } }
  printf("모두 %ld, 맞게 꽂은 것을 막음 %ld, 놓침 %ld, 까닭 틀림 %ld\n", tot, falsep, miss, wcode);
  ck("맞게 꽂으면 절대 안 막음 (-25~60 °C, 공차 끝, 권선 +30 K 까지)", !falsep && okn); ck("바꿔 꽂거나 다른 값: 하나도 안 놓침", !miss); ck("까닭 c01~c04", !wcode);
  { float r[3], t[3]; for (int s = 0; s < 3; s++) r[s] = pl_seat(s, 25); float a[5] = {25, 28.5f, 32, 25, 40}, b[5] = {25, 25, NAN, NAN, NAN}; ck("서로 3 K 안인 센서가 셋이 안 됨: 판정 안 함", !ntc_mix_judge(r, a, 5, t, 0)); ck("견줄 센서가 둘뿐: 판정 안 함", !ntc_mix_judge(r, b, 5, t, 0));
    { int e = 0; uint8_t od; for (int k = 0; k < 5; k++) for (int d = -30; d <= 60; d += 5) if (d) { float v[5] = {25, 25.5f, 24.5f, 25, 25}; v[k] += d; e += ntc_mix_judge(r, v, 5, t, &od) != 1 || (od & 31u) != 1u << k || !(od & NM_IO_OK); } ck("기준 센서 하나가 -30~+60 K 틀어져도 확인되고 그 센서를 알림", !e); }
    { uint8_t od; float v[5] = {25.5f, 24, 25, 70, 68}; ck("압축기만 70 도: 확인됨, 토출·몸통을 뺌", ntc_mix_judge(r, v, 5, t, &od) == 1 && (od & 31u) == 24); float h[5] = {55, 25, 30, 55, 55}; ck("뜨거운 쪽 셋만 고름 (실내·화재 없음): 판정 안 함", ntc_mix_judge(r, h, 5, t, 0) == 0); }
    float u[5] = {25, 25, 25, 25, 25}; r[1] = 1.f; ck("끊긴 센서: E54 아님 (E11)", ntc_mix_judge(r, u, 5, t, 0) == 0); r[1] = 0.f; ck("단락: E54 아님", ntc_mix_judge(r, u, 5, t, 0) == 0); r[1] = pl_seat(1, 25);
    int hit = 0; for (int st = 30; st <= 140; st += 2) for (int tc = 15; tc <= 60; tc += 15) { NtcMix m = {0}; for (int k = 0; k < 7200; k++) { r[2] = pl_seat(2, 25 + (st - 25) * expf(-k / 60.f / tc)); ntc_mix_step(&m, k * 1000u, 1, r, u, 5); hit += m.code != 0; } } ck("막 멈춘 뜨거운 모터 (30~140 °C, 식는 시간 15~60분): E54 로 잘못 보지 않음", !hit);
    { NtcMix m = {0}; pm[2] = NS_IN; r[2] = pl_seat(2, 25); int k = 0; for (; k < 1000 && !m.code; k++) ntc_mix_step(&m, k * 1000u, 1, r, u, 5); ck("권선 자리에 10 kohm: 10분 뒤 c03", m.code == NM_WIND && k >= 600 && k < 605); pm[2] = NS_WIND; } r[2] = pl_seat(2, 25); r[1] = pl_seat(1, 90); ck("출구 센서만 90 도: E54 아님", ntc_mix_judge(r, u, 5, t, 0) < 2); }
  { NtcMix m = {0}; float r[3], u[5] = {25, 25, 25, 25, 25}; pm[0] = 1; pm[1] = 0; for (int s = 0; s < 3; s++) r[s] = pl_seat(s, 25); uint32_t t = 0xFFFFFC00u; int first = -1; for (int i = 0; i < 100; i++, t += 50) { ntc_mix_step(&m, t, 1, r, u, 5); if (m.code && first < 0) first = i * 50; } ck("2초 이어지면 c04 (시계 넘침 포함)", m.code == NM_MULTI && first >= 2000 && first <= 2050);
    pm[0] = 0; pm[1] = 1; for (int s = 0; s < 3; s++) r[s] = pl_seat(s, 25); int ok = 0; for (int i = 0; i < 50; i++, t += 50) ok |= ntc_mix_step(&m, t, 1, r, u, 5); ck("맞게 꽂으면 저절로 풀림", ok && !m.code); }
  printf("센서 바꿔 꽂힘 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
