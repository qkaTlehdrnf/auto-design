#include "press.h"
#include <stdio.h>
#include <math.h>
static int bad, n; static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격 %s\n", s); } }
#define NEAR(a, b) (fabsf((a) - (b)) < 0.05f)
int main(void) { Press p; int w = 0;
  #define RUN(s, ack, k, live) for (int i = 0; i < (s); i++) { press_step_1s(&p, ack, (live) ? i + 1 : 77, k); if (p.save_req) { p.save_req = 0; w++; } }
  press_init(&p, 0, 0); ck("센서 읽기 전: 해수면, 필터 쉼", NEAR(press_use(&p), 101.3f) && !press_filter_ok(&p));
  RUN(3600, 1, 84.5f, 1); ck("1,500 m", NEAR(press_use(&p), 84.5f) && press_filter_ok(&p) && !p.fault && w == 1);
  RUN(4, 0, 0, 1); ck("짧은 끊김", !p.fault); RUN(2, 0, 0, 1); ck("응답 없음: 마지막 값", p.fault && NEAR(press_use(&p), 84.5f) && press_filter_ok(&p)); RUN(20, 1, 84.6f, 1); ck("되살아남", !p.fault && w == 1);
  press_init(&p, 84.5f, 1); RUN(10, 0, 0, 1); ck("켤 때부터 고장: 저장값", p.fault && NEAR(press_use(&p), 84.5f) && press_filter_ok(&p));
  press_init(&p, 84.5f, 1); w = 0; RUN(60, 1, 101.0f, 1); ck("이사: 새 값 저장 한 번", NEAR(p.saved, 101.0f) && w == 1);
  press_init(&p, 101.0f, 1); w = 0; RUN(60, 1, 101.3f, 1); ck("작은 날씨 변화는 안 씀", w == 0);
  press_init(&p, 90.0f, 1); RUN(119, 1, 70.0f, 0); ck("굳음 전", !p.fault); RUN(5, 1, 70.0f, 0); ck("값이 굳음", p.fault); 
  press_init(&p, 0, 0); RUN(10, 1, 120.0f, 1); ck("범위 밖", p.fault && NEAR(press_use(&p), 101.3f) && !press_filter_ok(&p)); press_init(&p, 0, 0); RUN(10, 1, NAN, 1); ck("NaN", p.fault);
  press_init(&p, NAN, 1); ck("저장값 깨짐", !press_filter_ok(&p) && NEAR(press_use(&p), 101.3f));
  printf("대기압 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
