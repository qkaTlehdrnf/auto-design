// 41판 초안 37: 저장되는 E12 와 메뉴 22 온도 센서 데움 확인. 전원·모터·안전 회로 모형은 test_svcmenu.c 것
#include "svc_menu.h"
#include "app_nv.h"
static void wh(AppIn* in, SvmIn* k);
#define svm_pre(m, a, in, k, e) (wh(in, k), svm_pre(m, a, in, k, e))
#define main main_sm
#include "test_svcmenu.c"
#undef main
#undef svm_pre
static float w_off, w_hot; static int w_br, w_pick, w_rm, w_dry;   // w_off: 식은 채 화재 센서 어긋남, w_hot: 화재 센서 값을 바로 줌, w_br 1 출구 2 화재 끊김
static void wh(AppIn* in, SvmIn* k) { if (w_dry) in->moist_pct = -1.f; if (w_off) in->r_fire = inv(tamb + w_off, 0); if (w_hot) in->r_fire = inv(w_hot, 0); if (w_rm) in->r_amb = inv(tamb - 8, 0); if (w_br == 1) in->r_drum_out = .99f; if (w_br == 2) in->r_fire = .99f; k->warm_pick = (uint8_t)w_pick; w_pick = 0; }
#define V(i, o, f) {i, o, f, 12.5f, 16, 40.8f, 54.7f}
static const float OK_[7] = V(50, 44, 43), FL[7] = V(50, 44, 30), OL[7] = V(50, 30, 44), BL[7] = V(50, 30, 30), RL[7] = V(33, 25, 31), NH[7] = V(30, 29, 29), EDG[7] = V(50, 39.8f, 39.6f), EDB[7] = V(50, 44, 37.4f);
static void e12(void) { begin(RG_KR); T = OK_; safe_log.ntc_lock = 1; go(1000, 1, 0); open_close(); }
static void warm(const float* x) { T = x; if (!safe_log.ntc_lock) open_close(); go(300, 1, 1); go(200, 1, 0); for (int i = 0; i < 2400 && S.busy; i++) go(1000, 1, 0); }
int main(void) {
  rxfirst = loose = 0; t = 1000;
#ifdef HP_PRODUCT
  hp_heat_block(0); T = N23; tk_boot(0); begin(RG_KR); tk_step(t, .5f, .5f, 0); { const int z = tk_cal('Z'); tk_step(t, .5f, .5f - .186f, 0); ck("물통 맞춤", 0, !z && !tk_cal('S')); } go(3000, 1, 0);
#endif
  e12(); ck("저장된 E12: 켜면 E12", app_code(&o), app_code(&o) == 12 && a.m.c.state == ST_FAULT); go(3000, 0, 0); go(3000, 1, 0); ck("  문 여닫고 시작: 안 돎", 0, !(go(300, 1, 1) | go(20000, 1, 0)) && app_code(&o) == 12);
  menu(0); ck("  조합만으로는 22 가 차례에 없음", S.next, S.next != SI_NTC_WARM); go(300, 1, 1); ck("  조합 단계에서 시작: 다른 시험도 안 돎", S.item, !go(5000, 1, 0) && !S.item); leave = 1; go(500, 1, 0);
  menu(1); ck("  T20 서비스 버튼까지: 첫 차례가 22", S.next, S.next == SI_NTC_WARM && app_code(&o) == 12);
  warm(OK_); ck("  합격: E12 가 지워짐", S.warm, S.warm == SWM_PASS && !safe_log.ntc_lock && !early); ck("  시작과 끝 값을 줌", 0, fabsf(S.warm0[0] - 23) < 1 && fabsf(S.warm1[0] - 50) < 1 && fabsf(S.warm1[2] - 43) < 1); leave = 1; go(500, 1, 0); go(3000, 0, 0); go(3000, 1, 0); T = N23; go(300, 1, 1); go(200000, 1, 0); ck("  그 뒤 보통 건조가 돎", app_code(&o), o.hp.comp && a.m.c.state == ST_RUN);
  static const struct { const float* x; int r, w; const char* s; } Q[] = {{FL, SWM_FAIL, SWW_FIRE, "화재 센서만 낮음"}, {OL, SWM_FAIL, SWW_OUT, "출구 센서만 낮음"}, {RL, SWM_FAIL, SWW_OUT, "12 K 안이나 60 % 를 못 오름"}, {NH, SWM_CANNOT, SWW_NOHEAT, "안 데워짐"}, {EDG, SWM_PASS, 0, "선 바로 안쪽"}, {EDB, SWM_FAIL, SWW_FIRE, "선 바로 밖"}};
  for (int l = 0; l < 2; l++) for (int i = 0; i < 6; i++) { if (l) e12(); else { begin(RG_KR); T = OK_; } menu(1); if (!l) { w_pick = 1; go(200, 1, 0); ck("E12 가 없을 때도 메뉴에서 22 를 고르면 차례가 옮겨지고 아직 안 돎", S.next, S.next == SI_NTC_WARM && !S.item && !o.hp.comp); } warm(Q[i].x);
    char b[160]; snprintf(b, sizeof b, "%s, %s: 결과 %d 까닭 %d", l ? "E12 저장됨" : "E12 없음", Q[i].s, S.warm, S.warm_why); ck(b, S.warm, S.warm == Q[i].r && S.warm_why == Q[i].w && safe_log.ntc_lock == (Q[i].r == SWM_PASS ? 0 : Q[i].r == SWM_FAIL ? 1 : l)); printf("  %s\n", b);
    if (Q[i].r == SWM_FAIL) { leave = 1; go(500, 1, 0); go(3000, 0, 0); go(3000, 1, 0); ck("  떨어진 뒤 보통 시작: 안 돎, E12", app_code(&o), !(go(300, 1, 1) | go(20000, 1, 0)) && app_code(&o) == 12); } }
  // 두 센서가 함께 낮음 (받침 둘 다): 서로 비슷해도 떨어져야 함
  e12(); menu(1); warm(BL); ck("둘 다 낮음", S.warm_why, S.warm == SWM_FAIL && S.warm_why == SWW_BOTH);
  e12(); menu(1); w_off = 3; warm(OK_); w_off = 0; ck("세 센서가 3 K 벌어짐: 시작 안 함", S.warm_why, S.warm == SWM_CANNOT && S.warm_why == SWW_COLD && !o.hp.comp && safe_log.ntc_lock); go(500, 1, 0); warm(OK_); ck("  식은 뒤 바로 다시 됨", S.warm, S.warm == SWM_PASS && !safe_log.ntc_lock);
  e12(); menu(1); w_rm = 1; warm(OK_); w_rm = 0; ck("방보다 8 K 더움: 시작 안 함", S.warm_why, S.warm == SWM_CANNOT && S.warm_why == SWW_COLD);
  e12(); menu(1); w_br = 2; warm(OK_); ck("화재 센서를 못 읽음: 시작 안 함", S.warm_why, S.warm == SWM_CANNOT && S.warm_why == SWW_SENSOR && !o.hp.comp); w_br = 0;
  for (int k = 1; k < 3; k++) { e12(); menu(1); go(300, 1, 1); go(300000, 1, 0); const int r = o.hp.comp; w_br = k; go(5000, 1, 0); w_br = 0; go(5000, 1, 0); ck("도는 중 센서가 끊김: 섬, 합격 아님", S.warm, r && !o.hp.comp && S.warm != SWM_PASS && safe_log.ntc_lock); }
  e12(); menu(1); go(300, 1, 1); go(300000, 1, 0); { const int r = o.hp.comp; go(3000, 0, 0); ck("도는 중 문 엶: 그만둠, E12 는 남음", S.warm_why, r && S.warm == SWM_CANNOT && S.warm_why == SWW_STOP && safe_log.ntc_lock && !o.hp.comp); } go(3000, 1, 0); ck("  문을 닫아도 저절로 안 돎", app_code(&o), !go(60000, 1, 0));
  leave = 1; go(500, 1, 0); go(3000, 0, 0); go(3000, 1, 0); ck("  메뉴를 나가면 시작 안 됨", app_code(&o), !(go(300, 1, 1) | go(20000, 1, 0)) && app_code(&o) == 12);
  e12(); menu(1); go(300, 1, 1); go(300000, 1, 0); { const int r = o.hp.comp; w_hot = 95; go(2000, 1, 0); ck("도는 중 화재 95 °C: E50", app_code(&o), r && app_code(&o) == C_FIRE && hp_log.fire_lock && !o.hp.comp && safe_log.ntc_lock); w_hot = 0; hp_log.fire_lock = 0; }
  e12(); w_hot = 95; go(2000, 1, 0); w_hot = 0; ck("저장된 E12 로 선 채 95 °C: E50", app_code(&o), app_code(&o) == C_FIRE && hp_log.fire_lock); hp_log.fire_lock = 0;
  e12(); hp_log.refc = 2; hp_refc_fail(&a.m.c); go(2000, 1, 0); menu(1); ck("E31 과 함께: E31 이 먼저, 22 는 안 돎", S.item, S.refc_wait && !go(5000, 1, 0) && hp_refc_on()); hp_log.refc = 0;
  // 저장 (껐다 켜도 남음) 은 test_appnv.c 에서 실제 기록 길로 봄
#if HOLD_CHK   // 마름 끝의 받침 확인 (켠 빌드에서만)
  { 
    static const struct { float v[3]; int dry, want; const char* s; } D[] = {{{55, 44, 44}, 1, 0, "정상"}, {{58, 41, 49}, 1, 0, "17 K 낮음"}, {{58, 39, 47}, 1, 1, "출구가 19 K 낮음"}, {{58, 47, 39}, 1, 1, "화재가 19 K 낮음"}, {{49, 29, 30}, 1, 0, "입구가 50 °C 아래"}, {{58, 39, 47}, 0, 0, "마르기 전"}};
    for (int i = 0; i < 6; i++) { static float x[7]; memcpy(x, N23, sizeof x); memcpy(x, D[i].v, 12); begin(RG_NA); T = x; go(300, 1, 1); go(600000, 1, 0); const int r = o.hp.comp; w_dry = D[i].dry; go(300000, 1, 0); w_dry = 0; ck(D[i].s, safe_log.ntc_lock, r && safe_log.ntc_lock == D[i].want && (app_code(&o) == 12) == D[i].want); } }
#endif
  printf("저장되는 E12 와 데움 확인 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
