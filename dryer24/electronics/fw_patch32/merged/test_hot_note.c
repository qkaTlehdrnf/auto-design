// 32판: "방이 더워 덜 말랐음" 안내가 자동 꺼짐과 정전 뒤에도 남고, 켜진 화면에서 문·버튼으로만 지워짐 (QA·인증 12-27). 앱 전체로 봄
#include "rl78_app.h"
#include "codes.h"
#include "ntc_conv.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
static int n, bad; static void ck(const char* s, int ok) { n++; if (!ok) bad++; printf("%s %s\n", ok ? "합격" : "불합격", s); }
static float inv(float T) { float lo = 0.011f, hi = 0.969f; for (int i = 0; i < 40; i++) { float m = (lo + hi) / 2; if (ntc_c(m) > T) lo = m; else hi = m; } return (lo + hi) / 2; }
static App a; static AppIn in; static AppOut o; static uint32_t t = 1000; static uint8_t D = 1, st;
static void go(float s) { for (int k = 0; k < s * 20; k++) { t += 50; memset(&in, 0, sizeof in); in.t_ms = t; in.door_a = in.door_b = D; in.start_btn = st; in.hp_switch_ok = 1; in.filter_in = 255; in.r_drum_in = in.r_fire = in.r_drum_out = in.r_cond = in.r_amb = inv(25); in.moist_pct = 40; app_step(&a, &in, &o); } }
static int shown(void) { return o.powered && o.hot_end == 2 && !o.left.show && (app_code(&o) == C_VENT); }
int main(void) {
  memset(&hp_log, 0, sizeof hp_log); hp_log.hot_note = (uint8_t)(2u | (6u << 4)); app_init(&a, PRG_COTTON); app_set_region(&a, RG_EU); go(5); printf("  켜짐 %d, 끝 %d, 코드 %u\n", o.powered, o.hot_end, app_code(&o)); ck("정전 뒤 켜면 H06, 0:00 은 숨김", shown());
  go(16 * 60); ck("15분 뒤 저절로 꺼짐, 기록은 남음", !o.powered && hp_log.hot_note); D = 0; go(1); ck("  꺼진 채 문을 열면 켜지며 한 번 더 보임", shown()); go(5); ck("  5초 뒤에도 보임", shown());
  D = 1; go(5); ck("  닫아도 보임", shown()); D = 0; go(1); ck("  켜진 화면에서 문을 열면 사라짐", !o.hot_end && !hp_log.hot_note && app_code(&o) != C_VENT); D = 1; go(3);
  hp_log.hot_note = (uint8_t)(2u | (6u << 4)); go(16 * 60); ck("다시: 꺼짐", !o.powered); hp_power_input(&a.pw, t); app_new_program(&a, PRG_COTTON); go(3); ck("  켤 때 기본 코스를 고르는 것으로는 안 지움", shown()); app_new_program(&a, PRG_SHIRT); go(1); ck("  다이얼을 돌리면 사라짐", !o.hot_end && !hp_log.hot_note);
  printf("덜 말랐음 안내 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
