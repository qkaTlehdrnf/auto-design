// 34판: 따뜻한 방 섬세의 보조 팬, 데우기 잠금 61.5 °C (성능·인증·법률 12-28)
#include "hp_ctrl.h"
#include <stdio.h>
#include <string.h>
#ifdef AMB_FAN_ONCE
#define AMB_FAN_ONCE_ AMB_FAN_ONCE
#else
#define AMB_FAN_ONCE_ 1
#endif
static HpCtrl c; static HpIn in; static HpOut o; static uint32_t t = 1000; static int n, bad;
static float room = 23, tc = 50, ti = 40;
static void go(float sec, int door, int start) {
  for (int k = 0; k < (int)(sec * 10); k++) { t += 100; memset(&in, 0, sizeof in); in.t_ms = t; in.t_drum_in = ti; in.t_cond = tc; in.t_dis = tc > 45 ? 70 : tc; in.t_hs = 50; in.v_in = 230; in.t_amb = room; in.t_drum_out = 36; in.fan_rpm = 2800; in.filter_in = 255; in.hp_switch_ok = 1; in.moist_pct = 40;
    in.door_closed = in.door2 = door; in.start_pressed = start && k < 10; hp_step(&c, &in, &o); } }
static void run(int prg, float sec) { tc = ti = room; go(7200, 0, 0); hp_init(&c, prg); go(5, 0, 0); go(5, 1, 0); go(1, 1, 1); float u = 0; while (u < sec && !o.comp) { go(1, 1, 0); u++; } tc = 50; ti = 40; if (sec > u) go(sec - u, 1, 0); }   // 40판: 응축기는 압축기가 켜진 뒤에 따뜻해짐 (2시간 쉰 기계가 따뜻하다고 읽히지 않게)
static void ck(const char* s, int ok) { n++; bad += !ok; printf("%s %s (%.1f Hz, 팬 %d, 상태 %d)\n", ok ? "합격" : "불합격", s, o.comp_hz, o.aux_fan, o.state); }
int main(void) {
  room = 29; run(PRG_DELICATE, 600); ck("섬세 29 °C 방: 보조 팬 안 켬", o.comp && !o.aux_fan);
  room = 31; run(PRG_DELICATE, 600); ck("섬세 31 °C 방: 압축기가 도는 동안 고속", o.comp && o.aux_fan == 2); go(5, 0, 0); ck("  문을 열면 끔", !o.comp && !o.aux_fan);
  room = 35; run(PRG_DELICATE, 600); ck("섬세 35 °C 방: 고속", o.comp && o.aux_fan == 2);
  room = 32; run(PRG_COTTON, 600); ck("기본 32 °C 방: 섬세와 같음", o.comp && o.aux_fan == 2);
  for (int p = 0; p < PRG_N; p++) { int e = 0; room = 30; run(p, 300); e += o.aux_fan != 0; room = 31; run(p, 300); e += o.aux_fan != 2; char s[160]; sprintf(s, "코스 %d: 30 °C 안 켬, 31 °C 켬 (법률: 코스와 무관)", p); ck(s, !e); }
  room = 28; run(PRG_COTTON, 300); room = 32; go(3600, 1, 0); ck("운전 중 센서 32 °C: 시작 때 정한 대로 안 켬", !AMB_FAN_ONCE_ || !o.aux_fan); room = 32.5f; go(240, 1, 0); int k0 = !AMB_FAN_ONCE_ || !o.aux_fan; go(70, 1, 0); ck("  32.5 °C 가 5분 이어지면 켬 (39판)", k0 && o.aux_fan == 2 && hp_run_hot()); room = 28; go(1200, 1, 0); ck("  다시 식어도 끝까지, 압축기가 서면 끔", o.aux_fan == 2 && (go(5, 0, 0), !o.aux_fan)); room = 28; run(PRG_COTTON, 300); room = 39; go(310, 1, 0); ck("  센서 39 °C (방 36): 켬", o.aux_fan == 2);
  room = 31; run(PRG_COTTON, 300); room = 29; go(600, 1, 0); ck("켜고 시작했으면 방이 29 °C 로 식어도 이번 운전은 그대로", !AMB_FAN_ONCE_ || o.aux_fan == 2);
  hp_log.last_aux_min = 7; room = 25; run(PRG_COTTON, 900); go(5, 0, 0); hp_init(&c, PRG_COTTON); go(1, 1, 0); ck("25 °C 방: 보조 팬 시간 기록 0", hp_log.last_aux_min == 0);
  room = 33; run(PRG_COTTON, 900); go(5, 0, 0); hp_init(&c, PRG_COTTON); go(1, 1, 0); printf("  33 °C 방 기록 %u 분\n", hp_log.last_aux_min); ck("33 °C 방: 기록이 남음", hp_log.last_aux_min >= 14 && hp_log.last_aux_min <= 16);
  room = 25; run(PRG_DELICATE, 600); ti = 44.5f; tc = 61; go(60, 1, 0); ck("섬세 25 °C 방: 입구나 응축이 뜨거워도 이 규칙으로는 안 켬", !o.aux_fan);
  // 섬세 40 Hz 상한 (37판)
  { ti = 30; room = 30; run(PRG_DELICATE, 300); ti = 30; go(1500, 1, 0); ck("섬세 30 °C 방: 45 Hz 까지", o.comp_hz > 44); room = 31; run(PRG_DELICATE, 300); ti = 30; float mx = 0; for (int k = 0; k < 40; k++) { if (k == 20) room = 28; go(60, 1, 0); if (o.comp_hz > mx) mx = o.comp_hz; } ck("섬세 31 °C 방: 40 Hz 까지, 도중에 28 °C 로 식어도 그대로", mx > 39 && mx < 41 && o.comp_hz > 39);
    room = 28; run(PRG_DELICATE, 300); ti = 30; room = 32; go(1500, 1, 0); ck("28 °C 로 시작했으면 도중에 32 °C 가 돼도 상한 없음", o.comp_hz > 44); room = 31; run(PRG_COTTON, 300); ti = 30; go(1500, 1, 0); ck("기본 코스 31 °C 방에는 안 씀", o.comp_hz > 44);
    room = 31; run(PRG_DELICATE, 60); go(5, 0, 0); room = 25; run(PRG_DELICATE, 300); ti = 30; go(1500, 1, 0); ck("앞 운전의 상한을 이어받지 않음", o.comp_hz > 44); }
  // 운전 중 더워짐 (39판): 5분 시계는 쉬는 동안에도 셈, 섬세만 40 Hz, 화면 1:45 는 안 바뀜
  { room = 29; run(PRG_DELICATE, 300); ti = 30; go(900, 1, 0); const float h0 = o.comp_hz; room = 34; go(120, 1, 0); ti = 47; go(30, 1, 0); const int off = !o.comp; go(160, 1, 0); const int hot = hp_run_hot(); ck("입구 한도로 쉬는 동안에도 시계를 셈, 팬은 압축기가 설 때 끔", h0 > 44 && off && hot && !o.comp && !o.aux_fan); ti = 30; float mx = 0; for (int k = 0; k < 40; k++) { if (k == 20) room = 29; go(60, 1, 0); if (o.comp_hz > mx) mx = o.comp_hz; } ck("  그 뒤 섬세는 40 Hz 까지, 팬 고속, 식어도 그대로", mx > 39 && mx < 41 && o.aux_fan == 2 && !hp_del_hot(&c) && hp_del_slow(&c)); go(5, 0, 0);
    room = 29; run(PRG_COTTON, 300); ti = 30; room = 34; go(1800, 1, 0); ck("  기본 코스는 팬만, 회전수는 그대로", o.aux_fan == 2 && o.comp_hz > 44); go(5, 0, 0); room = 29; run(PRG_DELICATE, 300); ti = 30; go(1500, 1, 0); ck("  다음 운전은 새로 판단", !o.aux_fan && o.comp_hz > 44); go(5, 0, 0); }
  // 화면 시작 값 (38판): 바람이 돈 뒤 압축기가 켜질 때 한 번 판단, 표시 전용
  { room = 30; run(PRG_DELICATE, 2); int k = hp_del_wait(&c) && !hp_del_hot(&c); go(60, 1, 0); k &= !hp_del_wait(&c) && !hp_del_hot(&c); room = 36; go(600, 1, 0); k &= !hp_del_hot(&c); ck("섬세 30 °C 방: 판단을 기다렸다가 그대로 1:30, 도중에 더워져도 그대로", k);
    room = 31; run(PRG_DELICATE, 2); k = hp_del_wait(&c) && !hp_del_hot(&c) && !o.comp; float w = 0; while (hp_del_wait(&c) && w < 400) { go(1, 1, 0); w++; } printf("  판단까지 %.0f초\n", w + 2); ck("  31 °C 방: 압축기가 켜질 때 1:45", k && o.comp && hp_del_hot(&c) == 105); go(600, 1, 0); room = 28; go(2400, 1, 0); ck("  도중에 식어도 그대로", hp_del_hot(&c) == 105 && o.comp_hz < 41); go(20, 0, 0); k = hp_del_hot(&c) == 105; go(2, 1, 0); go(1, 1, 1); go(200, 1, 0); ck("  문을 여닫아 이어 돌려도 다시 판단하지 않음", k && hp_del_hot(&c) == 105 && !hp_del_wait(&c)); go(5, 0, 0);
    room = 34; run(PRG_DELICATE, 1); room = 29; go(120, 1, 0); ck("  바람이 돌며 센서가 29 °C 로 내려가면 안 걸림", o.comp && !hp_del_hot(&c)); go(5, 0, 0);
    room = 31; run(PRG_COTTON, 60); ck("  다른 코스는 해당 없음", !hp_del_wait(&c) && !hp_del_hot(&c)); hp_init(&c, PRG_DELICATE); ck("  코스를 새로 고르면 지워짐", !hp_del_hot(&c)); }
  room = 23; run(PRG_COTTON, 540); ck("데우기 (45 Hz 를 넘음)", o.comp_hz > 46); tc = 61.7f; go(30, 1, 0); tc = 50; go(200, 1, 0); ck("기동 10분 안의 61.7 °C 30초: 안 잠금", o.comp_hz > 55);
  tc = 61.7f; go(3, 1, 0); tc = 50; go(200, 1, 0); ck("10분 뒤 61.7 °C 3초: 안 잠금 (한 번 튐)", o.comp_hz > 55);
  tc = 61.7f; go(5, 1, 0); { const int f = o.aux_fan; tc = 50; go(900, 1, 0); ck("10분 뒤 61.7 °C 5초: 끝까지 45 Hz, 팬은 안 켬", o.comp_hz > 44 && o.comp_hz < 46 && !f && !o.aux_fan); }
  run(PRG_COTTON, 700); tc = 61.3f; go(50, 1, 0); tc = 50; go(100, 1, 0); ck("61.3 °C 50초: 안 잠금", o.comp_hz > 55); tc = 61.0f; go(65, 1, 0); tc = 50; go(100, 1, 0); ck("60 °C 넘게 60초: 전처럼 잠금", o.comp_hz < 46);
  printf("34판 %d, 불합격 %d\n", n, bad); return bad != 0; }
