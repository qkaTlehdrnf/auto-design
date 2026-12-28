// 인증 12-27: 구김 방지 (fw_patch30). 주 루프 (hp_tick) 와 자동 꺼짐 (hp_power_step) 을 함께 돌림
// gcc -DHP_10KG -std=gnu99 -I<fw> test_crease_reg.c hp_main.c hp_ctrl.c drum_hall.c hp_region.c -lm
#include "hp_main.h"
#include "hp_region.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
static HpMain m; static HpPower p; static uint32_t t = 1000, off_at, end_at, edge; static float w, th; static int n, bad, deadfan, weak, turns, early, was, fanms, door = 1, amb_nan; static float amb = 23, moist = 60;
static void ck(const char* s, int ok) { n++; if (!ok) bad++; printf("%s %s (상태 %d 오류 %d/%d)\n", ok ? "합격" : "불합격", s, m.o.state, m.o.error, m.o.err_detail); }
static void go(float s, int start) {
  for (int k = 0; k < (int)(s * 10); k++) { t += 100; HpIn in; HpMainIn mi; memset(&in, 0, sizeof in); memset(&mi, 0, sizeof mi);
    in.t_ms = t; in.t_drum_in = 40; in.t_cond = 45; in.t_dis = 60; in.t_hs = 40; in.v_in = 230; in.t_amb = amb_nan ? NAN : amb; in.t_drum_out = 30; in.filter_in = 1; in.hp_switch_ok = 1; in.moist_pct = moist;
    in.door_closed = in.door2 = door; in.start_pressed = start && k < 8;
    float tg = m.o.drum_dir ? 46 : 0, d = tg - w; w += d > 4.6f ? 4.6f : d < -4.6f ? -4.6f : d; float a = th; th += w / 60 * .1f * 2; mi.new_edge = floorf(th) != floorf(a); if (mi.new_edge) edge = t; mi.edge_ms = edge; mi.motor_ok = 1; mi.drive_15v = 1;
    in.fan_rpm = m.o.fan_pct && !deadfan ? 2500 : 0; hp_tick(&m, &in, &mi);
    if (m.o.drum_dir && !was) { turns++; if (fanms < 29000) early++; } was = m.o.drum_dir; fanms = in.fan_rpm > 500 ? fanms + 100 : 0;
    int run = m.c.state != ST_IDLE && m.c.state != ST_DONE && m.c.state != ST_FAULT; if (p.powered) { hp_power_step(&p, RG_EU, t, run); if (!p.powered) off_at = t; }
  } }
static void dry(int cr) { memset(&hp_log, 0, sizeof hp_log); hp_main_init(&m, PRG_COTTON); hp_crease(cr); memset(&p, 0, sizeof p); p.powered = 1; p.t_last_input = t; off_at = 0; deadfan = 0; door = 0; moist = 60; go(5, 0); door = 1; go(3, 0); go(2, 1); go(1800, 0); moist = 0; for (int k = 0; k < 6000 && m.o.state != ST_DONE && m.o.state != ST_CREASE && m.o.state != ST_FAULT; k++) go(1, 0); end_at = t; turns = early = 0; }
int main(void) {
  dry(0); go(1000, 0); ck("설정 꺼짐: 끝나고 15분에 꺼짐", off_at && off_at - end_at <= 901000u && off_at - end_at >= 895000u);
  dry(1); ck("구김 방지로 들어감", m.o.state == ST_CREASE); go(7190, 0); ck("  2시간 동안 전원 유지", !off_at && m.o.state == ST_CREASE); go(20, 0); end_at = t - 10000; ck("  끝남, 주 루프에서도 15번·송풍 먼저·홀 거짓 고장 없음", m.o.state == ST_DONE && turns == 15 && !early && !m.o.error); go(920, 0); ck("  끝난 뒤 15분 안에 꺼짐", off_at && off_at - end_at <= 911000u);
  dry(1); go(400, 0); door = 0; go(1, 0); end_at = t; ck("문을 열면 끝", m.o.state == ST_DONE); door = 1; go(920, 0); ck("  문으로 중단한 뒤 15분 안에 꺼짐", off_at && off_at - end_at <= 901500u);
  dry(1); go(200, 0); deadfan = 1; go(400, 0); ck("송풍기가 안 돌면 드럼도 안 돎", turns == 0 && !m.o.drum_dir && m.o.err_detail == ERRD_BLOWER);
  amb = 23; amb_nan = 1; dry(0); ck("실내 센서 고장으로 시작해도 운전은 끝까지", m.o.state == ST_DONE); amb_nan = 0;
  t += 7200000u; dry(0); { memset(&hp_log, 0, sizeof hp_log); hp_main_init(&m, PRG_COTTON); door = 0; moist = 60; go(5, 0); door = 1; go(3, 0); amb = 37; go(2, 1); go(60, 0); ck("60분 안 재시작, 방이 정말 37 C 로: H05 를 놓침 (알려진 한계), 압축기 회전", m.o.comp); printf("  안내 %d, %.1f Hz\n", m.o.warn_hot, m.o.comp_hz); amb = 42; go(120, 0); ck("  센서 42 C 면 H06 과 감속", m.o.warn_hot == 6 && m.o.comp_hz < 33); }
  for (int r = 0; r < 4; r++) for (int g = 0; g < 4; g++) { int e = hp_region_eco(r, g, 0), want = (r == RG_EU || r == RG_UK) && g == region_spec[r].default_program; if (e != want || hp_region_eco(r, g, 1)) { bad++; printf("eco 틀림 %d %d\n", r, g); } } n++;
  printf("전체 %d, 불합격 %d\n", n, bad); return bad != 0; }
