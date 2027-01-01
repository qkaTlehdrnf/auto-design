#include "selftest_gate.h"
#include "panel_cmd.h"
#include <stdio.h>
static int bad, n; static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격 %s\n", s); } }
static StGate g; static uint32_t t;
static uint8_t go(uint32_t ms, uint8_t idle, uint8_t combo, uint8_t svc) { uint8_t r = 0; for (uint32_t k = 0; k < ms; k += 50) { r = stg_step(&g, t, idle, combo && k == 0, svc, 0); t += 50; } return r; }
int main(void) {
  for (int w = 0; w < 2; w++) { t = w ? 0xFFFFFFFFu - 1500u : 1000u;   // 시계 넘침 포함
    stg_init(&g, 0); ck("버튼 없음", go(5000, 1, 0, 0) == STL_NONE); ck("서비스 버튼만", go(5000, 1, 0, 1) == STL_NONE); go(100, 1, 0, 0);
    ck("조합만: 일반", go(50000, 1, 1, 0) == STL_GENERAL); ck("조합만이면 E31 없음", stg_code(&g, 31) == 0 && stg_code(&g, 21) == 21); ck("짧게 누름", go(500, 1, 0, 1) == STL_GENERAL); go(100, 1, 0, 0);
    ck("조합+버튼", go(1500, 1, 0, 1) == STL_REFRIG && stg_code(&g, 31) == 31); ck("운전 시작하면 닫힘", go(50, 0, 0, 0) == STL_NONE && stg_code(&g, 31) == 0);
    stg_init(&g, 0); go(100, 1, 1, 1); ck("붙은 버튼", go(20000, 1, 0, 1) == STL_GENERAL);
    stg_init(&g, 0); go(61000, 1, 1, 0); ck("60 s 지남", go(5000, 1, 0, 1) == STL_GENERAL);
    stg_init(&g, 0); go(1000, 1, 1, 0); stg_module_replaced(&g); ck("일반 단계에서 모듈 교체 못 고름, 시작 가능", stg_start_ok(&g)); go(1500, 1, 0, 1); stg_module_replaced(&g); ck("모듈 교체: 시작 막음", !stg_start_ok(&g));
    stg_step(&g, t, 1, 0, 0, 1); stg_refrig_passed(&g); ck("닫힌 뒤 합격 처리 안 됨", !stg_start_ok(&g)); { uint8_t s = g.need_refrig; stg_init(&g, s); } ck("전원 껐다 켜도 유지", !stg_start_ok(&g));
    go(1000, 1, 1, 0); go(1500, 1, 0, 1); stg_refrig_passed(&g); ck("합격하면 시작 가능", stg_start_ok(&g)); }
#define M(s, d, e, x) stg_motion_step(&g, s, d, e, x)
  const uint8_t want[8] = { SI_TEST_FAN, SI_AUX_FAN, SI_TEST_PUMP, SI_TEST_DRUM, SI_TEST_HEATER, SI_TEST_COMP, SI_REF_MEASURE, SI_REFRIG_TEST }; t = 1000; stg_init(&g, 0); g.heater_fit = 1;
  ck("점검 전: 눌러도 안 돎", !M(0,1,0,0) && !M(1,1,0,0) && !stg_motion_next(&g)); go(50, 1, 1, 0); ck("점검을 연 순간 알림 (예약 지움, Wi-Fi 끔)", g.opened == 1); go(50, 1, 0, 0); ck("알림은 한 번", !g.opened);
  ck("점검을 열 때부터 눌린 버튼", !M(1,1,0,0) && !M(1,1,0,0)); { int r = 0; for (int k = 0; k < 2000; k++) r |= M(0,1,0,0); ck("누르지 않으면 안 돎", !r); }
  for (int lv = 0; lv < 2; lv++) { if (lv) { go(100, 1, 0, 0); go(1500, 1, 0, 1); ck("냉매 단계", g.level == STL_REFRIG); } int m = lv ? 8 : 6;
    for (int k = 0; k < m; k++) { ck("다음 차례", stg_motion_next(&g) == want[k]); M(0,1,0,0); ck("누름: 그 항목", M(1,1,0,0) == want[k] && M(0,1,0,0) == want[k]); ck("끝나면 멈춤", !M(0,1,1,0) && !M(0,1,0,0)); } ck("한 바퀴", stg_motion_next(&g) == want[0]); }
  M(0,1,0,0); M(1,1,0,0); ck("문 열면 멈춤, 닫아도 안 돎", !M(0,0,0,0) && !M(0,1,0,0)); ck("새로 누르면 같은 차례", M(1,1,0,0) == want[0]); ck("누른 채 문 여닫음: 안 돎", !M(1,0,0,0) && !M(1,1,0,0)); M(0,1,0,0); M(1,1,0,0); ck("정지 명령", !M(0,1,0,1) && !M(0,1,0,0));
  M(1,1,0,0); M(0,1,0,0); ck("도는 중 누름: 멈추고 다음", !M(1,1,0,0) && stg_motion_next(&g) == want[1]); M(0,1,0,0); M(1,1,0,0); go(50, 0, 0, 0); ck("점검을 나가면 0", !M(0,1,0,0));
  t = 1000; stg_init(&g, 0); go(50, 1, 1, 0); go(100, 1, 0, 0); go(1500, 1, 0, 1); g.comp_ban = 1; { int c = 0, r = 0; for (int k = 0; k < 40; k++) { M(0,1,0,0); uint8_t x = M(1,1,0,0); c |= x == SI_TEST_COMP || x == SI_REFRIG_TEST || stg_motion_next(&g) == SI_TEST_COMP; r |= x == SI_REF_MEASURE; } ck("E70 켜짐: 압축기 시험 두 가지는 안 돎, 나머지는 돎", !c && r); }
  t = 1000; stg_init(&g, 0); g.comp_ban = 0; go(50, 1, 1, 0); { uint8_t x = 0; for (int k = 0; k < 40 && x != SI_TEST_COMP; k++) { M(0,1,0,0); x = M(1,1,0,0); } ck("E70 꺼짐: 압축기 시험 돎", x == SI_TEST_COMP); g.comp_ban = 1; ck("도는 중 E70 이 켜지면 멈춤", !M(0,1,0,0) && !M(0,1,0,0)); }
  t = 1000; stg_init(&g, 0); go(50, 1, 1, 0); go(100, 1, 0, 0); go(1500, 1, 0, 1); { const uint8_t w6[7] = { SI_TEST_FAN, SI_AUX_FAN, SI_TEST_PUMP, SI_TEST_DRUM, SI_TEST_COMP, SI_REF_MEASURE, SI_REFRIG_TEST }; int ok = g.level == STL_REFRIG; for (int k = 0; k < 15; k++) { ok &= stg_motion_next(&g) == w6[k % 7]; M(0,1,0,0); ok &= M(1,1,0,0) == w6[k % 7]; M(0,1,1,0); } ck("히터 없는 판: 히터 시험만 건너뜀", ok); }
  t = 1000; stg_init(&g, 0xFF); ck("빈 EEPROM 은 막지 않음", stg_start_ok(&g));
  printf("점검 문지기 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
