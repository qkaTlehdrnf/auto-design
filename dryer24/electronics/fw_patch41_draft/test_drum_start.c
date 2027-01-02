// 드럼 기동 재시도 (41판 초안 8): 모터·드럼 모형 + hp_tick. 인증 218-2, 법률 53-3·55절
#include "hp_main.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
static HpMain m; static HpIn in; static HpMainIn mi; static uint32_t t, edge; static float w, rot, th; static int n, bad, door = 1, btn, belt = 1, link = 1, alone; static uint8_t mdir; static uint16_t ok_ms;
static int (*jam)(void);   // 1 = 모터가 못 돎
static int att, dirs[40]; static uint32_t on_at[40], off_at[40], t_e, t_off, t_cmd; static uint8_t prev, lastdir, comp_p;
static void ck(const char* s, int ok) { n++; bad += !ok; printf("%s %s (시도 %d, %d/%d, 압축기 %d, 상태 %d)\n", ok ? "합격" : "불합격", s, att, m.o.error, m.o.err_detail, m.o.comp, m.c.state); }
static void step(void) {
  t += 100; memset(&in, 0, sizeof in); memset(&mi, 0, sizeof mi); const uint8_t d = door ? m.o.drum_dir : 0;
  const float tg = d && !(jam && jam()) ? (d == 1 ? 46.f : -46.f) : 0; const float dw = (tg != 0 ? 46.f / 30 : 46.f / 10); rot += tg - rot > dw ? dw : tg - rot < -dw ? -dw : tg - rot; w = belt ? rot : 0;
  const float a = th; th += fabsf(w) / 60 * .1f * 2; mi.new_edge = floorf(th) != floorf(a); if (mi.new_edge) edge = t; mi.edge_ms = edge;
  const int turn = d && fabsf(rot) > 23 && rot * tg > 0; ok_ms = turn ? ok_ms + 100 : 0; mi.motor_ok = !link ? 255 : ok_ms >= 300; mi.drive_15v = 1; mi.alone = (uint8_t)alone;
  in.t_ms = t; in.t_drum_in = 50; in.t_cond = 50; in.t_dis = 60; in.t_hs = 50; in.v_in = 230; in.t_amb = 23; in.t_drum_out = 40; in.filter_in = 255; in.hp_switch_ok = 1; in.moist_pct = 40; in.fan_rpm = m.o.fan_pct ? 2600 : 0; in.door_closed = in.door2 = (uint8_t)door; in.start_pressed = (uint8_t)btn;
  hp_tick(&m, &in, &mi);
  if (m.o.drum_dir && !prev && att < 40) { on_at[att] = t; dirs[att++] = m.o.drum_dir; } if (!m.o.drum_dir && prev && att) off_at[att - 1] = t; prev = m.o.drum_dir;
  if (comp_p && !m.o.comp) t_off = t; comp_p = m.o.comp; if (m.o.err_detail && !t_e) t_e = t; }
static void go(float s) { for (int i = 0; i < (int)(s * 10 + .5f); i++) step(); }
static void clr(void) { att = 0; t_e = t_off = 0; }
static void boot(void) { memset(&hp_log, 0, sizeof hp_log); hp_main_init(&m, PRG_COTTON); rot = w = 0; prev = comp_p = 0; door = 0; btn = 0; belt = link = 1; alone = 0; go(2); door = 1; go(2); clr(); }
static void press(void) { btn = 1; go(.3f); btn = 0; }
static int jx1(void) { return 1; }
static int jx2(void) { return att < 2; }
static int jx3(void) { return att < 3; }
static int jr(void) { return m.o.drum_dir == 2; }
static int vv, jmid; static int jv(void) { int r = 0; for (int i = 0; i < att; i++) r += dirs[i] == 2; return m.o.drum_dir == 2 && r < vv; }
static int jm(void) { return jmid; }
#define NEAR(a, b) ((a) + 300u >= (b) && (a) <= (b) + 300u)
#define PAT(k) (NEAR(off_at[k] - on_at[k], 3000u) && (k == 0 || NEAR(on_at[k] - off_at[k - 1], 3000u)))
int main(void) {
  t = 1000;
  jam = 0; boot(); press(); go(1200); ck("정상: 방향 차례와 시각 그대로 (4분, 3초, 30초)", att >= 8 && !m.ds.cnt && m.o.error == ERR_NONE && dirs[0] == 1 && dirs[1] == 2 && dirs[2] == 1 && NEAR(off_at[1] - on_at[1], 30000u) && NEAR(off_at[2] - on_at[2], 240000u) && NEAR(on_at[2] - off_at[1], 3000u));
  jam = jx1; boot(); press(); go(60); ck("처음부터 안 돎: 같은 방향 세 번, 3초·3초, 15초 뒤 E23", att == 3 && dirs[0] == 1 && dirs[1] == 1 && dirs[2] == 1 && PAT(0) && PAT(1) && PAT(2) && m.o.err_detail == ERRD_DRUM_JAM && t_e - on_at[0] >= 15000u && t_e - on_at[0] <= 15500u && !t_off); go(300); ck("  그 뒤 드럼 모터에 전류 없음", att == 3 && !m.o.drum_dir && !m.o.comp);
  jam = jx1; boot(); alone = 1; press(); go(60); ck("원격·예약 시작: 재시도 한 번, 9초 뒤 E23", att == 2 && m.o.err_detail == ERRD_DRUM_JAM && t_e - on_at[0] >= 9000u && t_e - on_at[0] <= 9500u);
  jam = jx2; boot(); press(); go(400); ck("두 번째에 풀림: 오류 없이 이어짐, 다음은 정한 차례 (거꾸로)", m.o.error == ERR_NONE && m.ds.cnt == 1 && dirs[2] == 2 && NEAR(off_at[1], on_at[0] + 240000u) && m.o.comp);
  jam = jx3; boot(); press(); go(200); ck("세 번째에 풀림: 이어짐", m.o.error == ERR_NONE && m.ds.cnt == 2 && dirs[2] == 1 && m.o.comp);
  // 방향 바꿈 때, 압축기가 도는 중
  jam = jr; boot(); press(); go(300); ck("거꾸로 칸에서 안 돎: 거꾸로로만 세 번, E23", att == 4 && dirs[1] == 2 && dirs[2] == 2 && dirs[3] == 2 && m.o.err_detail == ERRD_DRUM_JAM); ck("  압축기는 첫 시도 8초에 꺼짐, E23 보다 먼저", t_off - on_at[1] >= 8000u && t_off - on_at[1] <= 8400u && t_e - on_at[1] >= 15000u && t_e - on_at[1] <= 15500u);
  for (int v = 2; v < 4; v++) { vv = v; jam = jv; boot(); press(); go(240); go(36); const int hz = m.o.comp; go(200); ck(v == 2 ? "거꾸로 두 번째에 풀림: 홀로 도는 것을 본 뒤에만 가열, 시각은 안 당겨짐" : "거꾸로 세 번째에 풀림: 같음", m.o.error == ERR_NONE && dirs[1] == 2 && dirs[v] == 2 && dirs[v + 1] == 1 && NEAR(off_at[v], on_at[1] + 30000u) && NEAR(on_at[v + 1], off_at[v] + 3000u) && t_off - on_at[1] >= 8000u && t_off - on_at[1] <= 8400u && !hz && m.o.comp); }
  // 돌다가 섬: 재시도 없이 지금대로
  jam = jm; jmid = 0; boot(); press(); go(60); jmid = 1; { const uint32_t a = t; go(30); ck("돌다가 걸림: 재시도 없이 E23 (5초 안)", att == 1 && !m.ds.cnt && m.o.err_detail == ERRD_DRUM_JAM && t_e - a <= 5500u); } jmid = 0;
  // 벨트: 축은 돎
  jam = 0; boot(); belt = 0; press(); go(30); ck("축은 도는데 드럼이 안 돎: 재시도 없이 3~5초에 E22 (초안 9)", att == 1 && !m.ds.cnt && m.o.err_detail == ERRD_BELT && t_e - on_at[0] >= 3000u && t_e - on_at[0] <= 5000u);
  jam = jx2; boot(); belt = 0; press(); go(40); ck("  재시도로 축이 돈 뒤 드럼이 안 돌아도 E22, 그 시도부터 늦추지 않음", att == 2 && m.o.err_detail == ERRD_BELT && t_e - on_at[1] <= 5000u && !m.o.comp);
  // 통신 없음
  jam = jx1; boot(); link = 0; press(); go(40); ck("모터 칩 통신 없음: 재시도 안 함", att == 1 && !m.ds.cnt && m.o.error != ERR_NONE);
  // 문
  jam = jx1; boot(); press(); go(5); door = 0; go(5); const int a0 = att; door = 1; go(30); ck("재시도 중 문을 열면 끝, 닫아도 저절로 안 돎", a0 == 1 && att == 1 && !m.o.drum_dir && m.o.error == ERR_NONE && m.c.state == ST_PAUSE_DOOR); press(); go(20); ck("  새로 누르면 처음부터 세 번", att == 4 && m.o.err_detail == ERRD_DRUM_JAM);
  // 지난 횟수가 다음에 안 쓰임
  jam = jr; { int ok = 1; for (int k = 0; k < 3; k++) { clr(); boot(); m.ds.cnt = (uint16_t)(k * 100); press(); go(300); ok &= att == 4 && dirs[1] == 2 && NEAR(on_at[1] - on_at[0], 243000u) && t_e - on_at[1] <= 15500u; } ck("지난 기동 안 됨 횟수가 시각·횟수·방향을 안 바꿈", ok); }
  // 전류를 준 시간: 어떤 때도 세 번 9초를 안 넘음
  printf("드럼 기동 재시도 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
