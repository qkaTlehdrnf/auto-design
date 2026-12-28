#include "cal_store.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
static int bad, n; static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격 %s\n", s); } }
int main(void) { CalRec a = { CAL_FACTORY, 1, 123456789u, 1.0432f, 0, 1702.5f, 2840.2f, .95f, .93f }, b = a, u, x; uint8_t A[CAL_LEN], B[CAL_LEN], E[CAL_LEN], Z[CAL_LEN]; memset(E, 0xFF, CAL_LEN); memset(Z, 0, CAL_LEN); cal_pack(A, &a);
  ck("왕복", cal_unpack(A, &u) && fabsf(u.flow_gain-a.flow_gain) < 1e-4f && fabsf(u.ref_cool-1702.5f) < .1f && fabsf(u.ref_still-2840.2f) < .1f && u.unit == a.unit);
  ck("같음", cal_sync(A, A, &u) == CAL_OK && fabsf(cal_flow_gain(&u)-1.0432f) < 1e-4f && cal_ke_gain(&u) == 1);
  ck("주 기판 교체: 조작 기판에서 복원", cal_sync(E, A, &u) == CAL_COPY_TO_MAIN && u.unit == a.unit && fabsf(cal_flow_gain(&u)-1.0432f) < 1e-4f); ck("조작 기판 교체", cal_sync(A, E, &u) == CAL_COPY_TO_PANEL && u.unit == a.unit);
  ck("둘 다 새것", cal_sync(E, E, &u) == CAL_NONE && cal_flow_gain(&u) == 1 && cal_ke_gain(&u) == 1 && u.ref_cool == 0); ck("0 으로 찬 기판", cal_sync(Z, Z, &u) == CAL_NONE);
  ck("조작 기판 통신 없음", cal_sync(A, NULL, &u) == CAL_OK && cal_sync(E, NULL, &u) == CAL_NONE);
  int e1 = 0, e2 = 0; for (int i = 0; i < 256; i++) { memcpy(B, A, CAL_LEN); B[i/8] ^= (uint8_t)(1u << (i%8)); e1 += cal_unpack(B, &x); e2 += cal_sync(B, A, &u) != CAL_COPY_TO_MAIN; e2 += cal_sync(A, B, &u) != CAL_COPY_TO_PANEL; e2 += cal_sync(B, E, &u) != CAL_NONE; } ck("한 비트 깨짐 256", !e1 && !e2);
  b.unit = 777; cal_pack(B, &b); ck("다른 제품에서 쓰던 기판: 쓰지도 덮지도 않음", cal_sync(A, B, &u) == CAL_CONFLICT && cal_flow_gain(&u) == 1 && u.ref_cool == 0);
  b = a; b.seq = 2; b.ref_cool = 1750; cal_pack(B, &b); ck("같은 제품: 주 기판이 이김 (조작 기판 번호가 더 커도)", cal_sync(A, B, &u) == CAL_COPY_TO_PANEL && u.seq == 1 && cal_sync(B, A, &u) == CAL_COPY_TO_PANEL && u.seq == 2); b.flow_gain = 1.13f; cal_pack(B, &b); ck("정상품에 없는 계수 거절", cal_sync(E, B, &u) == CAL_NONE); b.flow_gain = 1.10f; b.kind = 9; cal_pack(B, &b); ck("모르는 종류 거절", cal_sync(E, B, &u) == CAL_NONE);
  ck("현장: 토크 상수 안 쟀으면 거절", !cal_field(&x, 5, 0, .95f, 0, 1700, .95f, 2800, .93f, 0)); ck("현장: 범위 밖 거절", !cal_field(&x, 5, 0, 1.3f, 1, 1700, .95f, 2800, .93f, 0) && !cal_field(&x, 5, 0, .95f, 1, NAN, .95f, 2800, .93f, 0));
  ck("현장 값", cal_field(&x, 5, 0, .95f, 1, 1700, .95f, 2800, .93f, 0) && x.kind == CAL_FIELD && cal_flow_gain(&x) == 1 && fabsf(cal_ke_gain(&x)-.95f) < 1e-4f); cal_pack(A, &x); ck("현장 값도 왕복", cal_unpack(A, &u) && u.kind == CAL_FIELD);
  ck("송풍기 교체 기록", cal_field(&x, 5, 3, 1.05f, 1, 1700, .95f, 2800, .93f, 1) && x.kind == CAL_FIELD_BLOWER && x.seq == 4 && cal_ke_gain(&x) == 1.05f); ck("송풍기 교체 확인 표시, 제어에는 안 씀", cal_ke_gain(&a) == 1 && cal_ke_jump(&a, .9f, 1.1f, 5) && !cal_ke_jump(&a, 1, 1.05f, 5) && !cal_ke_jump(&a, 0, 1.1f, 5) && !cal_ke_jump(&a, .9f, 1.1f, 0) && !cal_ke_jump(&x, .9f, 1.1f, 5));
  { uint8_t o[CAL_LEN], C1[CAL_LEN], C2[CAL_LEN]; CalRec p = { CAL_FACTORY, 1, 11, 1.02f, 0, 1700, 2800, .95f, .93f }, s = p; s.unit = 22; s.flow_gain = .97f; cal_pack(C1, &p); cal_pack(C2, &s); uint8_t st = cal_sync(C1, C2, &u);
    ck("다르면 자체 측정값", st == CAL_CONFLICT && cal_run_ke(&u, .96f, 3) == .96f && cal_run_ke(&u, .96f, 0) == 1 && cal_run_ke(&u, NAN, 3) == 1);
    ck("기사가 고름", cal_choose(2, C1, C2, o) && cal_sync(o, o, &u) == CAL_OK && u.unit == 22 && !cal_choose(3, C1, C2, o) && !cal_choose(1, E, C2, o) && !cal_choose(2, C1, NULL, o));
    ck("공장 값이면 자체 측정값을 안 섞음", cal_run_ke(&u, .96f, 9) == 1); s = p; ck("송풍기 교체 기록", cal_blower_changed(&s, p.unit, p.seq)); cal_pack(C2, &s);
    ck("주 기판에만 쓰고 전원 끊김 쓰고 전원 끊김: 옛 계수가 안 살아남", cal_sync(C2, C1, &u) == CAL_COPY_TO_PANEL && u.kind == CAL_PENDING && u.ref_cool == 0 && cal_flow_gain(&u) == 1 && cal_run_ke(&u, .96f, 2) == .96f);
    ck("조작 기판이 비어도", cal_sync(C2, E, &u) == CAL_COPY_TO_PANEL && u.kind == CAL_PENDING);
    ck("그 뒤 현장 값", cal_field(&x, p.unit, s.seq, .96f, 1, 1700, .95f, 2800, .93f, 1)); cal_pack(C1, &x); ck("현장 값이 이김", cal_sync(C1, C2, &u) == CAL_COPY_TO_PANEL && u.kind == CAL_FIELD_BLOWER);
    p.ke_gain = .95f; cal_pack(C1, &p); ck("공장 기록에 자체 보정 값이 섞이면 거절", !cal_unpack(C1, &u)); cal_sync(E, E, &u); ck("둘 다 없으면 빈 채", u.kind == 0 && u.unit == 0); }
  { CalRec r = { CAL_FACTORY, 1, 11, 1, 0, 1700, 2800, .95f, .93f }; uint32_t s = 3; int fp = 0, hit = 0, N = 20000; for (int i = 0; i < N; i++) { float z[3]; for (int k = 0; k < 3; k++) { s = s*1664525u + 1013904223u; z[k] = (float)(s >> 8)/8388608.f - 1; } float kt = 1 + .05f*z[0], ex = 1.06f + .48f*((float)(i%11)/10.f); r.flow_gain = powf(kt, ex)*(1 + .03f*z[1]); if (r.flow_gain > 1.11f || r.flow_gain < .89f) continue; float m = kt*(1 + .027f*z[2]); fp += cal_flow_suspect(&r, 1, m, 3, 285); r.flow_gain = kt > 1 ? .90f : 1.10f; hit += cal_flow_suspect(&r, 1, m, 3, 285); }
    printf("되살린 계수: 정상인데 의심 %.2f %%, 크게 틀린 계수를 잡음 %.0f %%\n", 100.f*(float)fp/(float)N, 100.f*(float)hit/(float)N); ck("거짓 의심 2 % 아래 (편차를 고르게 퍼진 것으로 본 어림 1.2 %)", fp < N/50); ck("크게 틀린 계수는 거의 다 잡음", hit > N*9/10);
    r.flow_gain = .9f; ck("주 기판 자기 계수·자료 부족은 안 봄", !cal_flow_suspect(&r, 0, 1.1f, 9, 285) && !cal_flow_suspect(&r, 1, 1.1f, 2, 285) && !cal_flow_suspect(&r, 1, NAN, 9, 285)); }
  printf("보정 저장 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
