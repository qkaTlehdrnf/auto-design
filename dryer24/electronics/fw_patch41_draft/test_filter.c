#include "blow_cmd.h"
// 필터 판정 시험 (설계 12-26, QA 고정 기준안 + 법률 허용 범위). 운전을 처음부터 끝까지 이어 돌려 hp_log 가 운전 사이에 남는지까지 본다.
#include "hp_ctrl.h"
#include "codes.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
static int bad = 0, n = 0; static float g_run_rpm = 2800.f, g_rate = 0.2f; static float g_tdis = 60.f, g_m0 = 40.f; static int g_wf_any;
#define CHECK(c, ...) do { n++; if (!(c)) { bad++; printf("틀림: " __VA_ARGS__); printf("\n"); } } while (0)
typedef struct { int done, comp_any, comp_in60, drum_in60, blow_only, warn_filter, warn_sponge, lint_end, code_end; } R;
static R run(float cool_rpm, float still_rpm, int no_filter) {
  HpCtrl c; HpIn in; HpOut o; R r; memset(&r, 0, sizeof r); memset(&o, 0, sizeof o); hp_init(&c, PRG_COTTON);
  float moist = g_m0; g_wf_any = 0;
  for (uint32_t t = 0; t < 3u * 3600000u; t += 200) {
    memset(&in, 0, sizeof in);
    in.t_ms = t; in.t_drum_in = 55; in.t_cond = 50; in.t_dis = g_tdis; in.t_hs = 50; in.v_in = 230; in.t_amb = 23; in.t_drum_out = 40; in.filter_in = no_filter ? 0 : 1; in.hp_switch_ok = 1;
    in.door_closed = in.door2 = !(t >= 1000 && t < 3000); in.start_pressed = t >= 5000 && t < 6000;
    if (o.comp) moist -= g_rate * 0.2f; if (moist < -1.f) moist = -1.f; in.moist_pct = moist;
    in.fan_rpm = !o.fan_pct ? 0.f : (o.state == 2 ? cool_rpm : (o.drum_dir ? g_run_rpm : still_rpm));
    hp_step(&c, &in, &o); g_wf_any |= o.warn_filter;
    if (t >= 6000 && t < 64000) { r.comp_in60 |= o.comp; r.drum_in60 |= o.drum_dir; }
    r.comp_any |= o.comp; if (o.blow_only) r.blow_only = 1;
    if (o.state == 5) { r.done = 1; r.warn_filter = o.warn_filter; r.warn_sponge = o.warn_sponge; r.lint_end = o.warn_lint;
      r.code_end = code_show(o.error, o.err_detail, 0, 0, 0, 0, o.warn_lint, o.blow_only, o.warn_filter, o.warn_sponge); break; }
    if (no_filter && t > 20000) break;
    if (r.blow_only && t > 600000u) { r.done = 2; r.code_end = code_show(o.error, o.err_detail, 0, 0, 0, 0, o.warn_lint, o.blow_only, o.warn_filter, o.warn_sponge); break; }
  }
  return r;
}
// QA 12-27: 운전 중 막힘 알림이 처음 뜨는 시각 (분, 없으면 -1). 운전은 멈추지 않아야 함
static float g_lim = 0;
static int clog_min(float ref, float rpm, float from_min, int pbad) { HpCtrl c; HpIn in; HpOut o; memset(&hp_log, 0, sizeof hp_log); hp_factory_ref(ref * .8f, ref); memset(&o, 0, sizeof o); hp_init(&c, PRG_COTTON);
  for (uint32_t t = 0; t < 90u * 60000u; t += 200) { memset(&in, 0, sizeof in); in.t_ms = t; in.t_drum_in = 55; in.t_cond = 50; in.t_dis = 60; in.t_hs = 50; in.v_in = 230; in.t_amb = 23; in.t_drum_out = 40; in.filter_in = 1; in.hp_switch_ok = 1; in.moist_pct = 40; in.press_bad = (uint8_t)pbad; in.rpm_max = g_lim;
    in.door_closed = in.door2 = !(t >= 1000 && t < 3000); in.start_pressed = t >= 5000 && t < 6000; in.fan_rpm = !o.fan_pct ? 0.f : t >= from_min * 60000.f ? rpm : ref; hp_step(&c, &in, &o);
    if (o.warn_filter) return o.state == ST_RUN && o.fan_pct == 100 ? (int)(t / 60000u) : -2; } return -1; }
// 41판 초안 18: 송풍 회전수가 상한에 붙어도 압축기 지령이 같은지 (60분 동안의 지령 합과 끝 값)
static double hz_sum(float rpm, int pbad, float* end) { HpCtrl c; HpIn in; HpOut o; double s = 0; memset(&hp_log, 0, sizeof hp_log); hp_factory_ref(2468 * .8f, 2468); memset(&o, 0, sizeof o); hp_init(&c, PRG_COTTON);
  for (uint32_t t = 0; t < 60u * 60000u; t += 200) { memset(&in, 0, sizeof in); in.t_ms = t; in.t_drum_in = 50; in.t_cond = 50; in.t_dis = 60; in.t_hs = 50; in.v_in = 230; in.t_amb = 23; in.t_drum_out = 35; in.filter_in = 1; in.hp_switch_ok = 1; in.moist_pct = 40; in.press_bad = (uint8_t)pbad;
    in.door_closed = in.door2 = !(t >= 1000 && t < 3000); in.start_pressed = t >= 5000 && t < 6000; in.fan_rpm = o.fan_pct ? rpm : 0.f; hp_step(&c, &in, &o); s += o.comp ? o.comp_hz : 0; } *end = o.comp ? o.comp_hz : 0; return s; }
int main(void) {
  R r;
  { float e0, e1, e2, e3; const double a = hz_sum(2539, 0, &e0), b = hz_sum(2790, 0, &e1), d = hz_sum(2830, 0, &e2), e = hz_sum(2830, 1, &e3); printf("송풍 회전수와 압축기: 2,539 끝 %.1f Hz, 2,790 %.1f, 상한 2,830 %.1f, 기압 센서 고장 %.1f\n", e0, e1, e2, e3);
    CHECK(e0 > 46.0f, "시험이 45 Hz 위로 안 올라감 %.1f", e0); CHECK(a == b && a == d && a == e, "송풍 회전수가 압축기 지령을 바꿈 %.0f %.0f %.0f %.0f", a, b, d, e); }
  { const int a = clog_min(2500, 2850, 0, 0), b = clog_min(2500, 2830, 0, 0), d = clog_min(2500, 2800, 0, 0), e = clog_min(2500, 2850, 40, 0), f = clog_min(2500, 2850, 0, 1); printf("막힘 알림: +14 %% (상한) %d분, 최고 회전수 %d분, +12 %% %d, 40분에 막힘 %d분, 기압 센서 고장 %d\n", a, b, d, e, f);
    CHECK(a >= 10 && a <= 30, "시작부터 막힘: 30분 안에 알림 %d", a); CHECK(b >= 10 && b <= 30, "최고 회전수: 30분 안 %d", b); CHECK(d == -1, "+12 %% 에 알림 %d", d); CHECK(e >= 40 && e <= 70, "운전 중 막힘: 30분 안 %d", e); CHECK(f == -1, "기압 센서 고장인데 알림"); }
  // 41판 초안 16: 송풍 상한 (축 100 W). 회전수는 공기 모델 값 (fan_cap100.py): 깨끗 2,539, 린트 70 % 2,724, 80 % 는 상한에 붙음. 기준 (드럼 멈춤) 2,468
  { int a = clog_min(2468, 2539, 0, 0), b = clog_min(2468, 2724, 0, 0), d = clog_min(2468, 2826, 0, 0), e = clog_min(2468, 2666, 0, 0);
    CHECK(a == -1, "깨끗한 필터에서 알림 %d", a); CHECK(e == -1, "회전수가 5 %% 높은 기계에 알림 %d", e); CHECK(b == -1, "린트 70 %% %d", b); CHECK(d >= 10 && d <= 12, "린트 80 %% 는 12분 안에 알림 %d", d);
    g_lim = blow_rpm_max(82.0f); CHECK(g_lim > 3030 && g_lim < 3040, "1,750 m 상한 %.0f", g_lim); a = clog_min(2468, 2900, 0, 0); d = clog_min(2650, 3030, 0, 0); CHECK(d >= 10 && d <= 12, "고지대 상한 알림 %d", d); (void)a;
    hp_log.h09_pend = 0; g_lim = 0; a = clog_min(2468, 3000, 0, 1); CHECK(a == -1 && !hp_log.h09_pend, "기압 센서 고장이면 상한에 붙어도 H01·H09 없음 %d %d", a, hp_log.h09_pend); }
  memset(&hp_log, 0, sizeof hp_log);
  // 1) 공장 기준 없음: 판정 안 함, 매 운전 끝 필터 그림 (코드 없음)
  for (int k = 0; k < 4; k++) { r = run(2600, 3000, 0); CHECK(r.done == 1 && !r.warn_filter && r.lint_end == 1, "기준 없음 운전 %d: done%d wf%d lint%d code%d", k, r.done, r.warn_filter, r.lint_end, r.code_end); }
  // 2) 기준 2000 / 2500. +5 % 는 경고 없음, 점검 기록은 90회째에만
  hp_factory_ref(2000, 2500);
  for (int k = 1; k <= 90; k++) { r = run(2100, 2500, 0); if (!(r.done == 1 && !r.warn_filter && !r.warn_sponge)) { CHECK(0, "+5 %% 운전 %d 경고", k); break; }
    if (k == 89) CHECK(!hp_log.coil_check, "점검 기록이 89회에 남"); }
  CHECK(hp_log.coil_check == 1 && hp_log.coil_n == 90, "90회 뒤 점검 기록 %d (n %d)", hp_log.coil_check, hp_log.coil_n);
  hp_factory_ref(2000, 2500); CHECK(!hp_log.coil_check && !hp_log.coil_n, "기준 재측정 때 점검 기록 초기화");
  for (int k = 0; k < 50; k++) run(2100, 2500, 0); run(2060, 2500, 0); CHECK(hp_log.coil_n == 0, "+3 %% 운전 한 번이면 점검 횟수 처음부터 (%d)", hp_log.coil_n);
  // 3) H01: +9 % 가 3번 이어질 때만
  hp_factory_ref(2000, 2500);
  r = run(2180, 2500, 0); CHECK(!r.warn_filter, "+9 %% 1회에 H01");
  r = run(2180, 2500, 0); CHECK(!r.warn_filter, "+9 %% 2회에 H01");
  r = run(2180, 2500, 0); CHECK(r.warn_filter && r.code_end == 1, "+9 %% 3회에 H01 아님 (code %d)", r.code_end);
  CHECK(hp_log.cool_hi_n == 3, "H01 횟수");
  r = run(2050, 2500, 0); CHECK(!r.warn_filter && !hp_log.cool_hi_n, "비운 뒤 (+2.5 %%) H01 남음");
  r = run(2180, 2500, 0); r = run(2050, 2500, 0); r = run(2180, 2500, 0); r = run(2180, 2500, 0); CHECK(!r.warn_filter, "끊긴 3회에 H01");
  // 4) H04: 경고 뒤에도 +8 % 넘는 운전 3번
  hp_factory_ref(2000, 2500);
  for (int k = 0; k < 3; k++) r = run(2180, 2500, 0);   // H01
  r = run(2180, 2500, 0); CHECK(!r.warn_sponge, "H04 너무 이름 1");
  r = run(2180, 2500, 0); CHECK(!r.warn_sponge, "H04 너무 이름 2");
  r = run(2180, 2500, 0); CHECK(r.warn_sponge, "경고 뒤 3번 높은데 H04 없음");
  r = run(2000, 2500, 0); CHECK(!r.warn_sponge && !hp_log.h04, "정상으로 돌아와도 H04 남음");
  // 5) H09: +16 % 한 번 -> 다음 시작 60 s 송풍만 재확인. 드럼 멈춤 회전수가 높으면 송풍만, 낮으면 그대로 건조
  hp_factory_ref(2000, 2500);
  r = run(2320, 2500, 0); CHECK(hp_log.h09_pend == 1, "+16 %% 뒤 재확인 표시 없음");
  r = run(2320, 2900, 0); CHECK(!r.comp_in60 && !r.drum_in60, "재확인 60 s 안에 압축기 %d 드럼 %d", r.comp_in60, r.drum_in60);
  CHECK(r.blow_only && !r.comp_any && r.code_end == 9, "재확인 +16 %% 인데 송풍만 아님 (blow %d comp %d code %d)", r.blow_only, r.comp_any, r.code_end);
  CHECK(hp_log.h09_pend == 1, "송풍만 뒤 다음 시작 재확인 표시 지워짐");
  r = run(2050, 2600, 0); CHECK(!r.comp_in60 && r.comp_any && !r.blow_only && r.done == 1, "비운 뒤 (+4 %%) 풀리지 않음 (comp %d blow %d done %d)", r.comp_any, r.blow_only, r.done);
  CHECK(hp_log.h09_pend == 0, "풀린 뒤 재확인 표시 남음");
  r = run(2050, 2600, 0); CHECK(r.comp_in60, "풀린 다음 운전도 처음 60 s 압축기를 막음");
  // 6) 필터 없이 시작 안 함 (리드 순간값)
  r = run(2000, 2500, 1); CHECK(!r.comp_any, "필터 없이 압축기 켜짐");
  // 7) QA 12-26: 기준이 없는 기계. 최고 회전수에 60 s 붙으면 다음 시작 재확인, 다시 붙으면 H09, 아니면 풀림
  memset(&hp_log, 0, sizeof hp_log);
  g_run_rpm = 2830.f; r = run(2600, 2600, 0); g_run_rpm = 2800.f; CHECK(hp_log.h09_pend == 1 && !r.warn_filter, "기준 없음: 최고 회전수 60 s 뒤 재확인 표시 (pend %d, H01 %d)", hp_log.h09_pend, r.warn_filter);
  r = run(2600, 2830, 0); CHECK(r.blow_only && !r.comp_any && r.code_end == 9, "기준 없음 + 막힘 심함 -> H09 아님 (blow %d code %d)", r.blow_only, r.code_end);
  r = run(2600, 2600, 0); CHECK(!r.blow_only && r.comp_any && !r.warn_filter && hp_log.h09_pend == 0, "기준 없음 + 깨끗함 -> 경고 남음");
  r = run(2600, 2600, 0); CHECK(!r.warn_filter && !r.blow_only && r.comp_in60, "기준 없음 깨끗한 다음 운전도 막힘");
  // 8) 느린 진행 (큰 젖은 빨래) 과 토출 과열 반복은 H01 아님, 서비스 기록만
  hp_factory_ref(2000, 2500); { uint16_t s0 = hp_log.svc_slow_n; g_rate = 0.0015f; g_m0 = 60.f; r = run(2050, 2500, 0); g_rate = 0.2f; g_m0 = 40.f;
    CHECK(!g_wf_any && hp_log.svc_slow_n == s0 + 1, "느린 진행에 H01 (%d) 또는 기록 없음 (%u)", r.warn_filter, hp_log.svc_slow_n); }
  printf("필터 판정 시험 %d, 불합격 %d\n", n, bad); return bad != 0;
}
