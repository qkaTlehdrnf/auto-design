// 운전 중 더운 방 판단 (RUN_HOT_C, RUN_HOT_MS): 서늘한 방에서 헛켜짐. 방 센서 = 방 + 기계 열 (10분 뒤 heat K) + 오차 off + 앞 운전의 남은 열 res x exp(-분/40)
#include "hp_ctrl.c"   // 판단 s_run_hot 을 바로 봄 (보조 팬은 다른 까닭으로도 켜짐)
#include <stdio.h>
#include <string.h>
#include <math.h>
#include <unistd.h>
#include <sys/wait.h>
static int run1(int prg, float room, float heat, float off, float res, float* at) {
  static HpCtrl c; static HpIn in; static HpOut o; memset(&hp_log, 0, sizeof hp_log); memset(&o, 0, sizeof o); hp_init(&c, prg); int hit = 0; *at = -1; float ton = -1;
  for (uint32_t t = 1000; t < 90u * 60000u; t += 1000) { memset(&in, 0, sizeof in); in.t_ms = t; const float m = t / 60000.f; const float s = room + off + (m > 10 ? heat : heat * m / 10) + res * expf(-m / 40);
    in.t_amb = s; in.t_drum_in = 38; in.t_drum_out = 32; in.t_hs = 45; in.v_in = 230; in.fan_rpm = 2600; in.filter_in = 255; in.hp_switch_ok = 1; in.moist_pct = 40; in.door_closed = in.door2 = t >= 5000; in.start_pressed = t >= 10000 && t < 12000;
    in.t_cond = o.comp ? 46 : room + res; in.t_dis = o.comp ? 62 : room + res * 1.5f; hp_step(&c, &in, &o); if (s_run_hot && !hit) { hit = 1; *at = m; } }
  return hit; }
static int run(int prg, float room, float heat, float off, float res, float* at) { int fd[2]; if (pipe(fd)) return 9; fflush(stdout); if (!fork()) { float r[2]; r[0] = run1(prg, room, heat, off, res, &r[1]); _exit(write(fd[1], r, sizeof r) != sizeof r); } float r[2] = {9, 0}; if (read(fd[0], r, sizeof r) != sizeof r) r[0] = 9; wait(0); close(fd[0]); close(fd[1]); *at = r[1]; return (int)r[0]; }
int main(void) { int n = 0, bad = 0; float at;
  static const struct { float off, res; const char* nm; } C[] = {{0, 0, "센서 0, 식은 기계"}, {0, 15, "센서 0, 바로 이어 돌림 (15 K)"}, {1.2f, 3.3f, "센서 +1.2, 한 시간 쉼 (3.3 K)"}, {1.2f, 15, "센서 +1.2, 바로 이어 돌림"}};
  static const int LIM[] = {28, 25, 25, 23};   // 이 방까지는 안 켜져야 함. 공장 센서 합격선 +1.2, 앞 운전 열 15 K 는 가정
  for (int k = 0; k < 4; k++) { int first = 99; for (int room = 20; room <= 34; room++) for (int p = 0; p < 2; p++) if (run(p ? PRG_DELICATE : PRG_COTTON, (float)room, 2, C[k].off, C[k].res, &at) && room < first) first = room;
    n++; if (first <= LIM[k]) bad++; printf("%s %s: 팬이 켜지는 가장 서늘한 방 %d °C (%d 까지는 안 켜져야 함)\n", first <= LIM[k] ? "불합격" : "합격", C[k].nm, first, LIM[k]); }
  for (int b = 0; b < 2; b++) { const int h = run(PRG_DELICATE, 35, 2, b ? -2 : 0, 0, &at); n++; if (!h || at > 12) bad++; printf("%s 35 °C 방, 센서 %d K: %.0f분에 켜짐\n", h && at <= 12 ? "합격" : "불합격", b ? -2 : 0, at); }
  printf("더운 방 판단 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
