#include "comp_guard.h"
#include <stdio.h>
#include <math.h>
static int n, bad; static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격 %s\n", s); } }
static CompGuard g; static int go(int ms, float c, int tn, int f) { int r = 0; for (int k = 0; k < ms; k++) r = comp_guard_1ms(&g, c, (uint8_t)tn, (uint8_t)f); return r; }
int main(void) {
  g = (CompGuard){0}; ck("켜질 때 지령이 이미 있음: 안 돎 + 알림", !go(5000, 45, 0, 0) && comp_guard_flag(&g, 45)); ck("지령 0 이 짧으면 안 풀림", !go(150, 0, 0, 0) && !go(1000, 45, 0, 0)); go(200, 0, 0, 0); ck("지령 0 이면 알림 꺼짐", !comp_guard_flag(&g, 0)); ck("기동", go(3000, 45, 0, 0)); ck("운전", go(10000, 45, 1, 0) && !comp_guard_flag(&g, 45));
  ck("회전 잃음", !go(1, 45, 0, 0) && comp_guard_flag(&g, 45)); ck("다시 도는 듯 보여도 안 돎", !go(200000, 45, 1, 0)); go(300, 0, 0, 0); go(3000, 45, 0, 0); go(100, 45, 1, 0); ck("전류 차단 1 ms", !go(1, 45, 1, 1) && !go(1000, 45, 1, 0)); go(300, 0, 0, 0); ck("기동 실패 8 s", go(7900, 45, 0, 0) && !go(200, 45, 0, 0) && comp_guard_flag(&g, 45));
  go(300, 0, 0, 0); ck("고장이 남은 채 지령", !go(10, 45, 0, 1) && comp_guard_flag(&g, 45)); go(300, 0, 0, 0); ck("NaN 지령: 안 돎", !go(100, NAN, 1, 0)); go(300, 0, 0, 0); go(3000, 45, 0, 0); go(10, 45, 1, 0); ck("정상 정지는 알림 없음", !go(1, 0, 1, 0) && !comp_guard_flag(&g, 0) && go(10, 45, 0, 0));
  go(300, 0, 0, 0); go(3000, 45, 0, 0); go(100, 45, 1, 0); ck("입력 끊김만으로는 안 멈춤", go(40, 45, 1, CG_F_IN_LOW)); go(1, 45, 1, CG_F_IN_LOW | CG_F_FAULT); ck("전원 까닭", comp_guard_flag(&g, 45) == 2); go(5000, 45, 0, 1); ck("까닭은 풀릴 때까지 그대로", comp_guard_flag(&g, 45) == 2);
  go(300, 0, 0, 0); go(3000, 45, 0, 0); go(100, 45, 1, 0); go(1, 45, 1, CG_F_IN_LOW); go(501, 45, 1, 0); go(1, 45, 0, 0); ck("끊김에서 0.5 s 지난 멈춤은 까닭 모름", comp_guard_flag(&g, 45) == 1); go(300, 0, 0, 0); go(3000, 45, 0, 0); go(1, 45, 1, CG_F_FAULT); ck("입력이 멀쩡한 버스 저전압은 고장 쪽", comp_guard_flag(&g, 45) == 1);
  g = (CompGuard){0}; go(5, 45, 0, 0); ck("칩 재시작은 까닭 모름", comp_guard_flag(&g, 45) == 1);
  static CompSnap s; g = (CompGuard){0}; s = (CompSnap){0};
#define S(ms, c, tn, f, hz, i, v) for (int k = 0; k < (ms); k++) { comp_guard_1ms(&g, c, tn, f); comp_snap_1ms(&s, &g, hz, i, v); }
  S(10, 45, 0, 0, 0, 0, 0); ck("재시작 기록: 앞 값 모름", s.why == CS_RESTART && s.r_vbus == 0 && s.id == 1); S(300, 0, 0, 0, 0, 0, 380); S(3000, 45, 0, 0, 20, 5, 380); S(5000, 45, 1, 0, 45, 6, 375); ck("도는 동안 기록 없음", s.id == 1);
  S(150, 45, 1, 0, 45, 6, 375); S(20, 45, 1, 0, 90, 14, 371); S(1, 45, 0, 0, 3, 2, 382); ck("탈조: 흐트러지기 앞 회전수, 가장 큰 전류, 가장 낮은 버스", s.why == CS_STALL && s.r_hz == 45 && s.r_amp == 14 && s.r_vbus == 371 && s.left == 10); S(5000, 45, 0, 0, 0, 0, 380); ck("한 번만 기록", s.id == 2 && s.r_hz == 45);
  S(300, 0, 0, 0, 0, 0, 380); S(3000, 45, 0, 0, 20, 5, 380); S(500, 45, 1, 0, 45, 6, 375); S(1, 45, 1, CG_F_OC, 45, 22, 370); ck("과전류", s.why == (CS_OC | CS_OC_BIT) && s.r_amp == 22 && comp_guard_flag(&g, 45) == 1); S(300, 0, 0, 0, 0, 0, 380); S(3000, 45, 0, 0, 20, 5, 380); S(1, 45, 1, CG_F_IN_LOW | CG_F_OC, 45, 22, 200); ck("끊김 중 과전류: 전원으로 세되 과전류 표시", s.why == (CS_POWER | CS_OC_BIT) && comp_guard_flag(&g, 45) == 2);
  S(300, 0, 0, 0, 0, 0, 380); S(3000, 45, 0, 0, 20, 5, 380); S(1, 45, 1, CG_F_FAULT, 45, 5, 150); ck("15 V·버스 상실", s.why == CS_SUPPLY); S(300, 0, 0, 0, 0, 0, 380); S(8100, 45, 0, 0, 10, 9, 380); ck("기동 실패", s.why == CS_START); S(300, 0, 0, 0, 0, 0, 380); { int id = s.id; S(3000, 45, 0, 0, 20, 5, 380); S(500, 45, 1, 0, 45, 5, 380); S(500, 0, 1, 0, 45, 5, 380); ck("정상 정지는 기록 없음", s.id == id); }
  printf("압축기 멈춤 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
