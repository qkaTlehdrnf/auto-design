#include "rx_status.h"
#include <stdio.h>
#include <math.h>
#include <string.h>
static int bad, n; static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격 %s\n", s); } }
int main(void) { AxisCfg c = {0.11f, 0.5f, 200, 300}; AxisMon m, b; uint32_t r = 1;
  #define RUN(ms, cmd, est, emf, drv) for (int i = 0; i < (ms); i++) axis_mon_1ms(&m, &c, cmd, est, emf, drv)
  for (int k = 0; k < 2; k++) { float g = k ? -1.f : 1.f; memset(&m, 0, sizeof m);
    RUN(190, 1449*g, 1449*g, 159, 1); ck("200 ms 전에는 아직", !m.turning); RUN(20, 1449*g, 1449*g, 159, 1); ck("정상", m.turning && fabsf(m.rpm-1449) < 1);
    RUN(250, 1449*g, 1449*g, 5, 1); ck("짧은 튐 무시", m.turning); RUN(400, 1449*g, 1449*g, 5, 1); ck("묶였는데 추정기가 정상 속도라 함", !m.turning && m.rpm == 0);
    RUN(500, 1449*g, 1449*g, 159, 1); RUN(400, 1449*g, 100*g, 11, 1); ck("느림", !m.turning); RUN(500, 1449*g, -1449*g, 159, 1); ck("거꾸로 돎", !m.turning);
    RUN(500, 1449*g, 6000*g, 660, 1); ck("추정기 튐", !m.turning); RUN(500, 1449*g, NAN, 159, 1); ck("NaN 속도", !m.turning); RUN(500, 1449*g, 1449*g, 159, 1); RUN(400, 1449*g, 1449*g, NAN, 1); ck("NaN 역기전력", !m.turning);
    RUN(500, 1449*g, 1449*g, 159, 1); RUN(1, 1449*g, 1449*g, 159, 0); ck("구동 끄면 바로 0", !m.turning); RUN(500, 0, 0, 0, 1); ck("지령 0", !m.turning); }
  for (int k = 0; k < 9; k++) { float ke = .85f + .15f * (k % 3), em = .9f + .1f * (k / 3); memset(&m, 0, sizeof m); RUN(400, 1449, 1449, 159 * ke * em, 1); ck("Ke ±15 %, 측정 ±10 % 정상", m.turning); }
  uint8_t f[LINK_LEN], seq = 250; RxStat s; memset(&b, 0, sizeof b); b.turning = 1; b.rpm = 2800; memset(&m, 0, sizeof m); m.turning = 1;
  for (int i = 0; i < 10; i++) { rx_status_make(f, &seq, &m, &b, 230.4f, 15.1f, NAN, i ? NAN : 55.5f, 0); ck("묶음 풀림", link_unpack(f, &s) && s.flags == RXF_DRUM_TURN && fabsf(s.v_in-230.4f) < .11f && s.v15_comp == 0 && s.fan_rpm == 2800 && (i ? isnan(s.t_hs) : fabsf(s.t_hs-55.5f) < .11f) && s.seq == seq); }
  int miss = 0; for (int i = 0; i < 200000; i++) { uint8_t g[LINK_LEN]; memcpy(g, f, LINK_LEN); int e = 1 + i % 3; for (int j = 0; j < e; j++) { r = r * 1103515245u + 12345u; g[(r >> 16) % LINK_LEN] ^= (uint8_t)(1u << ((r >> 24) & 7u)); } if (memcmp(g, f, LINK_LEN) && link_unpack(g, &s)) miss++; } ck("1~3 비트 깨짐 20만 번 모두 거름", !miss);
  printf("RX26T 상태 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
