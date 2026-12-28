#include "svc_codes.h"
#include <stdio.h>
#include <string.h>
static int bad, n; static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격 %s\n", s); } }
static SvcView v; static char t[4]; static const char* press(const SvcIn* i) { svc_view_step(&v, i, 1, 1); svc_view_step(&v, i, 1, 1); svc_view_step(&v, i, 1, 0); svc_view_text(&v, t); return t; }
int main(void) { SvcIn i; memset(&i, 0, sizeof i); memset(&v, 0, sizeof v); svc_view_step(&v, &i, 0, 1); svc_view_text(&v, t); ck("닫힘", !t[0]);
  svc_view_step(&v, &i, 1, 1); svc_view_text(&v, t); ck("없으면 n00", !strcmp(t, "n00")); svc_view_step(&v, &i, 1, 0); ck("없을 때 눌러도 n00", !strcmp(press(&i), "n00"));
  i.preheat_ban = i.discharge_warn = i.e50 = 1; svc_view_step(&v, &i, 1, 0); svc_view_text(&v, t); ck("개수 n03", !strcmp(t, "n03")); for (int k = 0; k < 10000; k++) svc_view_step(&v, &i, 1, 0); svc_view_text(&v, t); ck("저절로 안 넘어감", !strcmp(t, "n03"));
  ck("순서", !strcmp(press(&i), "E74") && !strcmp(press(&i), "E50") && !strcmp(press(&i), "E70") && !strcmp(press(&i), "n03")); press(&i); i.e50 = 0; svc_view_step(&v, &i, 1, 0); svc_view_text(&v, t); ck("보는 중 바뀌면 개수부터", !strcmp(t, "n02"));
  memset(&i, 0, sizeof i); i.e31 = 2; svc_view_step(&v, &i, 0, 0); svc_view_step(&v, &i, 1, 0); svc_view_text(&v, t); { int e = strcmp(t, "n01") != 0; e += strcmp(press(&i), "E31") != 0; e += strcmp(press(&i), "c02") != 0; ck("E31 뒤에 c02 (자가 점검의 냉매 부족)", !e); } svc_view_step(&v, &i, 0, 0);
  memset(&i, 1, sizeof i); i.stop_ok = 0; svc_view_step(&v, &i, 1, 0); svc_view_text(&v, t); ck("모두 켜짐 n16", !strcmp(t, "n16")); const char* w[] = {"E74","E50","E31","c01","E35","E52","E37","E39","E49","E44","E45","E53","E70","E71","E72","E73","E75","n16"}; int e = 0; for (int k = 0; k < 17; k++) e += strcmp(press(&i), w[k]) != 0; ck("전체 순서", !e);
  memset(&i, 0, sizeof i); HpLog g; memset(&g, 0, sizeof g); svc_stop_in(&i, &g); ck("기록 없음", !i.stop_ok); i.e37 = i.preheat_ban = 1; svc_view_step(&v, &i, 1, 0); ck("기록 없으면 까닭 화면 없음", !strcmp(press(&i), "E37") && !strcmp(press(&i), "E70") && !strcmp(press(&i), "n02"));
  static const struct { uint8_t why; const char* w[6]; } S[] = {{7, {"E37","c07","E70","n02"}}, {71, {"E37","c07","u1","E70","n02"}}, {129, {"E37","c01","o1","E70","n02"}}, {199, {"E37","c07","o1","u1","E70","n02"}}, {11, {"E37","c11","E70","n02"}}, {0, {"E37","c00","E70","n02"}}};
  for (int k = 0; k < 6; k++) { g.comp_rec_i = (uint8_t)(k % 5); g.comp_rec[(k + 4) % 5] = (CompRec){S[k].why, 45, 60, 380}; svc_stop_in(&i, &g); svc_view_step(&v, &i, 1, 0); svc_view_text(&v, t); int b = strcmp(t, "n02") != 0; for (int j = 0; j < 6 && S[k].w[j]; j++) b += strcmp(press(&i), S[k].w[j]) != 0; ck("까닭과 표시를 나눠 보임", !b); }
  i.e37 = 0; svc_view_step(&v, &i, 1, 0); svc_view_text(&v, t); ck("압축기 코드가 꺼지면 지난 까닭은 안 보임", !strcmp(t, "n01") && !strcmp(press(&i), "E70") && !strcmp(press(&i), "n01")); i.e52 = i.e39 = 1; svc_view_step(&v, &i, 1, 0); ck("둘이면 까닭은 한 번", !strcmp(press(&i), "E52") && !strcmp(press(&i), "c00") && !strcmp(press(&i), "E39") && !strcmp(press(&i), "E70"));
  memset(&i, 255, sizeof i); i.e31 = 1; svc_view_step(&v, &i, 1, 0); for (int k = 0; k < 40; k++) press(&i); ck("가득 차도 넘치지 않음", v.all == SVC_LIST);
  e = 0; for (int c = 0; c < 256; c++) e += code_customer_ok((uint8_t)c) != !(c >= 70 && c <= 79); ck("70~79 는 고객에게 안 나감", !e);
  printf("서비스 코드 보기 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
