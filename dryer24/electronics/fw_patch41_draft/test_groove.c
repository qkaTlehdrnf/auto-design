// 물통 골 출구 전극 (시제품만, 초안 34, 인증 307절). TANK_GROOVE 1 (세기만) 과 2 (멈춤) 로 따로 빌드. 가득 센서는 "안 참" 에 붙인 채 봄
#include "tank_h.inc"
static int pm_, cm_; static void ob(float s) { for (int i = 0; i < s * 20; i++) { go(.05f); pm_ += o.hp.pump; cm_ += o.hp.comp; } }
static int G(uint16_t* k) { return tk_groove_st(k); }
int main(void) { uint16_t k; const int S = TANK_GROOVE == 2;
  begin(); ob(120); ck("마른 채 2분: 그대로 돎", run_() && G(&k) == GR_DRY && !k);
  g_gr = .15f; ob(4.5f); g_gr = .5f; ob(1); g_gr = .15f; ob(4.5f); g_gr = .5f; ob(1); ck("젖음 4.5초씩 두 번은 안 셈", run_() && G(&k) == GR_DRY && !k);
  g_gr = .34f; ob(60); ck("결로 막 (1.7 V) 은 마름으로 봄", run_() && G(&k) == GR_DRY && !k);
  g_gr = 1; ob(20); ck("선 끊김: 안 멈추고 2 로 보임", run_() && G(&k) == GR_OPEN && !k); g_gr = NAN; ob(1); ck("  값 없음도 2", run_() && G(&k) == GR_OPEN); g_gr = .5f; ob(1);
  smp = 1; ob(1.5f); g_gr = .15f; ob(4.7f); ck("젖은 지 5초 전", run_()); ob(.6f); ck(S ? "5초 이어 젖음: H02, 압축기와 펌프 끔" : "5초 이어 젖음: 세기만 하고 돎", S ? o.hp.state == ST_PAUSE_TANK && app_code(&o) == C_TANK && !o.hp.comp && !o.hp.pump : run_()); ck("  한 번 셈", G(&k) == GR_WET && k == 1);
  if (S) {
    pm_ = cm_ = 0; ob(60); ck("  물받이가 높아도 60초 동안 펌프·압축기 안 돎", !pm_ && !cm_ && G(&k) == GR_WET && k == 1);
    smp = 0; g_gr = .5f; ob(10); ck("  전극이 말라도 저절로 안 풀림", o.tank == 1); pm_ = cm_ = 0; for (int i = 0; i < 3; i++) { press(); ob(5); } ck("  시작 세 번에도 안 돎", !pm_ && !cm_);
    D = 0; ob(2); D = 1; ob(2); press(); ob(20); ck("  문을 열었다 닫고 시작해도 안 돎", !pm_ && !cm_);
    out_ = 1; ob(3); out_ = 0; smp = 0; ob(3); press(); ob(60); ck("물통을 빼서 비우고 끼우면 돎", run_());
    g_gr = .15f; ob(6); ck("다시 젖으면 다시 H02", app_code(&o) == C_TANK); out_ = 1; ob(3); out_ = 0; ob(6); ck("  젖은 채 다시 끼우면 5초 뒤 다시 가득", o.tank == 1);
    power(); ob(6); ck("  전원을 껐다 켜도 젖어 있으면 5초 뒤 가득", o.tank == 1); g_gr = .02f; power(); ob(6); ck("선 단락은 젖음과 같음", o.tank == 1);
  } else { smp = 0; ob(120); ck("  젖은 채 2분 더: 안 멈춤", run_()); ck("  횟수 1", G(&k) == GR_WET && k == 1); g_gr = .5f; ob(1); g_gr = .15f; ob(6); G(&k); ck("  말랐다 다시 젖으면 2", k == 2); }
  printf("물통 골 전극 시험 (%s) %d, 불합격 %d\n", S ? "멈춤" : "세기만", n, bad); return bad != 0; }
