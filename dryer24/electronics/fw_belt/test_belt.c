// 모터·드럼 1차 모형으로 시험. 모형 값은 가정: 회전자 관성, 빈 회전 토크, 전류 오차
#include "belt_detect.h"
#include <stdio.h>
#include <math.h>
#define W(r) ((r)*0.104720f)
typedef struct { float Kt, Jr, Jd, Tid, Tb, off; } P;
static float run(P p, float t_break, float t_end, int *false_trip, int *kicks) { // 반환: 끊긴 뒤 감지까지 s, -1 = 못 찾음
  BeltDet b; belt_init(&b); float w = 0, integ = 0, cmd = 0, iq = 0; BeltOut o = {0,0}; *false_trip = 0; *kicks = 0; float pa = 0;
  for (long k = 0; k < (long)(t_end*1000); k++) {
    float t = k*0.001f; int belt = t < t_break; int ramp = cmd < 1449.f; if (ramp) cmd += 1.449f;
    float J = p.Jr + (belt ? p.Jd : 0), T = p.Tid + (belt ? p.Tb : 0);
    float kp = 0.02f, ki = 0.10f;
    for (int s = 0; s < 10; s++) { float e = W(cmd + o.add_rpm) - w; integ += ki*e*1e-4f; if (integ > .6f) integ = .6f; if (integ < -.6f) integ = -.6f;
      float q = kp*e + integ; if (q > .6f) q = .6f; if (q < -.6f) q = -.6f; iq = q; w += (p.Kt*q - (w > 0 ? T : 0))/J*1e-4f; if (w < 0) w = 0; }
    float rip = belt ? 0.3f*p.Tb/p.Kt*sinf(6.2832f*0.767f*t) : 0;       // 빨래 돌기 한 바퀴 맥동
    o = belt_step_1ms(&b, iq + rip + p.off, (uint8_t)(ramp && w > W(300)));
    if (o.add_rpm > 0 && pa == 0) (*kicks)++; pa = o.add_rpm;
    if (o.broken) { if (belt) { *false_trip = 1; return -1; } return t - (t_break > 0 ? t_break : 0); } }
  return -1; }
int main(void) {
  int bad = 0, n = 0, ft, kk, kmax = 0; float worst_run = 0, worst_start = 0;
  float Kt[] = {1.17f, 1.3f, 1.6f, 2.0f}, Jr[] = {4e-5f, 8e-5f}, Jd[] = {5.5e-4f, 8e-4f, 1.6e-3f}, Tid[] = {.002f, .008f}, Tb[] = {.030f, .037f, .080f, .16f}, off[] = {-.012f, 0, .012f};
  for (int a=0;a<4;a++) for (int c=0;c<2;c++) for (int d=0;d<3;d++) for (int e=0;e<2;e++) for (int f=0;f<4;f++) for (int g=0;g<3;g++) {
    P p = {Kt[a], Jr[c], Jd[d], Tid[e], Tb[f], off[g]};
    run(p, 1e9f, 200, &ft, &kk); n++; if (ft) { bad++; printf("잘못 멈춤 Kt%.2f Jr%.0e Jd%.1e Tid%.3f Tb%.3f off%.3f\n",p.Kt,p.Jr,p.Jd,p.Tid,p.Tb,p.off); } if (kk > kmax) kmax = kk;
    float s = run(p, 100, 200, &ft, &kk); n++; if (s < 0) { bad++; printf("운전 중 못 찾음 Kt%.2f Jr%.0e Jd%.1e Tid%.3f Tb%.3f off%.3f\n",p.Kt,p.Jr,p.Jd,p.Tid,p.Tb,p.off); } else if (s > worst_run) worst_run = s;
    s = run(p, -1, 100, &ft, &kk); n++; if (s < 0) { bad++; printf("기동 때 못 찾음 Kt%.2f Jr%.0e Tid%.3f off%.3f\n",p.Kt,p.Jr,p.Tid,p.off); } else if (s > worst_start) worst_start = s; }
  printf("사례 %d, 불합격 %d, 운전 중 감지 최악 %.1f s, 끊긴 채 기동 감지 최악 %.1f s, 정상 200초 동안 확인 가속 최다 %d번\n", n, bad, worst_run, worst_start, kmax);
  return bad != 0; }
