// 기판을 바꿨을 때 공장 보정값이 되살아나는지, 짝 표식·냉매 점검은 그대로 걸리는지 (41판 초안 18)
#include "cal_link.h"
#include "panel_cmd.h"
#include "nv_lock.h"
#include "ref_meas.h"
#include "app_nv.h"
#include "codes.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
static int n, bad; static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격: %s\n", s); } }
static uint8_t F[NV_SIZE]; static long left = -1; static int tick(void) { if (left < 0) return 1; if (!left) return 0; left--; return 1; }
static void frd(uint16_t a, void* p, uint16_t m) { memcpy(p, F + a, m); }
static uint8_t fer(uint16_t a) { for (unsigned i = 0; i < NV_BLOCK; i += 8) { if (!tick()) return 0; memset(F + a + i, 0xFF, 8); } return 1; }
static uint8_t fwr(uint16_t a, const void* p, uint16_t m) { for (uint16_t i = 0; i < m; i++) { if (!tick()) return 0; F[a + i] &= ((const uint8_t*)p)[i]; } return 1; }
static const NvIo IO = {frd, fer, fwr};
static uint8_t P[CL_LEN]; static int pbad, wr;   // 조작 기판의 플래시. pbad: 쓰기가 안 먹음
static CalLink L; static SvcMenu M; static PLock K;
static void link(int k, uint32_t pw) { uint8_t o[CL_LEN]; while (k--) { const PanelCtx x = { .idle = 1, .cal_waiting = cl_waiting(&L) }; if (panel_cmd_ok(&x, PC_CAL_COPY, P, CL_LEN)) cl_rx(&L, P, 1); if (cl_tx(&L, pw, o)) { wr++; if (!pbad) memcpy(P, o, CL_LEN); } } }
static void boot(void) { memset(&K, 0, sizeof K); svm_init(&M, &IO, &K); cl_init(&L, &IO, &M); wr = 0; }
static void setp(const CalRec* r, uint32_t q) { memset(P, 0xFF, sizeof P); if (r) cal_pack(P, r); for (int i = 0; i < 4; i++) P[32 + i] = (uint8_t)(q >> (8 * i)); }
static const char* msn;   // 주 기판에 적힌 일련번호
static void setm(const CalRec* r, uint32_t q) { memset(F, 0xFF, sizeof F); if (msn) { NvBoard b; memset(&b, 0, sizeof b); strcpy(b.sn, msn); nv_save(&IO, NV_BOARD, 1, &b, sizeof b); } if (r) { uint8_t f[CAL_LEN]; cal_pack(f, r); nv_save(&IO, NV_CAL, 1, f, CAL_LEN); } if (q) { PLock p = {1, q}; uint8_t f[PLOCK_LEN]; plock_pack(f, &p); nv_save(&IO, NV_PLOCK, 1, f, sizeof f); } memset(&hp_log, 0, sizeof hp_log); }
static void setsn(const char* x) { NvBoard b; if (nv_load(&IO, NV_BOARD, 1, &b, sizeof b) != NV_OK) memset(&b, 0, sizeof b); memset(b.sn, 0, sizeof b.sn); strcpy(b.sn, x); nv_save(&IO, NV_BOARD, 1, &b, sizeof b); }   // 기사가 일련번호를 명판대로 고침
static int mainis(const CalRec* r) { uint8_t f[CAL_LEN], g[CAL_LEN]; cal_pack(g, r); return nv_load(&IO, NV_CAL, 1, f, CAL_LEN) == NV_OK && !memcmp(f, g, CAL_LEN); }
static int panis(const CalRec* r) { uint8_t g[CAL_LEN]; cal_pack(g, r); return !memcmp(P, g, CAL_LEN); }
// 서비스 메뉴의 기준 회전수 항목을 실제 문지기로 열고 재 봄. 송풍기 모형: 깨끗 2,468 (드럼 멈춤), 식힘 2,030, 끄면 모터 칩이 토크 상수를 잼
static RefMeas R; static int noke, unsteady, opendoor, kes;
static int measure(float still, uint32_t unit) { StGate g; RfIn in; RfOut o; uint32_t t = 1000; float rpm = 0; int press = 0, got = 0; uint16_t runs = 0; memset(&o, 0, sizeof o); stg_init(&g, 0); rf_init(&R); kes = 0;
  stg_step(&g, t, 1, 1, 0, 0); for (int i = 0; i < 60; i++) stg_step(&g, t += 50, 1, 0, i > 5, 0); if (g.level != STL_REFRIG) return -1;
  for (int i = 0; i < 20 && stg_motion_next(&g) != SI_REF_MEASURE; i++) { stg_motion_step(&g, 0, 1, 0, 0); stg_motion_step(&g, 1, 1, 0, 0); stg_motion_step(&g, 0, 1, 1, 0); }
  if (stg_motion_next(&g) != SI_REF_MEASURE) return -2;
  for (int k = 0; k < 6 * 60 * 20; k++) { t += 50; const uint8_t door = !(opendoor && k > 60 * 20); const uint8_t it = stg_motion_step(&g, (uint8_t)(press = k > 2 && k < 8), door, o.end, 0);
    const float want = o.fan_pct > 80 ? still : o.fan_pct > 0 ? still * .8225f : 0, was = rpm; rpm += (want - rpm) * .02f; if (unsteady) rpm += want * .05f * sinf((float)k * .0035f) * .02f * 8; if (was > 300 && rpm <= 300 && !want && !noke) { runs++; kes++; }
    memset(&in, 0, sizeof in); in.t_ms = t; in.on = it == SI_REF_MEASURE; in.door_ok = door; in.press_ok = 1; in.rpm = rpm; in.kpa = 101.3f; in.t_air = 25; in.ke_gain = .97f; in.ke_runs = runs; in.unit = unit; rf_step(&R, &in, &L.use, &o);
    if (o.end) got = R.st == RF_OK ? cl_write(&L, &R.rec) : 0; if (o.end) { (void)press; return got; } if (k > 200 && !it) return 0; } return -3; }
// 필터 판정이 다시 사는지: 끝까지 말리는 운전 셋을 식힘 회전수 +k 로 돌림. +9 % 면 H01, 기준이 없으면 절대 안 뜸 (상한 아래의 회전수만 씀)
static int filter_lives(float k) { const HpLog keep = hp_log; int w = 0;
  for (int n3 = 0; n3 < 3; n3++) { HpCtrl c; HpIn in; HpOut o; float moist = 40; memset(&o, 0, sizeof o); hp_init(&c, PRG_COTTON);
    for (uint32_t t = 0; t < 3u * 3600000u; t += 200) { memset(&in, 0, sizeof in); in.t_ms = t; in.t_drum_in = 55; in.t_cond = in.t_hs = 50; in.t_dis = 60; in.v_in = 230; in.t_amb = 23; in.t_drum_out = 40; in.filter_in = 1; in.hp_switch_ok = 1; in.door_closed = in.door2 = !(t >= 1000 && t < 3000); in.start_pressed = t >= 5000 && t < 6000; if (o.comp) moist -= .04f; if (moist < -1) moist = -1; in.moist_pct = moist;
      in.fan_rpm = !o.fan_pct ? 0.f : o.state == ST_COOL ? 2030.f * k : 2500.f; hp_step(&c, &in, &o); if (o.state == ST_DONE) { w = o.warn_filter; break; } } } hp_log = keep; return w; }
static int codes(void) { SvcIn s; memset(&s, 0, sizeof s); cl_codes(&L, &s, 1.0f, 0); return s.cal_differ ? 71 : s.cal_none ? 72 : 0; }
#define SA "DK272330147J"
static char SB[13];
int main(void) {
  for (uint32_t u = cl_unit(SA) + 50031u; !cl_unit_sn(u, SB); u++) { }
  const CalRec A = { CAL_FACTORY, 1, cl_unit(SA), 1.043f, 0, 2030, 2468, 1.08f, 1.07f }, B = { CAL_FACTORY, 1, cl_unit(SB), .97f, 0, 1990, 2410, 1.08f, 1.07f };
  { char o[CL_SN]; int bad2 = 0; uint32_t seen = 0; for (uint32_t u = 1; u < 540000000u; u += 104729u) if (cl_unit_sn(u, o)) { seen++; bad2 += cl_unit(o) != u; } ck("일련번호와 번호가 서로 바뀜", seen > 4000 && !bad2 && cl_unit_sn(cl_unit(SA), o) && !strcmp(o, SA)); ck("틀린 번호는 0", cl_unit("DK272330147K") == 0 && !cl_unit_sn(0, o) && !cl_unit_sn(0xFFFFFFFEu, o)); }
  msn = SA;
  setm(&A, 77); setp(&A, 77); boot(); link(5, 0); ck("그대로: 쓰기 없음, 기준 들어감", L.res == CAL_OK && !wr && !cl_waiting(&L) && hp_log.fan_ref_still == 2468 && fabsf(cal_flow_gain(&L.use) - 1.043f) < 1e-4f && !M.g.need_refrig);
  hp_log.cool_hi_n = 2; boot(); link(3, 0); ck("다시 켜도 필터 횟수를 안 지움", hp_log.cool_hi_n == 2);
  // 주 기판만 새것
  setm(0, 0); setp(&A, 77); boot(); ck("답이 오기 전에는 값 없음", L.use.kind == 0); link(5, 0); ck("주 기판 교체: 저절로 되살아남", mainis(&A) && L.restored && L.res == CAL_OK && hp_log.fan_ref_cool == 2030 && !wr);
  ck("짝 표식은 안 복사, 예열은 그대로 금지", K.pair == 0 && !K.free); boot(); link(3, 0); ck("다음 켤 때 그대로", L.res == CAL_OK && !L.restored && hp_log.fan_ref_cool == 2030);
  // 주 기판이 바뀐 것은 짝 판정이 따로 봄
  setm(0, 55); setp(&A, 77); boot(); link(5, 0); ck("중고 주 기판 (짝 다름): 기록은 되살아나도 냉매 점검까지 막음", mainis(&A) && M.g.need_refrig && !stg_start_ok(&M.g));
  // 조작 기판만 새것
  setm(&A, 77); setp(0, 0); boot(); link(6, 0); ck("조작 기판 교체: 명판 확인 전에는 안 씀", codes() == 71 && !wr && hp_log.fan_ref_still == 0); { char o[CL_SN]; ck("주 기판의 번호가 보임", cl_sn(&L, 1, o) && !strcmp(o, SA) && !cl_sn(&L, 2, o)); } ck("확인", cl_pick(&L, 1)); link(6, 0); ck("조작 기판 교체: 사본이 써짐", panis(&A) && wr == 1 && !cl_waiting(&L) && L.res == CAL_OK && M.g.need_refrig);
  setm(&A, 77); setp(0, 0); boot(); link(2, 0); cl_pick(&L, 1); pbad = 1; link(40, 0); ck("조작 기판 쓰기 고장: 세 번 뒤 그만, 주 기판 값으로 돎", wr == (int)CL_TRY && L.pan_bad && !cl_waiting(&L) && hp_log.fan_ref_still == 2468 && L.use.unit == cl_unit(SA)); pbad = 0;
  // 둘 다 새것, 둘 다 다른 제품
  setm(0, 0); setp(0, 0); boot(); link(5, 0); ck("둘 다 새것: 값을 지어내지 않음", L.res == CAL_NONE && L.use.kind == 0 && hp_log.fan_ref_still == 0 && cal_flow_gain(&L.use) == 1 && !wr);
  { CalRec r; ck("현장에서 다시 잼", cal_field(&r, A.unit, 0, .98f, 3, 2010, 1.08f, 2440, 1.07f, 0) && cl_write(&L, &r)); link(5, 0); ck("현장 값이 두 기판에", mainis(&r) && panis(&r) && L.use.kind == CAL_FIELD && hp_log.fan_ref_still == 2440); }
  setm(&A, 77); setp(&B, 88); hp_factory_ref(2030, 2468); boot(); link(8, 0); ck("번호가 다름: 아무것도 안 씀, 판정 쉼", L.res == CAL_CONFLICT && mainis(&A) && panis(&B) && !wr && hp_log.fan_ref_still == 0);
  ck("번호가 같으면 고르기 거절은 따로", !cl_pick(&L, 3)); ck("기사가 주 기판을 고름", cl_pick(&L, 1)); link(5, 0); ck("고른 값이 두 기판에", mainis(&A) && panis(&A) && L.res == CAL_OK && hp_log.fan_ref_still == 2468); ck("다른 때의 고르기 거절", !cl_pick(&L, 2));
  // 짝 표식 쓰기: 기록 부분은 안 바뀜
  setm(&A, 77); setp(&A, 77); boot(); link(3, 0); link(4, 0x12345678u); ck("짝 표식만 씀", panis(&A) && P[32] == 0x78 && P[35] == 0x12 && wr == 1 && M.pan == 0x12345678u);
  // 운전 중에는 안 받음, 깨진 사본은 안 씀
  setm(0, 0); setp(&A, 77); boot(); ck("운전 중 거절", !cl_rx(&L, P, 0) && cl_waiting(&L) && !mainis(&A)); P[12] ^= 4; link(5, 0); ck("깨진 사본은 안 되살림", L.res == CAL_NONE && hp_log.fan_ref_still == 0);
  // 되살리는 도중 전원 끊김: 다음에 켜면 되살아남
  { int miss = 0; for (long c = 0; c < 400; c += 1) { setm(0, 0); setp(&A, 77); boot(); left = c; link(3, 0); left = -1; memset(&hp_log, 0, sizeof hp_log); boot(); link(4, 0); miss += !(mainis(&A) && hp_log.fan_ref_still == 2468); } ck("복사 도중 전원 끊김 400 곳", !miss); }
  // 서비스 합격 확인 다섯 (법률 79절): 주 기판만, 조작 기판만, 둘 다, 송풍기, 중고 기판. 경우마다 E71·E72 가 사라지고 필터 판정이 다시 사는지.

  setm(0, 0); setp(&A, 77); boot(); link(5, 0); ck("1 주 기판만", codes() == 0 && filter_lives(1.09f) && !filter_lives(1.03f));
  setm(&A, 77); setp(0, 0); boot(); link(6, 0); ck("2 조작 기판만: 확인 전 판정 쉼", codes() == 71 && !filter_lives(1.12f) && cl_pick(&L, 1)); link(6, 0); boot(); link(3, 0); ck("2 조작 기판만: 한 번 누른 뒤", codes() == 0 && filter_lives(1.09f) && !filter_lives(1.03f));
  setm(0, 0); setp(0, 0); boot(); link(5, 0); ck("3 둘 다: 처음에는 E72, 판정은 쉼", codes() == 72 && !filter_lives(1.12f)); { int r = measure(2468, A.unit); link(6, 0); ck("3 둘 다: 다시 재면 사라짐", r == 1 && codes() == 0 && L.use.kind == CAL_FIELD && L.use.unit == A.unit && fabsf(L.use.ke_gain - .97f) < 1e-3f && kes == 1 && filter_lives(1.09f) && !filter_lives(1.03f)); printf("다시 잰 기준: 식힘 %.0f, 드럼 멈춤 %.0f\n", L.use.ref_cool, L.use.ref_still); boot(); link(3, 0); ck("3 다시 켜도", codes() == 0 && hp_log.fan_ref_still > 2400); }
  setm(&A, 77); setp(&A, 77); boot(); link(4, 0); { CalRec r; ck("4 송풍기: 교체를 고름", cal_blower_changed(&r, L.use.unit, L.use.seq) && cl_write(&L, &r)); link(5, 0); ck("4 송풍기: E72, 판정 쉼", codes() == 72 && hp_log.fan_ref_still == 0 && panis(&r)); int k = measure(2500, A.unit); link(6, 0); ck("4 송풍기: 다시 재면 사라짐", k == 1 && codes() == 0 && L.use.kind == CAL_FIELD_BLOWER && L.use.unit == cl_unit(SA) && filter_lives(1.11f)); }
  msn = SB; setm(&B, 88); setp(&A, 77); boot(); link(5, 0); ck("5 중고 주 기판: E71", codes() == 71 && M.g.need_refrig && L.use.kind == 0); { char o[CL_SN], q[CL_SN]; ck("5 두 사본의 일련번호가 보임", cl_sn(&L, 1, o) && !strcmp(o, SB) && cl_sn(&L, 2, q) && !strcmp(q, SA)); } ck("5 적힌 번호와 다른 쪽은 못 고름", !cl_pick(&L, 2) && mainis(&B)); setsn(SA); link(40, 0); ck("5 번호를 고쳐도 저절로는 안 씀", codes() == 71 && mainis(&B)); ck("5 조작 기판 값을 고름", cl_pick(&L, 2)); link(5, 0); ck("5 사라짐", codes() == 0 && mainis(&A) && panis(&A) && filter_lives(1.09f) && M.g.need_refrig);
  // 초안 20 (서비스 부탁 1·3): 같은 중고 제품의 두 기판을 함께 옮김. 두 사본이 서로 같아도 적힌 일련번호와 다르면 안 씀
  msn = SA; setm(&B, 88); setp(&B, 88); boot(); link(8, 0); ck("중고 기판 두 장 + 이 제품 번호: E71, 판정 쉼, 아무것도 안 씀", codes() == 71 && hp_log.fan_ref_still == 0 && !wr && !cl_pick(&L, 1) && !cl_pick(&L, 2)); { char o[CL_SN]; ck("보이는 번호는 사본의 것", cl_sn(&L, 1, o) && !strcmp(o, SB) && cl_sn(&L, 2, o) && !strcmp(o, SB)); }
  ck("처음부터 다시 잼", measure(2468, A.unit) == 1 && kes == 1); link(6, 0); ck("남의 번호도 공장 계수도 안 남음", codes() == 0 && L.use.kind == CAL_FIELD && L.use.unit == A.unit && cal_flow_gain(&L.use) == 1 && mainis(&L.use) && panis(&L.use) && filter_lives(1.09f) && !filter_lives(1.03f));
  msn = 0; setm(&B, 88); setp(&B, 88); boot(); link(4, 0); setsn(SA); link(40, 0); ck("일련번호를 쓴 직후 다시 견줌 (다시 안 켬)", codes() == 71 && hp_log.fan_ref_still == 0); msn = 0; setm(&A, 77); setp(&A, 77); boot(); link(4, 0); setsn(SA); link(40, 0); ck("맞는 번호를 쓰면 그대로", codes() == 0 && hp_log.fan_ref_still == 2468 && !wr);
  { RfIn in; RfOut o; memset(&in, 0, sizeof in); in.on = in.door_ok = in.press_ok = 1; in.t_air = 25; in.kpa = 101; in.unit = A.unit; rf_init(&R); rf_step(&R, &in, &B, &o); ck("남의 공장 기록을 그대로 넘겨도 처음부터 잼", R.st == RF_KE_RUN && R.was.kind == 0); rf_init(&R); rf_step(&R, &in, &A, &o); ck("이 제품의 공장 계수는 둠", R.st == RF_COOL && R.was.kind == CAL_FACTORY); in.unit = 0; rf_init(&R); rf_step(&R, &in, &A, &o); ck("일련번호가 먼저", R.st == RF_FAIL && R.why == RFW_UNIT); }
  msn = SA; setm(0, 0); setp(0, 0); boot(); link(4, 0); ck("남의 공장 기록은 쓰기 거절", !cl_write(&L, &B) && !mainis(&B));
  setm(&B, 88); setp(&B, 88); boot(); link(4, 0); { CalRec r; ck("송풍기 교체: 적힌 일련번호로", !cal_blower_changed(&r, 0, 0) && cal_blower_changed(&r, cl_unit(SA), L.use.seq) && cl_write(&L, &r)); } link(5, 0); ck("E72", codes() == 72 && L.use.unit == A.unit && L.use.kind == CAL_PENDING);
  { CalRec z = A; z.unit = 0; msn = 0; setm(0, 0); setp(&z, 77); boot(); link(5, 0); ck("번호 없는 기록은 저절로 안 씀", hp_log.fan_ref_still == 0 && !mainis(&z)); }
  // 인증 269절: 중고 주 기판 + 새 조작 기판. 냉매 점검 뒤 새 짝 표식이 써져도, 다시 켜도 남의 값이 저절로 복사되지 않음
  for (int w = 0; w < 2; w++) { msn = w ? 0 : SB; setm(&B, 88); setp(0, 0); boot(); link(6, 0); ck("중고 주 기판 + 새 조작 기판: 남의 값을 안 씀", codes() == 71 && !panis(&B) && hp_log.fan_ref_still == 0); link(4, 0x1234567u); boot(); link(6, 0); ck("짝 표식을 쓰고 다시 켜도", codes() == 71 && !panis(&B) && L.use.kind == 0 && hp_log.fan_ref_still == 0); setsn(SA); link(40, 0); ck("번호를 고친 뒤에도 E71", codes() == 71 && !cl_pick(&L, 1)); ck("맞는 값이 없으니 다시 잼", measure(2468, A.unit) == 1 && L.use.kind == CAL_FIELD && kes == 1); link(6, 0); ck("이 제품 값이 두 기판에", codes() == 0 && L.use.unit == A.unit && mainis(&L.use) && panis(&L.use)); }
  { int silent = 0; msn = SB; for (long c = 0; c < 420; c++) { setm(&B, 88); setp(0, 0); boot(); link(4, 0); setsn(SA); link(40, 0); CalRec r; cal_field(&r, A.unit, 0, .97f, 1, 2000, 1.08f, 2500, 1.07f, 0); left = c; cl_write(&L, &r); link(1, 0); left = -1; memset(&hp_log, 0, sizeof hp_log); boot(); link(6, 0); silent += codes() == 0 && L.use.unit != A.unit; } ck("그 도중 전원 끊김 420 곳: 남의 값으로 조용히 안 돎", !silent); }
  msn = SB; setm(0, 88); setp(&A, 77); boot(); link(5, 0); ck("중고 주 기판 (기록 없음, 옛 일련번호): 저절로 안 씀", codes() == 71 && hp_log.fan_ref_still == 0 && !mainis(&A));
  msn = 0; setm(0, 0); setp(&A, 77); boot(); link(5, 0); ck("새 주 기판에 일련번호가 없으면 저절로 안 쓰고 번호를 보임", codes() == 71 && hp_log.fan_ref_still == 0 && !mainis(&A)); { char o[CL_SN]; ck("번호", cl_sn(&L, 2, o) && !strcmp(o, SA) && !cl_sn(&L, 1, o)); } ck("기사가 명판과 같다고 고름", cl_pick(&L, 2)); link(5, 0); boot(); link(3, 0); ck("그 뒤로는 저절로", codes() == 0 && L.use.unit == A.unit && hp_log.fan_ref_still == 2468);
  msn = SA; setm(0, 0); setp(&B, 88); boot(); link(5, 0); ck("중고 조작 기판 + 새 주 기판 (번호 적음): 남의 값을 안 씀", codes() == 71 && !mainis(&B) && hp_log.fan_ref_still == 0); ck("맞는 값이 없으면 다시 잼", measure(2468, cl_unit(SA)) == 1); link(6, 0); ck("다시 잰 뒤 두 기판에", codes() == 0 && L.use.unit == A.unit && L.use.kind == CAL_FIELD && mainis(&L.use) && panis(&L.use));
  setm(&A, 77); setp(&B, 88); boot(); link(5, 0); ck("중고 조작 기판: E71, 남의 값을 안 씀", codes() == 71 && L.use.kind == 0); ck("주 기판 값을 고름", cl_pick(&L, 1)); link(6, 0); ck("중고 조작 기판에 이 제품 값", codes() == 0 && panis(&A));
  // (나) 잠금은 그대로
  { setm(&B, 88); setp(&A, 77); memset(&hp_log, 0, sizeof hp_log); hp_log.fire_lock = 1; hp_log.refc = 2; hp_log.comp_lock = 1; hp_log.hps_lock = 1; hp_log.prot_lock = 1; hp_log.shell_hot = 1; hp_log.hall_todo = 1; safe_log.lock = 44; static uint8_t G[NV_SIZE]; boot(); memcpy(G, F, sizeof G);
    link(4, 0); cl_pick(&L, 2); link(5, 0); { CalRec r; cal_blower_changed(&r, L.use.unit, L.use.seq); cl_write(&L, &r); } link(5, 0); ck("잠금 시험에서 실제로 재고 씀", measure(2468, A.unit) == 1); link(5, 0);
    int diff = 0; for (unsigned i = 0; i < NV_SIZE; i++) if (F[i] != G[i] && !(i >= NV_PLACE[NV_CAL].off && i < NV_PLACE[NV_CAL].off + 2u * NV_PLACE[NV_CAL].slot)) diff++;
    ck("되살리기·고르기·다시 재기가 잠금을 안 건드림", hp_log.fire_lock == 1 && hp_log.refc == 2 && hp_log.comp_lock == 1 && hp_log.hps_lock == 1 && hp_log.prot_lock == 1 && hp_log.shell_hot == 1 && hp_log.hall_todo == 1 && safe_log.lock == 44 && M.g.need_refrig && !K.free); ck("보정 칸 밖의 저장은 그대로", !diff); safe_log.lock = 0; memset(&hp_log, 0, sizeof hp_log); }
  // (다) 쓰는 도중 전원 끊김: 고르기, 송풍기 교체, 다시 재기. 다시 켜면 옳은 값이거나 E71·E72. 셋째 것은 없어야 함
  { int silent = 0, fin = 0; for (long c = 0; c < 420; c++) { msn = SA; setm(&A, 77); setp(&B, 88); boot(); link(4, 0); left = c; cl_pick(&L, 1); link(1, 0); left = -1; memset(&hp_log, 0, sizeof hp_log); boot(); link(6, 0); const int k = codes(); silent += k == 0 && L.use.unit != A.unit; fin += k == 0; }
    for (long c = 0; c < 420; c++) { msn = SA; setm(&B, 88); setp(&A, 77); boot(); link(4, 0); left = c; cl_pick(&L, 2); link(1, 0); left = -1; memset(&hp_log, 0, sizeof hp_log); boot(); link(6, 0); const int k = codes(); silent += k == 0 && L.use.unit != A.unit; fin += k == 0; }
    ck("고르는 도중 전원 끊김: 남의 값으로 조용히 안 돎", !silent && fin > 0);
    int bad3 = 0; for (long c = 0; c < 420; c++) { msn = SA; setm(&A, 77); setp(&A, 77); boot(); link(3, 0); CalRec r; cal_blower_changed(&r, A.unit, 1); cl_write(&L, &r); link(5, 0); cal_field(&r, A.unit, 2, .97f, 1, 2000, 1.08f, 2500, 1.07f, 1); left = c; cl_write(&L, &r); link(1, 0); left = -1; memset(&hp_log, 0, sizeof hp_log); boot(); link(6, 0); const int k = codes(); bad3 += !(k == 72 || (k == 0 && L.use.kind == CAL_FIELD_BLOWER && hp_log.fan_ref_still == 2500)); }
    ck("다시 재는 도중 전원 끊김: E72 이거나 새 값", !bad3); }
  // 공장 콘솔 (생산기술): 주 기판 쓰기, 조작 기판 쓰기, 따로 읽기
  { char o[64]; msn = SA; setm(0, 0); setp(0, 0); boot(); link(4, 0);
#define CC(x, fac, still, want) (cl_console(&L, x, fac, still, o), !strcmp(o, want "\r\n"))
    ck("허가 없으면 못 씀", CC("CAL G 10430 10800 10700", 0, 1, "ERR 1") && CC("CAL WM", 0, 1, "ERR 1") && CC("CAL WP", 0, 1, "ERR 1")); ck("도는 중 못 씀", CC("CAL WM", 1, 0, "ERR 4")); ck("빈 기판", CC("CAL M?", 0, 1, "CAL M EMPTY"));
    ck("범위 밖 거절", CC("CAL G 13000 10800 10700", 1, 1, "OK") && CC("CAL R 20300 24680", 1, 1, "OK") && CC("CAL WM", 1, 1, "ERR 5") && CC("CAL G 10430 10800", 1, 1, "ERR 9") && CC("CAL R 20300 24680x", 1, 1, "ERR 9") && CC("CAL X", 1, 1, "ERR 9"));
    ck("주 기판", CC("CAL G 10430 10800 10700", 1, 1, "OK") && CC("CAL WM", 1, 1, "OK") && mainis(&A) && hp_log.fan_ref_still == 2468); cl_console(&L, "CAL M?", 0, 1, o); char m[64]; strcpy(m, o); ck("주 기판 읽기", !strncmp(o, "CAL M 1 1 DK272330147J 10430 20300 24680 10800 10700 ", 53) && strlen(o) < 64);
    ck("조작 기판 읽기는 기다렸다가", CC("CAL P?", 0, 1, "CAL P WAIT")); link(3, 0); ck("쓰기 전에는 비었음", (CC("CAL P?", 0, 1, "CAL P EMPTY") || panis(&A))); ck("조작 기판 쓰기", CC("CAL WP", 1, 1, "OK")); cl_console(&L, "CAL P?", 0, 1, o); link(5, 0); cl_console(&L, "CAL P?", 0, 1, o); m[4] = 'P'; ck("두 기판이 글자까지 같음", panis(&A) && !strcmp(o, m));
    P[14] ^= 1; cl_console(&L, "CAL P?", 0, 1, o); { const PanelCtx x = { .idle = 1, .cal_waiting = cl_waiting(&L) }; ck("새로 읽음", panel_cmd_ok(&x, PC_CAL_COPY, P, CL_LEN)); cl_rx(&L, P, 1); } L.tx_on = 0; cl_console(&L, "CAL P?", 0, 1, o); ck("조작 기판이 틀리면 그대로 보임 (주 기판 값으로 답하지 않음)", !strcmp(o, "CAL P EMPTY\r\n")); 
    msn = 0; setm(0, 0); boot(); link(3, 0); cl_console(&L, "CAL G 10430 10800 10700", 1, 1, o); cl_console(&L, "CAL R 20300 24680", 1, 1, o); ck("일련번호가 먼저", CC("CAL WM", 1, 1, "ERR 8")); }
  msn = SA;
  // 다시 재기가 거절할 것
  setm(&A, 77); setp(&A, 77); boot(); link(4, 0); ck("공장 계수가 있으면 회전수 기준만 새로", measure(2520, A.unit) == 1 && L.use.kind == CAL_FACTORY && fabsf(L.use.flow_gain - 1.043f) < 1e-4f && L.use.seq == 2 && kes == 0); link(5, 0); ck("두 기판에", codes() == 0 && mainis(&L.use) && panis(&L.use));
  { const CalRec w = L.use; ck("막힌 채로 재면 거절", measure(2760, A.unit) == 0 && R.why == RFW_RANGE && mainis(&w)); unsteady = 1; ck("회전수가 흔들리면 거절", measure(2468, A.unit) == 0 && R.why != 0 && mainis(&w)); unsteady = 0; opendoor = 1; ck("문을 열면 아무것도 안 씀", measure(2468, A.unit) == 0 && R.st == RF_IDLE && mainis(&w)); opendoor = 0; }
  setm(0, 0); setp(0, 0); boot(); link(5, 0); noke = 1; ck("토크 상수를 못 받으면 거절", measure(2468, 4004) == 0 && R.why == RFW_KE && codes() == 72); noke = 0; ck("제품 번호가 없으면 거절", measure(2468, 0) == 0 && R.why == RFW_UNIT);
  printf("보정 잇기 시험 %d, 불합격 %d\n", n, bad); return bad != 0;
}
