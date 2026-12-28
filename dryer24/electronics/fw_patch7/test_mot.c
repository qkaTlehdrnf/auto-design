// 드럼·송풍기 고장 때 가열이 꺼지는지 (전장 2026-12-26).
#include "hp_ctrl.h"
#include "codes.h"
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <sys/wait.h>
static int one(int code, uint32_t tf, int door_at_fault) {
  HpCtrl c; HpIn in; HpOut o; memset(&hp_log,0,sizeof hp_log); memset(&o,0,sizeof o); hp_init(&c, PRG_COTTON);
  int bad = 0; uint32_t t_off = 0; int ran = 0;
  for (uint32_t t = 0; t < 7200000u; t += 100) {
    memset(&in,0,sizeof in); in.t_ms = t; in.t_drum_in = 55; in.t_cond = 50; in.t_dis = 60; in.t_hs = 50; in.v_in = 230; in.t_amb = 23;
    in.t_drum_out = (o.error && t > tf + 900000u) ? 30 : 45; in.fan_rpm = 2800; in.filter_in = 255; in.hp_switch_ok = 1; in.moist_pct = 40;
    in.door_closed = in.door2 = t >= 5000 && !(door_at_fault && t >= tf && t < tf + 60000u); in.start_pressed = t >= 10000 && t < 12000;
    if (t >= tf) in.mot_fault = (uint8_t)code;
    if (t < tf) ran |= o.comp;
    hp_step(&c, &in, &o);
    if (t >= tf && code) {
      if (o.comp) { bad |= 1; } else if (!t_off) t_off = t;
      if (o.drum_dir && code != 25) bad |= 2;
      if (code == 25 && (o.drum_dir || o.fan_pct)) bad |= 4;
      if (!door_at_fault && (o.error != 1 || o.err_detail != code)) bad |= 8;
      if (!door_at_fault && code != 25 && t == tf + 60000u && o.fan_pct == 0) bad |= 16;       // 식힘 송풍은 살아 있어야 함
      if (!door_at_fault && code_show(o.error, o.err_detail, o.state == ST_FAULT, 0, 0, 0, 0, 0, 0, 0) != code) bad |= 32;
      if (door_at_fault && t == tf + 30000u && (o.fan_pct || o.drum_dir)) bad |= 64;
    } else if (!code && (o.error)) bad |= 128; }
  if (!ran) bad |= 256;                       // 고장 전에 압축기가 돈 적이 있어야 시험이 뜻이 있음
  if (code && !door_at_fault && c.state != ST_FAULT) bad |= 512;
  printf("%s 고장 %d 문 %d 시각 %u s: %s (%d)\n", bad ? "불합격" : "합격", code, door_at_fault, tf/1000, bad ? "아니오" : "가열 끔", bad); return bad != 0; }
int main(void) { int bad = 0, st; int C[] = {0,22,23,24,25}; uint32_t T[] = {600000u, 3000000u};
  for (int i = 0; i < 5; i++) for (int j = 0; j < 2; j++) for (int d = 0; d < 2; d++) { fflush(stdout); int p = fork(); if (!p) { int r = one(C[i], T[j], d && C[i]); fflush(stdout); _exit(r); } waitpid(p,&st,0); bad += WEXITSTATUS(st) != 0; }
  printf("불합격 %d / 20\n", bad); return bad != 0; }
