#include "tank_sense.h"
#include "tank_table.h"
#include <math.h>
#include <string.h>
#define TK_LOG_OFF 0x1C00u   // 256 B 둘. 2 바이트씩 덧붙임 (지우기 없음, 2 ms 아래): 펌프 횟수 / 10 (7 비트), 맨 위 비트 = 배수 호스
static const NvIo* s_io; static TankCal s_c; static float s_v1, s_v2, s_b1, s_b2; static uint8_t s_st, s_cand, s_on, s_seen, s_hose, s_ack, s_up_on, s_jump; static uint32_t s_t, s_p, s_have_p; static uint16_t s_n, s_up;
static uint8_t s_lv, s_lb; static uint16_t s_li;
static uint8_t cal_ok(void) { return s_c.mark == TK_MARK && fabsf(s_c.z1 - 0.5f) <= 0.03f && fabsf(s_c.z2 - 0.5f) <= 0.03f && fabsf(s_c.thr) <= 3.0f && s_c.k >= 0.84f && s_c.k <= 1.16f; }
// 끝까지 끼웠을 때의 세기에 견준 비율. 두 값의 비가 플로트 높이를 말해 주므로, 그 높이에서 약하면 자석이 앞쪽에 있는 것 = 덜 끼움
static float seat(float b1, float b2) {
  float a = atan2f(b1, b2) * 57.29578f; if (a < TT_A0 - 40.0f) a += 360.0f;
  float x = (a - TT_A0) / TT_DA; if (x < 0) x = 0; if (x > TT_N - 1.001f) x = TT_N - 1.001f; const int i = (int)x; const float f = x - (float)i;
  return sqrtf(b1 * b1 + b2 * b2) / (TT_R[i] + (TT_R[i + 1] - TT_R[i]) * f); }
static uint16_t log_len(uint8_t k, uint8_t* v) {   // 쓴 길이, 맨 끝의 맞는 값
  uint8_t b[32]; uint16_t len = 0; *v = 0;
  for (uint16_t i = 0; i < NV_BLOCK; i += sizeof b) { s_io->read((uint16_t)(TK_LOG_OFF + k * NV_BLOCK + i), b, sizeof b);
    for (unsigned j = 0; j < sizeof b; j += 2) if (b[j] != 0xFF || b[j + 1] != 0xFF) { len = (uint16_t)(i + j + 2u); if ((b[j] ^ 0x55u) == b[j + 1]) *v = b[j]; } }
  return len; }
void tk_boot(const NvIo* io) {
  s_io = io; memset(&s_c, 0, sizeof s_c); s_st = TK_BAD; s_cand = 255; s_on = s_seen = s_jump = s_hose = s_ack = s_up_on = 0; s_n = s_up = 0; s_have_p = 0; s_p = 0; s_lv = s_lb = 0; s_li = 0; s_b1 = s_b2 = 0; s_v1 = s_v2 = 0;
  if (!io) return;
  if (nv_load(io, NV_TANK, 1, &s_c, sizeof s_c) != NV_OK) memset(&s_c, 0, sizeof s_c);
  uint8_t v[2]; const uint16_t a = log_len(0, &v[0]), b = log_len(1, &v[1]);
  s_lb = !a ? b != 0 : b && b < a; s_li = s_lb ? b : a; s_lv = v[s_lb]; s_hose = s_lv >> 7; s_n = (uint16_t)((s_lv & 127u) * 10u);
}
static uint8_t look(float v1, float v2) {
  if (!cal_ok() || !(v1 > TK_LO && v1 < TK_HI && v2 > TK_LO && v2 < TK_HI)) return TK_BAD;   // NAN 도 여기로
  const float p1 = s_b1, p2 = s_b2; s_b1 = (v1 - s_c.z1) * TK_MT; s_b2 = (v2 - s_c.z2) * TK_MT;
  // 자석이 움직이면 두 값이 함께 변함. 아래는 그대로인데 위만 한 주기에 크게 뛰면 위 홀 고장: 물통을 뺄 때까지 붙듦
  if (s_on && fabsf(s_b1 - p1) > TK_JUMP_MT && fabsf(s_b2 - p2) < 1.0f && fabsf(s_b2) >= TK_IN_MT) s_jump = 1;
  if (fabsf(s_b1) < TK_IN_MT && fabsf(s_b2) < TK_IN_MT) return TK_OUT;
  if (s_jump) return TK_BAD;
  if (seat(s_b1, s_b2) / s_c.k < (s_st == TK_OUT ? TK_SEAT_IN : TK_SEAT_OUT)) return TK_OUT;   // 덜 끼움
  if (s_b2 > TK_IN_MT) return s_b1 < TK_ODD_MT ? TK_BAD : TK_OK;     // 자석이 아래: 위 홀도 + 여야 함
  if (s_b2 > -TK_IN_MT) return s_b1 > TK_IN_MT ? TK_OK : TK_BAD;     // 자석이 아래 홀 앞: 위 홀은 가장 셀 때
  // 자석이 아래 홀보다 위
  if (s_b1 < s_c.thr + (s_st == TK_FULL ? TK_HYS_MT : 0.0f)) return TK_FULL;
  if (s_b1 >= TK_SEEN_MT) s_seen = 1;
  if (!s_seen && s_b1 < TK_IN_MT) return TK_FULL;                    // 위 홀이 산 것을 본 적이 없음: 거의 찬 통을 끼웠거나 고장. 가득으로
  return s_up >= TK_TOP_N ? TK_FULL : TK_OK;
}
uint8_t tk_step(uint32_t t, float v1, float v2, uint32_t pumps) {
  const uint32_t d = s_have_p ? pumps - s_p : 0; s_p = pumps; s_have_p = 1; s_v1 = v1; s_v2 = v2;
  if (s_st == TK_OK && d && d < 100u) { if (s_n < 1270u) s_n = (uint16_t)(s_n + d); if (s_up_on && s_up < 1000u) s_up = (uint16_t)(s_up + d); }
  const uint8_t r = look(v1, v2);
  if (!s_on) { s_on = 1; s_st = r; s_cand = 255; }                   // 켜자마자는 첫 값 그대로
  else if (r == s_st) s_cand = 255;
  else if (r != s_cand) { s_cand = r; s_t = t; }
  else if (t - s_t >= TK_HOLD_MS) { const uint8_t was = s_st; s_st = r; s_cand = 255;
    if (r == TK_OUT) s_jump = 0;
    if (r == TK_OUT || (was == TK_FULL && r == TK_OK)) { s_n = 0; s_ack = 0; s_seen = 0; s_up = 0; }   // 물통을 뺐거나 비움
    if (r == TK_FULL) s_hose = 0; }                                   // 물통에 물이 차는 것을 봤으니 호스가 아님
  if (s_st == TK_OK && s_b2 >= TK_IN_MT) { if (s_b1 >= TK_SEEN_MT) s_seen = 1; }
  s_up_on = s_st == TK_OK && s_b2 < -TK_IN_MT; if (!s_up_on && s_b2 > TK_IN_MT) s_up = 0;
  return s_st;
}
void tk_nv(uint8_t still) {
  if (!s_io) return;
  const uint8_t k = (uint8_t)(s_n / 10u), v = (uint8_t)((k > 126u ? 126u : k) | (s_hose ? 128u : 0u));
  if (v != s_lv) { if (s_li >= NV_BLOCK) { s_lb ^= 1u; s_li = 0; }
    const uint8_t e[2] = {v, (uint8_t)(v ^ 0x55u)}; uint8_t g[2]; const uint16_t at = (uint16_t)(TK_LOG_OFF + s_lb * NV_BLOCK + s_li); s_li += 2; s_io->write(at, e, 2); s_io->read(at, g, 2); if (g[0] == e[0] && g[1] == e[1]) s_lv = v; }
  else if (still && s_li >= NV_BLOCK / 2u) { uint8_t x; if (log_len(s_lb ^ 1u, &x)) s_io->erase((uint16_t)(TK_LOG_OFF + (s_lb ^ 1u) * NV_BLOCK)); }
}
static uint8_t chk(void) { return s_st == TK_OK && s_n >= TANK_CHK_N && !s_hose && !s_ack; }
void tk_ack(void) { if (chk()) s_ack = 1; }
uint8_t tk_hose(uint8_t on) { on = on != 0; if (s_hose == on) return 0; s_hose = on; return 1; }
int tk_cal(char c) {
  if (!(s_v1 > TK_LO && s_v1 < TK_HI && s_v2 > TK_LO && s_v2 < TK_HI)) return 2;   // 센서 선
  if (c == 'Z') { if (fabsf(s_v1 - 0.5f) > 0.03f || fabsf(s_v2 - 0.5f) > 0.03f) return 3; s_c.z1 = s_v1; s_c.z2 = s_v2; s_c.thr = 99.0f; s_c.mark = 0; s_on = 0; return 0; }   // 물통이 있으면 여기서 걸림. 문턱까지 맞춰야 쓸 수 있음
  if ((c != 'S' && c != 'E') || s_c.z1 < 0.1f || s_c.z2 < 0.1f) return 4;           // Z 가 먼저
  const float b1 = (s_v1 - s_c.z1) * TK_MT, b2 = (s_v2 - s_c.z2) * TK_MT;
  float k;
  if (c == 'E') { if (b1 < TK_ODD_MT || b2 < TK_IN_MT) return 5; s_c.thr = TK_THR_SVC; k = seat(b1, b2); }   // 서비스: 빈 물통. 기준 통이 없으므로 고정 값 (자석이 센서 정면보다 조금 아래 = 가득이 약 0.3 mm 이르게)
  else { if (fabsf(b1) > 3.0f || b2 > -TK_SEEN_MT) return 5; s_c.thr = b1; k = seat(b1, b2); }               // 공장: 기준 통이 아니거나 자석·센서가 뒤집힘
  if (k < 0.7f || k > 1.4f) return 7;                                 // 자리나 틈이 틀림
  s_c.k = k < 0.85f ? 0.85f : k > 1.15f ? 1.15f : k; s_c.mark = TK_MARK; s_on = 0; if (s_io && !nv_save(s_io, NV_TANK, 1, &s_c, sizeof s_c)) { s_c.mark = 0; return 6; }
  return 0; }
TankView tk_view(void) { TankView v = { s_b1, s_b2, s_st, cal_ok(), s_hose, chk(), s_n, s_v1 * 5.0f, s_v2 * 5.0f }; return v; }
