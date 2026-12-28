// 홀 신호 -> drum_hall -> mot_fault -> hp_step 까지 이어서: 드럼이 멈추면 압축기가 꺼지는가 (전장 2026-12-26)
// RL78 주 루프가 해야 할 연결의 본보기: 100 ms 마다 drum_hall_step 을 먼저, 그 결과를 HpIn.mot_fault 에
#include "hp_ctrl.h"
#include "drum_hall.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
#include <unistd.h>
#include <sys/wait.h>
static int one(uint32_t tf, int jam, int door, float *lat) {
  HpCtrl c; HpIn in; HpOut o; DrumHall d; memset(&hp_log,0,sizeof hp_log); memset(&o,0,sizeof o); hp_init(&c, PRG_COTTON); drum_hall_init(&d);
  float w = 0, th = 0; uint32_t edge = 0; int ran = 0, off = 0; *lat = -1;
  for (uint32_t t = 0; t < 5400000u; t += 100) { memset(&in,0,sizeof in);
    in.t_ms = t; in.t_drum_in = 55; in.t_cond = 50; in.t_dis = 60; in.t_hs = 50; in.v_in = 230; in.t_amb = 23; in.t_drum_out = 40; in.fan_rpm = 2800; in.filter_in = 255; in.hp_switch_ok = 1; in.moist_pct = 40;
    int dopen = door && t >= 1200000u && t < 1260000u; in.door_closed = in.door2 = t >= 5000 && !dopen; in.start_pressed = (t >= 10000 && t < 12000) || (door && t >= 1270000u && t < 1272000u);
    int stop = tf && t >= tf; uint8_t dir = in.door_closed ? o.drum_dir : 0; float tg = dir && !stop ? 46.f : 0.f; w += tg - w > 4.6f ? 4.6f : tg - w < -4.6f ? -4.6f : tg - w;
    float a = th; th += w / 60.f * .1f * 2.f; uint8_t ne = floorf(th) != floorf(a); if (ne) edge = t;
    in.mot_fault = drum_hall_step(&d, t, dir, 46.f, ne, edge, (uint8_t)!(stop && jam));
    hp_step(&c, &in, &o);
    if (!stop) { ran |= o.comp; if (o.error) return 1; }                      // 정상인데 멈춤
    else if (!o.comp && !off) { off = 1; *lat = (t - tf) / 1000.f; }
    else if (off && o.comp) return 2;                                          // 다시 켜짐
    if (stop && off && t == tf + 60000u && !o.fan_pct) return 3; }             // 식힘 송풍 없음
  if (!ran) return 4; if (tf && !off) return 5; if (tf && o.err_detail != (jam ? 23 : 22)) return 6; return 0; }
int main(void) { int n = 0, bad = 0; float worst = 0;
  for (int door = 0; door < 2; door++) for (int jam = 0; jam < 2; jam++) for (int k = -1; k < 30; k++) { int fd[2]; if (pipe(fd)) return 1; fflush(stdout);
    if (!fork()) { float l; int r = one(k < 0 ? 0 : 1800000u + (uint32_t)k * 9500u, jam, door, &l); if (write(fd[1], &l, sizeof l) != sizeof l) r = 9; _exit(r); }
    int st; float l = 0; if (read(fd[0], &l, sizeof l) != sizeof l) bad++; wait(&st); close(fd[0]); close(fd[1]); n++; if (WEXITSTATUS(st)) { bad++; printf("틀림 문%d 걸림%d k%d: %d\n", door, jam, k, WEXITSTATUS(st)); } if (l > worst) worst = l; }
  printf("이어서 시험 %d, 불합격 %d, 드럼 멈춤 -> 압축기 끔 최악 %.1f s\n", n, bad, worst); return bad != 0; }
