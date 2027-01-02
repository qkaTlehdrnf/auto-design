// 초안 35: E22~E24 뒤 본체 칩이 공통 15 V 를 직접 끊고, 그 상태가 시작 누름·전원 껐다 켬에서도 남는지 (인증 324절, QA 01-02, 서비스)
// 모터 칩 (RX26T) 은 멈춤 지령을 안 듣고 계속 구동한다고 봄 (stuck). 그래도 15 V 가 없으면 전류가 안 흐름
#include "rl78_app.h"
#include "hp_safety.h"
#include "ntc_plant.h"
#include "codes.h"
#include "ntc_conv.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
#define DT 50
static int n, bad; static void ck(const char* s, float v, int ok) { n++; if (!ok) bad++; printf("%s %s (%.2f)\n", ok ? "합격" : "불합격", s, v); }
static float bis(float T, float (*f)(float)) { float lo = 0.011f, hi = 0.969f; for (int i = 0; i < 40; i++) { float m = (lo + hi) / 2; if (f(m) > T) lo = m; else hi = m; } return (lo + hi) / 2; }
static App a; static AppIn in; static AppOut o; static uint32_t t; static float w, th, fan, vf, vc, hotin, hotout; static uint8_t q, pb, seq; static uint32_t tfire;
static int jam, belt, stuck, turn_lie, beeps, comp_ms, drive_ms, fan_ms, aux_ms, tri; static uint8_t door, btn, wet;
static void plug(void) { memset(&o, 0, sizeof o); app_init(&a, PRG_COTTON); vf = vc = w = fan = 0; q = 0; }
static void step(void) { t += DT; memset(&in, 0, sizeof in); in.t_ms = t; in.door_a = in.door_b = door; in.start_btn = btn;
  in.cmp_fire = o.safe.tst_fire; tfire = in.cmp_fire ? tfire + DT : 0; if (!door || o.safe.latch_clr || tfire >= 1200) q = 0; else if (btn && !pb) q = 1; pb = btn; in.latch_q = q;
  const uint8_t e1 = door && q && !in.cmp_fire, e2 = e1 && !o.safe.tst_hps; const float dec = expf(-DT / 60.f); vf = e1 ? 15 : vf * dec; vc = e2 ? 15 : vc * dec; in.hp_switch_ok = 1; in.filter_in = 255; in.sump2 = wet;
  const int mot = vf > 10, cmd = o.hp.drum_dir != 0 || stuck; if (mot && cmd) drive_ms += DT; if (fan > 300) fan_ms += DT; if (o.hp.comp && vc > 10) comp_ms += DT; if (o.hp.aux_fan) aux_ms += DT;
  const float tg = mot && o.hp.drum_dir && !jam ? 46.f : 0.f, dt = jam || belt ? 0 : tg; w += dt - w > 2.3f ? 2.3f : dt - w < -2.3f ? -2.3f : dt - w; const float p = th; th += w / 60.f * DT * .001f * 2.f; if (floorf(th) != floorf(p)) { in.hall_new = 1; in.hall_ms = t; }
  const float ft = mot && o.hp.fan_pct ? 28.f * o.hp.fan_pct : 0; fan += (ft - fan) * .03f;
  static uint8_t f[LINK_LEN]; static RxStat r; if (t % 100u == 0) { r = (RxStat){++seq, (uint8_t)((tg > 0 && !jam) || turn_lie ? RXF_DRUM_TURN : 0), 230, vf, vc, 55, fan}; link_pack(f, &r); in.frame = f; }
  in.moist_pct = 60; in.r_drum_in = bis(o.hp.comp ? hotin : hotout, ntc_c); in.r_fire = bis(hotout, ntc_c); in.r_drum_out = pl_seat(NS_OUT, hotout); in.r_cond = bis(o.hp.comp ? 50 : 30, ntc_c); in.r_dis = bis(o.hp.comp ? 70 : 40, ntc_dis_c); in.r_amb = bis(23, ntc_c);
  app_step(&a, &in, &o); beeps += o.drum_beep; }
static void go(float s) { for (int k = 0; k < (int)(s * 1000 / DT); k++) step(); }
static void press(void) { btn = 1; go(.2f); btn = 0; }
static void cyc(void) { door = 0; go(4); door = 1; go(2); }
static void reset(void) { memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); jam = belt = stuck = turn_lie = 0; hotin = 45; hotout = 35; door = 1; btn = 0; plug(); go(3); cyc(); }
static int trip(float smax) { for (float s = 0; s < smax; s += .05f) { step(); if (o.hp.error) return 1; } return 0; }
static void held(const char* nm, int code, int runs) {   // 끊긴 뒤의 공통 판정
  char b[200]; float ms = 0; while (vf > 10 && ms < 5000) { step(); ms += DT; } sprintf(b, "%s: 15 V 가 0.3초 안에 꺼짐", nm); ck(b, ms / 1000, ms <= 300);
  drive_ms = fan_ms = comp_ms = beeps = 0; go(30); fan_ms = 0; for (int k = 0; k < 3; k++) { press(); go(20); } sprintf(b, "  시작 세 번: 드럼·송풍·압축기 0 초, 거절음 세 번"); ck(b, (drive_ms + fan_ms + comp_ms) / 1000.f, !drive_ms && !fan_ms && !comp_ms && beeps == 3);
  ck("  누른 뒤 5초 지나면 문 그림 안 깜박임, 번호 그대로", app_code(&o), !o.drum_door && o.hp.err_detail == code); press(); go(1); ck("  누른 직후 문 그림과 번호", app_code(&o), o.drum_door && app_code(&o) == code && o.drum_hold);
  plug(); go(5); ck("  전원 껐다 켬: 같은 번호", app_code(&o), (app_code(&o) == code || app_code(&o) == C_POWER_HOT) && o.hp.err_detail == code); drive_ms = fan_ms = 0; for (int k = 0; k < 3; k++) { press(); go(20); } ck("  켠 뒤 문 안 열고 시작 세 번: 0 초", (drive_ms + fan_ms) / 1000.f, !drive_ms && !fan_ms && o.hp.err_detail == code); (void)runs; }
int main(void) { t = 0;
  reset(); jam = stuck = 1; press(); ck("처음부터 걸림 + 모터 칩이 안 멈춤: 고장 냄", 0, trip(60)); held("처음부터 못 돈 E23", 23, 0);
  ck("  까닭: 처음부터 못 돔", safe_log.drum_cut, safe_log.drum_cut == DC_JAM_START); door = 0; go(3); ck("  문 열면 문 그림 꺼지고 번호는 남음", app_code(&o), !o.drum_door && app_code(&o) == 23); door = 1; go(2); ck("  문을 닫으면 삼각형이 켜짐", o.drum_hold, !o.drum_hold && !o.hp.error); jam = stuck = 0; press(); go(60); ck("  짐을 풀면 다시 돎", w, w > 40 && !o.hp.error);
  reset(); press(); go(600); ck("정상 10분: 헛 E22·E23 0", o.hp.err_detail, !o.hp.error && w != 0); jam = stuck = 1; ck("돌다가 걸림", 0, trip(60)); held("돌다가 멈춘 E23", 23, 1); ck("  까닭: 돌다가 멈춤", safe_log.drum_cut, safe_log.drum_cut == DC_JAM_RUN);
  cyc(); ck("  문을 여닫아도 번호와 삼각형 꺼짐", app_code(&o), o.drum_hold && app_code(&o) == 23); jam = stuck = 0; press(); go(60); ck("  전원을 껐다 켜고 문을 연 뒤의 시작은 받음", w, w > 40 && !o.hp.error && !o.drum_hold);
  reset(); press(); go(600); belt = 1; ck("벨트 끊김", 0, trip(60)); held("E22", 22, 1); cyc(); ck("  문을 여닫아도 번호 그대로", app_code(&o), o.drum_hold && app_code(&o) == 22);
  reset(); press(); go(600); belt = 1; trip(60); go(5); cyc(); drive_ms = 0; app_new_program(&a, PRG_COTTON); go(1); press(); go(10); ck("전원을 안 껐다 켠 E22: 문을 열고 코스를 바꿔 눌러도 안 돎", drive_ms, !drive_ms && o.hp.err_detail == 22);
  reset(); press(); go(600); jam = stuck = turn_lie = 1; ck("걸렸는데 모터 칩이 '돈다' 고 함", 0, trip(60)); held("  모터 칩 말과 상관없이", 22, 1);
  reset(); hotin = 58; hotout = 44; press(); go(900); jam = 1; trip(60); go(4); { int h = 0, e = 0; for (int k = 0; k < 400; k++) { step(); const uint8_t c = app_code(&o); h += c == C_POWER_HOT; e += c == 23; } ck("입구 58 · 출구 44 °C: H63 과 E23 을 번갈아", h, h > 100 && e > 100); } door = 0; go(2); ck("  문을 열면 H63 은 사라지고 E23 만", app_code(&o), app_code(&o) == 23);
  reset(); hotin = 45; hotout = 35; press(); go(900); jam = 1; trip(60); go(4); { int h = 0; for (int k = 0; k < 400; k++) { step(); h += app_code(&o) == C_POWER_HOT; } ck("입구 45 °C: H63 안 보임", h, !h); }
  reset(); press(); go(600); jam = 1; trip(60); go(5); hp_refc_fail(&a.m.c); aux_ms = drive_ms = 0; go(60); ck("E23 뒤 누설 (E31): 보조 팬 환기가 돎 (24 V, 15 V 와 상관없음), 드럼 0", aux_ms / 1000.f, aux_ms > 55000 && !drive_ms && app_code(&o) == 31);
  reset(); hotin = 58; hotout = 44; press(); go(900); jam = 1; trip(60); go(8); wet = 1; go(2); { int k21 = 0, pu = 0; for (int k = 0; k < 400; k++) { step(); k21 += app_code(&o) == C_PUMP_JAM; pu += o.hp.pump != 0; } ck("E23·H63 이 번갈아 보이는 동안 넘침: E21 만, 펌프 돎", k21, k21 == 400 && pu > 300); } wet = 0;
  reset(); hotin = 58; hotout = 44; press(); go(900); jam = 1; trip(60); go(8); hp_refc_fail(&a.m.c); go(1); { int k31 = 0; for (int k = 0; k < 400; k++) { step(); k31 += app_code(&o) == 31; } ck("  그동안 누설: E31 만", k31, k31 == 400); }
  reset(); hotin = 58; hotout = 44; press(); go(900); jam = 1; trip(60); go(8); hotout = 93; go(3); { int k50 = 0; for (int k = 0; k < 400; k++) { step(); k50 += app_code(&o) == C_FIRE; } ck("  그동안 화재 온도: E50 만", k50, k50 == 400); }
  reset(); press(); go(600); hp_refc_fail(&a.m.c); go(5); jam = belt = 1; drive_ms = 0; go(60); ck("환기 중 드럼이 걸려도 E31 그대로, 드럼 지령 0", app_code(&o), app_code(&o) == 31 && !drive_ms && !safe_log.drum_cut && o.hp.aux_fan);
  reset(); { int e = 0; for (int r = 0; r < 6; r++) { press(); go(1200); e += o.hp.error != 0; cyc(); } ck("기동 여섯 번 + 방향 바꿈 50여 번: 헛 E22·E23 0", e, !e); }
  printf("드럼 잠김 차단 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
