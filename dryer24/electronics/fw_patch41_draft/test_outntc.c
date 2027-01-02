// 제어용 드럼 출구 NTC 가 고장 난 뒤 (끊김·단락·30 °C 에 굳음) 에도 화재 감지가 그대로 도는지 (인증 333-5절)
// 화재 NTC (펌웨어 90 °C), 같은 NTC 의 비교기 (96 °C, 15 V 를 직접), 온도 퓨즈 (117 °C). 하나만 살려 두고 1 K/s 로 데움
#include "rl78_app.h"
static void om_step(AppIn* i);
#define app_step(a, i, o) (om_step(i), app_step(a, i, o))
#define main main_dc
#include "test_drumcut.c"
#undef main
#undef app_step
static int om, cmp_ok, tco_ok, ntc_ok_; static float ct; static int sk = -1, sf, both, flk, sep; static float hot2; static int gdl; static long on_any, on_start; static int spk, spn, spc, tcof;   // spk: 97 °C 로 튀는 남은 주기, spn 센서 (1 출구, 2 화재), spc: 튄 뒤 이어서 끊기는 주기
     // sk: 고장 난 센서 0 입구 1 출구 2 화재 3 응축 4 토출 5 방, sf 1 끊김 2 단락 3 굳음, sep: 화재·출구 가운데 성한 쪽만 hot2
static void om_step(AppIn* i) {
  const float f = hotout; if (om == 1) i->r_drum_out = .99f; if (om == 2) i->r_drum_out = .001f; if (om == 3) i->r_drum_out = pl_seat(NS_OUT, 30);
  i->r_drum_in = bis(o.hp.comp ? 45 : f < 60 ? f : 60, ntc_c); i->r_fire = ntc_ok_ ? bis(f, ntc_c) : .99f;
  float* const P[] = {&i->r_drum_in, &i->r_drum_out, &i->r_fire, &i->r_cond, &i->r_dis, &i->r_amb};
  if (sk >= 0) { if (sep && hot2 > 0) { if (sk != 2) { i->r_fire = bis(hot2, ntc_c); if (hot2 >= 96 && cmp_ok) i->cmp_fire = 1; } else i->r_drum_out = pl_seat(NS_OUT, hot2); }
    *P[sk] = sf == 1 ? .99f : sf == 2 ? .001f : sk == 1 ? pl_seat(NS_OUT, 30) : sk == 4 ? bis(40, ntc_dis_c) : bis(30, ntc_c); }
  if (both) { i->r_drum_out = i->r_fire = both == 1 ? .99f : .001f; }
  if (flk) { if (flk & 1) i->r_drum_out = flk & 4 ? .001f : .99f; if (flk & 2) i->r_fire = flk & 4 ? .001f : .99f; flk = 0; }
  if (spk > 0 || spc > 0) { const int hot = spk > 0; if (hot) spk--; else spc--; if (spn == 1) i->r_drum_out = hot ? pl_seat(NS_OUT, 97) : .99f; else i->r_fire = hot ? bis(97, ntc_c) : .99f; }
  i->delay_min = gdl; i->tco_fit = 1; i->tco_a = 1; i->tco_b = !(tco_ok && f >= 117) && !tcof;
  const int cut = (cmp_ok && ntc_ok_ && f >= 96); if (cut) i->cmp_fire = 1; ct = cut ? ct + DT : 0; if (ct >= 1200) q = 0;
  if (cut || !i->tco_b) { vf = vf * .4f; vc = vc * .4f; } }
int main(void) {
  static const char* ON[] = {"정상", "끊김", "단락", "30 C 에 굳음"}; static const char* LN[] = {"화재 NTC 만", "화재 NTC + 비교기", "온도 퓨즈만"};
  for (int m = 0; m < 4; m++) for (int l = 0; l < 3; l++) for (int w0 = 0; w0 < 2; w0++) {
    om = 0; ntc_ok_ = 1; cmp_ok = tco_ok = 0; reset(); hotin = 45; hotout = 40; press(); go(600); char b[200];
    if (!o.hp.comp) { ck("돌고 있어야 함", 0, 0); continue; }
    om = m; cmp_ok = l == 1; tco_ok = l == 2; if (l == 2) ntc_ok_ = 0; go(w0 ? 150 : 1);   // w0: 고장이 이미 드러나 멈춘 뒤 / 거의 함께
    float T50 = 999, Tv = 999; for (; hotout < 130; hotout += DT * .001f) { step(); if (app_code(&o) == C_FIRE && T50 > 900) T50 = hotout; if (vf < 1 && Tv > 900 && hotout > 60) Tv = hotout; }
    snprintf(b, sizeof b, "출구 NTC %s, %s, %s: E50 이 뜬 온도", ON[m], LN[l], w0 ? "150초 뒤 불" : "바로 불"); ck(b, T50, T50 < (l == 2 ? 119 : l == 1 ? 98 : 92) && hp_log.fire_lock && !o.hp.comp && !o.hp.fan_pct);
  }
  // QA 01-02: 센서 여섯 x 고장 셋 x 상태 넷, 성한 화재 쪽 센서 하나만 95 C 로 (비교기·퓨즈는 죽은 것으로)
  static const char* SN[] = {"입구", "출구", "화재", "응축", "토출", "방"}; static const char* FN[] = {"", "끊김", "단락", "굳음"}; static const char* ST[] = {"건조 중", "대기", "식힘", "고장으로 선 뒤"};
  for (int st = 0; st < 4; st++) for (int k = 0; k < 6; k++) for (int f = 1; f < 4; f++) {
    om = 0; ntc_ok_ = 1; cmp_ok = tco_ok = 0; sk = -1; sep = 0; hot2 = 0; reset(); hotin = 45; hotout = 40; char b[200];
    if (st != 1) { press(); go(600); } if (st == 2) { a.m.c.state = ST_COOL; a.m.c.t_cool = t; a.m.c.comp = 0; go(5); } if (st == 3) { hp_fault_ext(&a.m.c, ERRD_BLOWER); go(30); }
    sk = k; sf = f; go(1); sep = 1; uint32_t t50 = 0, tsnd = 0; const uint32_t t0 = t; int s0 = a.m.c.state; for (hot2 = 40; hot2 < 95; hot2 += DT * .001f * 5) step();
    for (int i = 0; i < 400; i++) { step(); if (app_code(&o) == C_FIRE && !t50) t50 = t; if (o.alarm_lv && !tsnd) tsnd = t; }
    snprintf(b, sizeof b, "%s (상태 %d), %s %s, 성한 쪽 95 C: E50·잠금·소리·가열 끔 (15 V 끊김)", ST[st], s0, SN[k], FN[f]); (void)t0;
    ck(b, vf, t50 && tsnd && hp_log.fire_lock && !o.hp.comp && !o.hp.fan_pct && vf < 1); }
  sk = -1; sep = 0;
  for (int k = 1; k < 3; k++) for (int f = 1; f < 3; f++) { sk = -1; sep = 0; hot2 = 0; reset(); hotin = 45; hotout = 40; press(); go(600); sk = k; sf = f; go(5); const int c0 = app_code(&o); door = 0; go(20); sep = 1; for (hot2 = 40; hot2 < 95; hot2 += DT * .001f * 5) step(); go(2);
    char b[160]; snprintf(b, sizeof b, "%s %s 로 E12 가 뜬 뒤 문이 열린 채 성한 쪽 95 C: E50 경보음 (앞 번호 %d)", SN[k], FN[f], c0); ck(b, app_code(&o), c0 == 12 && app_code(&o) == C_FIRE && o.alarm_lv && hp_log.fire_lock); door = 1; }
  sk = -1; sep = 0;
  // 인증 348절·법률: E12 로 선 뒤 전원을 켜 둔 채 1 문 열고 닫기 2 시작 누름 3 예약 시각이 됨 4 정전 뒤 복귀 (와 그 뒤 시작) 에서 압축기·드럼·송풍·히터가 다시 안 켜짐
  static const char* AC[] = {"문 세 번 열고 닫기", "시작 세 번 누르기", "예약을 걸고 시각이 됨", "예약 대기 중에 센서가 끊기고 시각이 됨", "정전 뒤 복귀, 문 열고 닫고 시작"};
  { sk = -1; sep = 0; hot2 = 0; gdl = 0; reset(); hotin = 45; hotout = 40; gdl = 30; press(); gdl = 0; go(1700); const int b0 = o.hp.comp; go(200); ck("견줌: 센서가 성하면 예약 시각에 돎 (앞 0, 뒤 1)", o.hp.comp, !b0 && o.hp.comp); }
  for (int k = 1; k < 3; k++) for (int f = 1; f < 3; f++) for (int ac = 0; ac < 5; ac++) for (int hl = 0; hl < 2; hl++) { if (hl && ac == 3) continue; sk = -1; sep = 0; hot2 = 0; gdl = 0; reset(); hotin = 45; hotout = 40; int c0 = 12;
    if (ac == 3) { gdl = 30; press(); gdl = 0; go(60); } else { press(); go(600); }
    sk = k; sf = f; go(8); if (ac != 3) c0 = app_code(&o); if (hl) { sk = -1; go(5); } long on = 0; int cN = 0; const int dt0 = (int)vf;
    #define WATCH(sec) for (int z = 0; z < (int)((sec) * 1000 / DT); z++) { step(); on += o.hp.comp || o.hp.drum_dir || o.hp.fan_pct; }
    #define PRESS() do { btn = 1; WATCH(.2f) btn = 0; WATCH(15) } while (0)
    if (ac == 0) for (int r = 0; r < 3; r++) { door = 0; WATCH(4) door = 1; WATCH(10) }
    if (ac == 1) for (int r = 0; r < 3; r++) PRESS();
    if (ac == 2) { door = 0; WATCH(4) door = 1; WATCH(2) gdl = 30; PRESS(); gdl = 0; WATCH(1900) }
    if (ac == 3) WATCH(1900)
    if (ac == 4) { plug(); WATCH(5) door = 0; WATCH(4) door = 1; WATCH(2) PRESS(); }
    cN = app_code(&o); char b[200]; snprintf(b, sizeof b, "%s %s%s, E12 뒤 %s: 압축기·드럼·송풍 켜짐 %ld주기 (앞 %d 뒤 %d)", SN[k], FN[f], hl ? " 뒤 센서가 저절로 성해짐" : "", AC[ac], on, c0, cN); ck(b, on * DT * .001f, c0 == 12 && !on && (ac == 3 || (cN == 12 && safe_log.ntc_lock == 1))); (void)dt0; }
  sk = -1;
  for (int f = 1; f < 3; f++) { both = 0; reset(); hotin = 45; hotout = 40; press(); go(600); both = f; go(3); ck("출구·화재 둘 다 못 읽음: 멈춤", a.m.c.state, !o.hp.comp && a.m.c.state == ST_FAULT && (o.hp.error || app_code(&o))); const int c0 = app_code(&o); cyc(); press(); go(20); ck("  문 열고 닫고 시작: 안 돎, 번호", app_code(&o), !o.hp.comp && !o.hp.fan_pct && app_code(&o)); (void)c0; }
  both = 0;
  // 초안 37, 인증 352-1절: 한 점이 튄 것으로 잠그지 않음. 열 점부터 화재
  { static const int N[] = {1, 3, 9, 10, 14, 6}; for (int st = 0; st < 3; st++) for (int br = 0; br < 2; br++) for (int w0 = 1; w0 < 3; w0++) for (int i = 0; i < 6; i++) { sk = -1; spk = spc = 0; reset(); hotin = 45; hotout = 40; if (!st) { press(); go(600); } if (st == 2) { door = 0; go(3); }
      if (br) { sk = 3 - w0; sf = 1; go(st ? 3 : .2f); }
      spn = w0; spk = N[i]; spc = i == 5 ? 10 : 0; go(3); const int fire = hp_log.fire_lock && app_code(&o) == C_FIRE, want = i >= 3; char b[200];
      snprintf(b, sizeof b, "%s 센서가 97 °C 로 %d점%s (%s%s): E50 %s", SN[w0], N[i], i == 5 ? " 뒤 끊김" : "", st == 0 ? "건조 중" : st == 1 ? "대기" : "문 열림", br ? ", 다른 쪽 끊김" : "", want ? "뜸" : "안 뜸"); ck(b, safe_log.fire_why, fire == want && hp_log.fire_lock == want); door = 1; }
    sk = -1; spk = spc = 0; }
  // c08: 퓨즈와 출구 센서가 함께 끊김 / 퓨즈만
  for (int m = 0; m < 2; m++) { om = 0; sk = -1; reset(); hotin = 45; hotout = 40; press(); go(600); tco_ok = 1; ntc_ok_ = 1; cmp_ok = 0; if (m) { sk = 1; sf = 1; } tcof = 1; go(3); ck(m ? "퓨즈와 출구 센서가 함께 끊김: E50 까닭 c08" : "퓨즈만 끊김: E50 까닭 c05", safe_log.fire_why, hp_log.fire_lock && app_code(&o) == C_FIRE && safe_log.fire_why == (m ? 8 : 5)); tcof = 0; sk = -1; tco_ok = 0; }
  for (int f = 1; f < 8; f++) if (f & 3) { reset(); hotin = 45; hotout = 40; press(); go(600); int e = 0; for (int i = 0; i < 1200; i++) { if (i % 20 == 0) flk = f; step(); e += app_code(&o) == C_FIRE; } char b[120]; snprintf(b, sizeof b, "커넥터가 1초마다 한 주기 흔들림 (%s%s, %s): 헛 E50·E12 없이 계속 돎 (둘이 함께 끊기면 섬)", f & 1 ? "출구 " : "", f & 2 ? "화재" : "", f & 4 ? "단락" : "끊김"); ck(b, app_code(&o), !e && !hp_log.fire_lock && ((f & 3) == 3 || (o.hp.comp && !app_code(&o)))); printf("      돌고 있음 %d 번호 %d\n", o.hp.comp, app_code(&o)); }
  printf("출구 NTC 고장과 화재 감지 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
