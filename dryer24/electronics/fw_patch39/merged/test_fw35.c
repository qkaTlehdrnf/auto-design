// 35판: 25 °C 방에서 이어 돌리는 섬세가 H66 으로 막히지 않는지 (서비스·디자인 12-28), 지역 값 표
#include "hp_ctrl.c"
#include "hp_region.h"
#include <stdio.h>
static HpCtrl c; static HpIn in; static HpOut o; static uint32_t t = 1000; static int n, bad;
static float room = 25, rise, hot; // rise: 방 센서에 남은 열, hot: 응축·토출 관에 남은 열
static void go(float sec, int door, int start) { for (int k = 0; k < (int)(sec * 2); k++) { t += 500; memset(&in, 0, sizeof in); const int r = o.comp;
    in.t_ms = t; in.t_amb = room + rise; in.t_drum_in = r ? 42 : room + hot * .5f; in.t_cond = r ? 50 : room + hot; in.t_dis = r ? 68 : room + hot * 1.3f; in.t_drum_out = r ? 36 : room + hot * .4f; in.t_hs = 50; in.v_in = 230; in.fan_rpm = 2800; in.filter_in = 255; in.hp_switch_ok = 1; in.moist_pct = 40; in.door_closed = in.door2 = door; in.start_pressed = start && k < 2; hp_step(&c, &in, &o); } }
static void ck(const char* s, float v, int ok) { n++; bad += !ok; if (!ok) printf("불합격 %s (%.0f): 상태 %d, 번호 %d, 센서 %.1f\n", s, v, c.state, o.err_detail, in.t_amb); }
static void begin(int prg) { hp_init(&c, prg); go(4, 0, 0); go(4, 1, 0); go(3, 1, 1); }
int main(void) {
  static const float REST[] = {1, 5, 20, 40, 58, 62, 90, 180}; int cases = 0;
  // 앞 운전 (어느 코스든) 뒤 센서가 +3~+20 K 로 데워져 있어도 막지 않음. 60분이 지난 뒤에는 센서가 40분 시상수로 식음 (가정, +12 K 까지)
  for (int p = 0; p < 2; p++) for (int w = 0; w < 5; w++) for (int k = 0; k < 8; k++) { const float up = (float[]){3, 6, 12, 16, 20}[w], q = REST[k]; if (q > 60 && up > 12) continue;
    s_room = s_room0 = NAN; rise = hot = 0; go(7300, 0, 0); begin(p ? PRG_DELICATE : PRG_COTTON); ck("첫 운전 시작", q, c.state == ST_RUN); go(1800, 1, 0); rise = up; go(1800, 1, 0); hot = 25; go(2, 0, 0);
    const float a = q > 60 ? expf(-q / 40) : 1; rise = up * a; hot = 25 * a; hp_init(&c, PRG_DELICATE); go(q * 60, 0, 0); begin(PRG_DELICATE); ck("이어 돌린 섬세가 시작함", q, c.state == ST_RUN && !hp_hot_block()); cases++;
    go(600, 1, 0); go(2, 0, 0); hp_init(&c, PRG_DELICATE); go(120, 0, 0); begin(PRG_DELICATE); ck("세 번째도 시작함", q, c.state == ST_RUN && !hp_hot_block()); }
  // 38판: 40 Hz 상한과 1:45 가 앞 운전의 남은 열로 헛걸리지 않는지. 방 20~30 °C, 센서에 남은 열 3~12 K, 쉰 시간 1~180분, 정전으로 앞 값을 잃은 경우까지
  { int nn = 0, badc = 0, fan = 0, edge = 0;   /* edge: 30 °C 방은 문턱에서 0.5 K 라 센서 오차 폭 안 */
    for (int rm = 20; rm <= 30; rm += 2) for (int w = 0; w < 5; w++) for (int k = 0; k < 8; k++) for (int cut = 0; cut < 2; cut++) { const float up = (float[]){3, 6, 8, 10, 12}[w], q = REST[k], a = expf(-q / 40); room = rm; s_room = s_room0 = NAN; s_act = 0; rise = hot = 0; go(7300, 0, 0); begin(PRG_COTTON); go(1800, 1, 0); rise = up; hot = 25; go(2, 0, 0);
      rise = up * a; hot = 25 * a; hp_init(&c, PRG_DELICATE); go(q * 60, 0, 0); if (cut) { s_room = s_room0 = NAN; s_act = 0; } begin(PRG_DELICATE); if (c.state != ST_RUN) continue; nn++; go(300, 1, 0); if (hp_del_hot(&c) && rm > 28) edge++; else if (hp_del_hot(&c)) { badc++; if (badc < 8) printf("  헛걸림: 방 %d, 남은 열 %.0f K, %.0f분 뒤, 정전 %d, 센서 %.1f\n", rm, up, q, cut, in.t_amb); } go(120, 1, 0); fan += o.aux_fan == 2; go(2, 0, 0); }
    printf("  이어 돌린 섬세 %d가지: 상한 헛걸림 28 °C 까지 %d, 30 °C 방 %d, (옛 규칙의) 보조 팬 헛켜짐 %d\n", nn, badc, edge, fan); ck("앞 운전의 열로 상한이 헛걸리지 않음", 0, !badc && edge <= 6); room = 25; }
  { room = 33; rise = hot = 0; s_room = s_room0 = NAN; s_act = 0; go(7300, 0, 0); begin(PRG_DELICATE); go(1800, 1, 0); int k = hp_del_hot(&c) == 105; rise = 4; hot = 8; go(2, 0, 0); hp_init(&c, PRG_DELICATE); go(600, 0, 0); begin(PRG_DELICATE); go(600, 1, 0); k += hp_del_hot(&c) == 105; room = 28; rise = 0; go(20, 0, 0); go(3, 1, 0); go(3, 1, 1); go(300, 1, 0); ck("정말 33 °C 면 첫 운전과 이어 돌린 운전 모두 걸리고, 문을 여닫아 이어 돌려도 다시 판단하지 않음", (float)k, k == 2 && hp_del_hot(&c) == 105 && c.state == ST_RUN); room = 25; rise = 0; }
  // 39판: 바람이 돌아도 남은 열이 40분 시상수로만 식을 때 (나쁜 쪽) 운전 중 규칙까지 넣어 팬이 헛켜지는지. 앞 운전 직후 +15 K (성능 어림 12~15)
  { int nn = 0, f23 = 0, f26 = 0, f28 = 0; for (int rm = 20; rm <= 28; rm++) for (int w = 0; w < 5; w++) for (int k = 0; k < 8; k++) for (int cut = 0; cut < 2; cut++) { const float up = (float[]){3, 6, 9, 12, 15}[w], q = REST[k]; room = rm; s_room = s_room0 = NAN; s_act = 0; rise = hot = 0; go(7300, 0, 0); begin(PRG_COTTON); go(1200, 1, 0); rise = 2; go(600, 1, 0); go(2, 0, 0);
      hp_init(&c, PRG_COTTON); float z = 0; rise = up * expf(-q / 40); hot = 25 * expf(-q / 40); go(q * 60, 0, 0); if (cut) { s_room = s_room0 = NAN; s_act = 0; } begin(PRG_COTTON); for (z = 0; z < 60; z++) { rise = up * expf(-(q + z) / 40); if (rise < 2) rise = 2; hot = 25 * expf(-(q + z) / 40); go(60, 1, 0); } nn++; const int f = s_amb_fan; f23 += f && rm <= 23; f26 += f && rm > 23 && rm <= 26; f28 += f && rm > 26; go(2, 0, 0); }
    printf("  이어 돌린 기본 코스 %d가지: 팬 헛켜짐 방 20~23 °C %d, 24~26 °C %d, 27~28 °C %d\n", nn, f23, f26, f28); ck("등급 시험 방 (23 °C) 에서는 팬이 헛켜지지 않음", 0, !f23); room = 25; rise = hot = 0; }
  // 인증 74절: 정말 더운 방에서 건조 직후 전원을 뽑았다 꽂음. 저장된 앞 운전의 시작 온도로 상한과 팬이 걸림. 앞 운전이 서늘했으면 안 걸리고, 운전 중 규칙이 20분 뒤에 받음
  for (int cool = 0; cool < 2; cool++) { room = cool ? 28 : 35; rise = hot = 0; s_room = s_room0 = NAN; s_act = 0; go(7300, 0, 0); begin(PRG_COTTON); go(1800, 1, 0); go(2, 0, 0); s_room = s_room0 = NAN; s_act = 0; room = 35; hot = 8; hp_init(&c, PRG_DELICATE); go(200, 0, 0); begin(PRG_DELICATE); go(300, 1, 0); const int a1 = hp_del_hot(&c) == 105, f1 = o.aux_fan == 2; go(1200, 1, 0); ck(cool ? "앞 운전이 서늘했으면 20분 뒤 운전 중 규칙으로" : "정전 뒤에도 더운 방이면 바로 상한과 팬", (float)(a1 + 2 * f1), cool ? !a1 && !f1 && hp_run_hot() && o.aux_fan == 2 : a1 && f1); go(2, 0, 0); } room = 25; hot = 0;
  // 정전으로 앞 값을 잃음: 기계가 따뜻하면 막지 않음
  s_room = s_room0 = NAN; rise = hot = 0; go(7300, 0, 0); begin(PRG_COTTON); go(1800, 1, 0); go(2, 0, 0); s_room = s_room0 = NAN; s_act = 0; rise = 15; hot = 20; begin(PRG_DELICATE); ck("정전 뒤 센서 40 °C, 응축기 45 °C: 시작함", 0, c.state == ST_RUN);
  // 정말 더운 방은 그대로 막음
  room = 39; rise = hot = 0; go(7300, 0, 0); begin(PRG_DELICATE); ck("39 °C 방: 막음", 0, c.state == ST_IDLE && hp_hot_block()); ck("문을 닫아 둔 채로는 그대로 막힘", 0, (room = 37.5f, go(30, 1, 0), go(2, 1, 1), c.state == ST_IDLE && hp_hot_block())); go(1, 0, 0); ck("문을 열면 바로 풀림", 0, !hp_hot_block() && !o.err_detail); go(3, 1, 0); go(3, 1, 1); ck("닫고 누르면 37.5 °C 에서 시작함", 0, c.state == ST_RUN);
  room = 39; go(7300, 0, 0); begin(PRG_DELICATE); go(2, 0, 0); go(3, 1, 0); go(3, 1, 1); ck("아직 39 °C 면 문을 여닫아도 다시 막음", 0, c.state == ST_IDLE && hp_hot_block()); room = 35; go(4, 0, 0); begin(PRG_DELICATE); ck("35 °C 방: 시작함", 0, c.state == ST_RUN);
  // 방 35 °C, 센서 +3 K 어긋남, 운전 중 +4 K: 되풀이해도 막지 않음
  room = 38; s_room = s_room0 = NAN; go(7300, 0, 0); rise = 0; begin(PRG_DELICATE); for (int k = 0; k < 4; k++) { go(1800, 1, 0); rise = 4; go(1800, 1, 0); hot = 20; go(2, 0, 0); hp_init(&c, PRG_DELICATE); go(300, 0, 0); begin(PRG_DELICATE); ck("방 35 °C 를 38 로, 이어서 42 로 읽어도 시작함", (float)k, c.state == ST_RUN); }
  // 지역 값
  static const uint8_t G[RG_N] = {140, 140, 140, 114, 140}; for (int r = 0; r < RG_N; r++) ck("냉매량", (float)r, hp_charge_g((uint8_t)r) == G[r]);
  ck("eco 글자는 유럽·영국만", 0, !hp_region_eco(RG_KR, 0, 0) && hp_region_eco(RG_EU, 0, 0) && hp_region_eco(RG_UK, 0, 0) && !hp_region_eco(RG_NA, 0, 0) && !hp_region_eco(RG_AU, 0, 0)); ck("호주 이름은 영어", 0, !strcmp(region_spec[RG_AU].name[0], "Cotton") && !strcmp(region_spec[RG_AU].name[2], "Delicates") && !strcmp(region_spec[RG_AU].timed, "Timed Dry"));
  printf("35판: 이어 돌린 경우 %d가지, 시험 %d, 불합격 %d\n", cases, n, bad); return bad != 0; }
