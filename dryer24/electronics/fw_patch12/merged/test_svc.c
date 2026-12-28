#include "svc_codes.h"
#include <stdio.h>
#include <string.h>
static int bad, n; static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격 %s\n", s); } }
static SvcView v; static char t[4]; static const char* press(const SvcIn* i) { svc_view_step(&v, i, 1, 1); svc_view_step(&v, i, 1, 1); svc_view_step(&v, i, 1, 0); svc_view_text(&v, t); return t; }
int main(void) { SvcIn i; memset(&i, 0, sizeof i); memset(&v, 0, sizeof v); svc_view_step(&v, &i, 0, 1); svc_view_text(&v, t); ck("닫힘", !t[0]);
  svc_view_step(&v, &i, 1, 1); svc_view_text(&v, t); ck("없으면 n00", !strcmp(t, "n00")); svc_view_step(&v, &i, 1, 0); ck("없을 때 눌러도 n00", !strcmp(press(&i), "n00"));
  i.preheat_ban = i.discharge_warn = i.e50 = 1; svc_view_step(&v, &i, 1, 0); svc_view_text(&v, t); ck("개수 n03", !strcmp(t, "n03")); for (int k = 0; k < 10000; k++) svc_view_step(&v, &i, 1, 0); svc_view_text(&v, t); ck("저절로 안 넘어감", !strcmp(t, "n03"));
  ck("순서", !strcmp(press(&i), "E74") && !strcmp(press(&i), "E50") && !strcmp(press(&i), "E70") && !strcmp(press(&i), "n03")); press(&i); i.e50 = 0; svc_view_step(&v, &i, 1, 0); svc_view_text(&v, t); ck("보는 중 바뀌면 개수부터", !strcmp(t, "n02"));
  memset(&i, 1, sizeof i); svc_view_step(&v, &i, 1, 0); svc_view_text(&v, t); ck("모두 켜짐 n14", !strcmp(t, "n14")); const char* w[] = {"E74","E50","E31","E35","E37","E39","E49","E44","E45","E70","E71","E72","E73","E75","n14"}; int e = 0; for (int k = 0; k < 15; k++) e += strcmp(press(&i), w[k]) != 0; ck("전체 순서", !e);
  e = 0; for (int c = 0; c < 256; c++) e += code_customer_ok((uint8_t)c) != !(c >= 70 && c <= 79); ck("70~79 는 고객에게 안 나감", !e);
  printf("서비스 코드 보기 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
