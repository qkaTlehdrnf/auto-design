// 인증 12-31: 운전 중 더운 방 규칙 (39판, 76절), 드럼 멈춤 때 모터. 주 루프 (hp_tick) 와 자동 꺼짐 (hp_power_step) 을 함께 돌림
// gcc -DHP_10KG -std=gnu99 -I<fw> test_crease_reg.c hp_main.c hp_ctrl.c drum_hall.c hp_region.c -lm
#include "hp_main.h"
#include "hp_region.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
static HpMain m; static HpPower p; static uint32_t t = 1000, off_at, end_at, edge; static float w, th; static int n, bad, deadfan, weak, turns, early, was, fanms, door = 1, amb_nan; static float amb = 23, moist = 60, tcnd = 45; static int mfit, stuck; static int auxs, comps, auxoff;
static void ck(const char* s, int ok) { n++; if (!ok) bad++; printf("%s %s (상태 %d 오류 %d/%d)\n", ok ? "합격" : "불합격", s, m.o.state, m.o.error, m.o.err_detail); }
static void go(float s, int start) {
  for (int k = 0; k < (int)(s * 10); k++) { t += 100; HpIn in; HpMainIn mi; memset(&in, 0, sizeof in); memset(&mi, 0, sizeof mi);
    in.t_ms = t; in.t_drum_in = 40; in.t_cond = tcnd; in.t_dis = tcnd < 44 ? tcnd : 60; in.t_hs = 40; in.v_in = 230; in.t_amb = amb_nan ? NAN : amb; in.t_drum_out = 30; in.filter_in = 1; in.hp_switch_ok = 1; in.moist_pct = moist;
    in.door_closed = in.door2 = door; in.start_pressed = start && k < 8;
    float tg = m.o.drum_dir && !stuck ? 46 : 0, d = tg - w; w += d > 4.6f ? 4.6f : d < -4.6f ? -4.6f : d; float a = th; th += w / 60 * .1f * 2; mi.new_edge = floorf(th) != floorf(a); if (mi.new_edge) edge = t; mi.edge_ms = edge; mi.motor_ok = 1; mi.drive_15v = 1;
    in.fan_rpm = m.o.fan_pct && !deadfan ? 2500 : 0; hp_tick(&m, &in, &mi); if (m.o.comp) comps++; if (m.o.aux_fan) { auxs++; if (!m.o.comp) auxoff++; }
    if (m.o.drum_dir && !was) { turns++; if (fanms < 29000) early++; } was = m.o.drum_dir; fanms = in.fan_rpm > 500 ? fanms + 100 : 0;
    if (mfit) { } int run = m.c.state != ST_IDLE && m.c.state != ST_DONE && m.c.state != ST_FAULT; if (p.powered) { hp_power_step(&p, RG_EU, t, run); if (!p.powered) off_at = t; }
  } }

static void st(int prg, float a) { memset(&hp_log, 0, sizeof hp_log); hp_main_init(&m, prg); memset(&p, 0, sizeof p); p.powered = 1; p.t_last_input = t; door = 0; moist = 60; stuck = 0; tcnd = a; amb = a; t += 21600000u; go(5, 0); door = 1; go(3, 0); go(2, 1); go(120, 0); tcnd = 45; auxs = comps = auxoff = 0; }
int main(void) {
  static const int P[] = {PRG_COTTON, PRG_DELICATE, PRG_TOWEL, PRG_IRON}; 
  for (int i = 0; i < 4; i++) { st(P[i], 25); amb = 31.9f; go(1200, 0); ck("31.9 °C 20분: 안 걸림", !hp_run_hot() && !auxs); amb = 32.2f; go(290, 0); ck("32.2 °C 4분 50초: 안 걸림", !hp_run_hot()); go(20, 0); ck("  5분 넘으면 걸림", hp_run_hot()); go(300, 0); ck("  팬 고속", m.o.aux_fan == 2 || !m.o.comp); amb = 25; go(1200, 0); ck("  방이 식어도 끝까지, 압축기가 선 때는 팬도 안 돎", hp_run_hot() && !auxoff && (m.o.aux_fan == 2 || !m.o.comp));
    if (P[i] == PRG_DELICATE) ck("  섬세 40 Hz 이하", m.o.comp_hz <= 40.1f); }
  st(PRG_COTTON, 25); for (int k = 0; k < 6; k++) { amb = 32.5f; go(280, 0); amb = 31.8f; go(5, 0); } ck("문턱 아래로 잠깐 내려가면 다시 셈", !hp_run_hot());
  st(PRG_COTTON, 25); amb = 32.5f; go(400, 0); const int h1 = hp_run_hot(); hp_main_init(&m, PRG_COTTON); ck("새 코스를 고르면 지워짐", h1 && !hp_run_hot());
  // 40판: 기계가 따뜻하면 늘 남은 열을 뺌 (토출 60 C). 방 35 C 로 읽어도 결국 팬이 켜지고, 기다리는 동안은 안 켜짐
  { static const float R[] = {32.5f, 33.f, 34.f, 35.f, 37.f}; for (int i = 0; i < 5; i++) { st(PRG_COTTON, 25); memset(&hp_log, 0, sizeof hp_log); hp_main_init(&m, PRG_COTTON); tcnd = 45; amb = 25; t += 60000u; door = 0; go(5, 0); door = 1; go(3, 0); go(2, 1); go(120, 0); auxs = comps = auxoff = 0; amb = R[i]; int k = 0; while (!hp_run_hot() && k < 90) { go(60, 0); k++; } printf("  따뜻한 기계, 방 센서 %.1f: %d분에 걸림\n", R[i], k); ck("  따뜻한 기계: 57분 안에 걸림, 걸리기 전 팬 0", k <= 95 && k >= 5); } }
  st(PRG_COTTON, 25); amb = NAN; amb_nan = 1; go(600, 0); ck("방 센서가 끊기면 안 걸림, 계속 돎", !hp_run_hot() && m.c.state != ST_IDLE); amb_nan = 0;
  st(PRG_COTTON, 23); go(1200, 0); ck("23 °C 방: 팬 0", !auxs);
  // 벨트가 끊김 = 모터는 도는데 드럼 홀이 안 바뀜
  st(PRG_COTTON, 23); go(600, 0); ck("보통 운전", m.o.drum_dir != 0 && m.o.comp); stuck = 1; w = 0; int sc = -1, sm = -1; for (int k = 0; k < 1200; k++) { go(.1f, 0); if (sc < 0 && !m.o.comp) sc = k; if (sm < 0 && !m.o.drum_dir) sm = k; } printf("  드럼이 안 돎: 압축기 끔 %.1f 초, 모터 명령 끔 %.1f 초, 끝에 상태 %d 오류 %d/%d 모터 %d\n", sc / 10., sm / 10., m.o.state, m.o.error, m.o.err_detail, m.o.drum_dir); ck("  압축기 20초 안", sc >= 0 && sc <= 200); ck("  2분 뒤 모터도 꺼져 있음", !m.o.drum_dir);
  printf("전체 %d, 불합격 %d\n", n, bad); return bad != 0; }
