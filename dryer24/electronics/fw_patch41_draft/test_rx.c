#include "rx_status.h"
#include "drum_ilim.h"
#include <stdio.h>
#include <math.h>
#include <string.h>
static int bad, n; static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격 %s\n", s); } }
int main(void) { AxisCfg c = DM_AXIS; AxisMon m, b; uint32_t r = 1;
  #define RUN(ms, cmd, est, emf, drv) for (int i = 0; i < (ms); i++) axis_mon_1ms(&m, &c, cmd, est, emf, drv)
  for (int k = 0; k < 2; k++) { float g = k ? -1.f : 1.f; memset(&m, 0, sizeof m);
    RUN(190, 1283*g, 1283*g, 93.3f, 1); ck("200 ms 전에는 아직", !m.turning); RUN(20, 1283*g, 1283*g, 93.3f, 1); ck("정상", m.turning && fabsf(m.rpm-1283) < 1);
    RUN(250, 1283*g, 1283*g, 5, 1); ck("짧은 튐 무시", m.turning); RUN(400, 1283*g, 1283*g, 5, 1); ck("묶였는데 추정기가 정상 속도라 함", !m.turning && m.rpm == 0);
    RUN(500, 1283*g, 1283*g, 93.3f, 1); RUN(400, 1283*g, 100*g, 7.3f, 1); ck("느림", !m.turning); RUN(500, 1283*g, -1283*g, 93.3f, 1); ck("거꾸로 돎", !m.turning);
    RUN(500, 1283*g, 6000*g, 436, 1); ck("추정기 튐", !m.turning); RUN(500, 1283*g, NAN, 93.3f, 1); ck("NaN 속도", !m.turning); RUN(500, 1283*g, 1283*g, 93.3f, 1); RUN(400, 1283*g, 1283*g, NAN, 1); ck("NaN 역기전력", !m.turning);
    RUN(500, 1283*g, 1283*g, 93.3f, 1); RUN(1, 1283*g, 1283*g, 93.3f, 0); ck("구동 끄면 바로 0", !m.turning); RUN(500, 0, 0, 0, 1); ck("지령 0", !m.turning); }
  for (int k = 0; k < 9; k++) { float ke = .85f + .15f * (k % 3), em = .9f + .1f * (k / 3); memset(&m, 0, sizeof m); RUN(400, 1283, 1283, 93.3f * ke * em, 1); ck("Ke ±15 %, 측정 ±10 % 정상", m.turning); }
  { const AxisCfg old = {0.11f, 0.5f, 200, 300}; memset(&m, 0, sizeof m); for (int i = 0; i < 400; i++) axis_mon_1ms(&m, &old, 1283, 1283, 93.3f * .88f, 1); ck("옛 모터 상수로 두면 약한 새 모터를 안 돈다고 함 (그래서 DM_KE 한곳에서만)", !m.turning); }
  uint8_t f[LINK_LEN], seq = 250; RxStat s; memset(&b, 0, sizeof b); b.turning = 1; b.rpm = 2800; memset(&m, 0, sizeof m); m.turning = 1;
  // 통신 묶음 시험: 모터 칩이 넣은 회전수가 주 칩에 그대로 와야 함 (rx_status.h: 0~6000 rpm, 1 rpm 단위). 2,800 은 송풍 상한 2,830 (해수면, 법률 71절·인증 250절) 아래의 아무 값이고, 상한 자체는 test_blow.c·test_filter.c 가 봄. 고지대는 3,350 까지라 아래에서 그 값과 한도 위도 봄
  for (int i = 0; i < 10; i++) { rx_status_make(f, &seq, &m, &b, 230.4f, 15.1f, NAN, i ? NAN : 55.5f, 0); ck("묶음 풀림", link_unpack(f, &s) && s.flags == RXF_DRUM_TURN && fabsf(s.v_in-230.4f) < .11f && s.v15_comp == 0 && s.fan_rpm == 2800 && (i ? isnan(s.t_hs) : fabsf(s.t_hs-55.5f) < .11f) && s.seq == seq); }
  { const float R[] = { 0, 1, 2830, 3350, 6000, 7000 }, W[] = { 0, 1, 2830, 3350, 6000, 6000 }; for (int i = 0; i < 6; i++) { b.rpm = R[i]; rx_status_make(f, &seq, &m, &b, 230.4f, 15.1f, NAN, 55.5f, 0); ck("회전수가 그대로 옴", link_unpack(f, &s) && s.fan_rpm == W[i]); } b.rpm = 2800; }
  int miss = 0; for (int i = 0; i < 200000; i++) { uint8_t g[LINK_LEN]; memcpy(g, f, LINK_LEN); int e = 1 + i % 3; for (int j = 0; j < e; j++) { r = r * 1103515245u + 12345u; g[(r >> 16) % LINK_LEN] ^= (uint8_t)(1u << ((r >> 24) & 7u)); } if (memcmp(g, f, LINK_LEN) && link_unpack(g, &s)) miss++; } ck("1~3 비트 깨짐 20만 번 모두 거름", !miss);
  { /* 회전자 잠김: 저절로 끊음 */ AxisStall z = {0}; AxisMon a2 = {0}; const AxisCfg c = {0.02f, 0.5f, 200, 300}; uint32_t on = 0, run = 0, mx = 0; uint8_t cut = 0;
#define SPIN(ms, cmd, w) for (uint32_t k = 0; k < (ms); k++) { axis_mon_1ms(&a2, &c, (cmd), (w), .02f * (w), !cut && (cmd) != 0); cut = axis_stall_1ms(&z, (cmd), a2.turning); if (!cut) { on++; if (++run > mx) mx = run; } else run = 0; }
    SPIN(600000, 2800.f, 0.f) ck("잠긴 회전자: 한 번에 4초 넘게 안 흘림", mx <= 4000); ck("  10분에 모두 12초 이하", on <= 12000); SPIN(100, 0.f, 0.f) on = 0; SPIN(60000, 2800.f, 0.f) ck("  지령을 껐다 켜면 다시 해 봄", on > 3000 && on <= 8000);
    for (int i = 0; i < 100; i++) { SPIN(50, 0.f, 0.f) SPIN(50, 2800.f, 0.f) } on = 0; for (int i = 0; i < 600; i++) { SPIN(50, 0.f, 0.f) SPIN(5000, 2800.f, 0.f) } ck("  지령을 자꾸 껐다 켜도 13 % 아래만 흘림", on < 600 * 5050 / 100 * 13); on = 0; for (int i = 0; i < 600; i++) { SPIN(50, 0.f, 0.f) SPIN(3900, 2800.f, 0.f) } ck("  3.9초씩 끊어 켜도 같음", on < 600 * 3950 / 100 * 13);
    memset(&z, 0, sizeof z); memset(&a2, 0, sizeof a2); cut = 0; on = 0; SPIN(3000, 2800.f, 700.f) SPIN(100000, 2800.f, 2800.f) ck("정상 기동 (3초 가속) 은 안 끊음", on == 103000); mx = run = 0; SPIN(20000, 2800.f, 0.f) ck("  돌다가 잠기면 4.4초 안에 끊음", mx <= 4400); on = 0; cut = axis_stall_1ms(&z, 0.0f/0.0f, 0); ck("  지령이 NaN 이면 끊음", cut); }
  printf("RX26T 상태 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
