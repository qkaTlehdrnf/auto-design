// 틈이 좁은 설치: 보조 응축기 바람이 흡입구로 되돌아와 실내 센서가 방보다 뜨거울 때의 안내 H05·H06 (인증 12-27)
#include "hp_ctrl.h"
#include <stdio.h>
#include <string.h>
static HpCtrl c; static HpIn in; static HpOut o; static uint32_t t = 1000; static int n, bad;
static float room, recirc, rise, tc, sens;   // rise: 되돌아온 바람 때문에 지금 오른 값 (시정수 2 분)
static void go(uint32_t sec, int door, int start) {
  for (uint32_t k = 0; k < sec * 2; k++) { t += 500; rise += ((o.aux_fan ? recirc : 0) - rise) * 0.5f / 120.0f; sens = room + rise;
    memset(&in, 0, sizeof in); in.t_ms = t; in.t_drum_in = 45; in.t_cond = tc; in.t_dis = 70; in.t_hs = 50; in.v_in = 230; in.t_amb = sens; in.t_drum_out = 40; in.fan_rpm = 2800; in.filter_in = 255; in.hp_switch_ok = 1; in.moist_pct = 40;
    in.door_closed = in.door2 = door; in.start_pressed = start && k < 4; hp_step(&c, &in, &o); } }
static void begin(void) { hp_init(&c, PRG_COTTON); go(5, 0, 0); go(5, 1, 0); go(10, 1, 1); }
static void ck(const char* s, int ok) { n++; if (!ok) bad++; printf("%s %s (방 %.0f, 센서 %.1f, 안내 %d, %.1f Hz, 보조 팬 %d)\n", ok ? "합격" : "불합격", s, room, sens, o.warn_hot, o.comp_hz, o.aux_fan); }
int main(void) {
  room = 26; recirc = 10; tc = 64; begin(); go(2400, 1, 0);
  ck("26 C 방, 되돌아온 바람 +10 K: H06 안 뜸", o.comp && sens > 35 && o.warn_hot == 0); ck("  감속과 보조 팬은 흡입 온도대로", o.comp_hz < 32.7f && o.aux_fan == 2);
  ck("  기록: 시작 26, 최고 35 넘음 (설치 틈 단서)", hp_log.amb_start < 27 && hp_log.amb_max > 35);
  recirc = 14; go(900, 1, 0); go(2, 0, 0); begin(); recirc = 10; ck("바로 다시 시작: H05 안 뜸", hp_log.amb_max > 35 && o.warn_hot == 0); go(60, 1, 0);
  room = 38; recirc = 0; tc = 50; go(5, 0, 0); go(900, 0, 0); begin(); ck("정말 38 C 방: H05", o.warn_hot == 5); go(1200, 1, 0); go(20, 0, 0); begin(); ck("  더운 날 바로 다시 시작: H05 그대로", o.warn_hot == 5);
  go(5, 0, 0); room = 33; go(900, 0, 0); begin(); go(600, 1, 0); ck("33 C 방: 안내 없음", o.warn_hot == 0);
  room = 37; go(120, 1, 0); ck("보조 팬이 꺼진 채 방이 37 C 로: H06", o.warn_hot == 6); go(600, 1, 0); go(20, 0, 0); begin(); ck("  바로 다시 시작: H05", o.warn_hot == 5);
  go(5, 0, 0); room = 26; recirc = 10; tc = 64; go(900, 0, 0); begin(); go(2400, 1, 0); go(5, 0, 0); go(900, 0, 0); begin(); ck("10 분 넘게 쉰 뒤: 안내 없음", o.warn_hot == 0 && sens < 28);
  go(2400, 1, 0); tc = 50; go(3600, 1, 0); printf("참고: 응축이 식은 뒤 1시간 %.1f Hz, 보조 팬 %d, 센서 %.1f\n", o.comp_hz, o.aux_fan, sens);
  printf("전체 %d, 불합격 %d\n", n, bad); return bad != 0; }
