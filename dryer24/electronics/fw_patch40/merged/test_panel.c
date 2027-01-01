#include "panel_cmd.h"
#include "selftest_gate.h"
#include <stdio.h>
static int bad, n; static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격 %s\n", s); } }
int main(void) { uint8_t d[64] = {1}; PanelCtx idle = {1, 0, 0, STL_NONE, 8}, all = {1, 1, 1, STL_REFRIG, 8}, run = {0, 1, 0, STL_NONE, 8};
  int refc = 0; for (int c = 0; c < 256; c++) for (int l = 0; l < 64; l++) if ((c == 0 || c >= PC_END) && panel_cmd_ok(&all, (uint8_t)c, d, (uint8_t)l)) refc++; ck("목록 밖 명령은 어떤 길이든 거절", !refc);
  ck("원격 시작: 사람이 켠 때만", !panel_cmd_ok(&idle, PC_REMOTE_START, 0, 0) && !panel_cmd_ok(&run, PC_REMOTE_START, 0, 0)); PanelCtx a = idle; a.remote_armed = 1; a.sched_armed = 1; ck("원격 시작 허용", panel_cmd_ok(&a, PC_REMOTE_START, 0, 0)); ck("정지는 늘", panel_cmd_ok(&run, PC_STOP, 0, 0));
  ck("사본은 달라고 한 때만", !panel_cmd_ok(&idle, PC_CAL_COPY, d, 36) && panel_cmd_ok(&all, PC_CAL_COPY, d, 36) && !panel_cmd_ok(&all, PC_CAL_COPY, d, 32)); ck("코스 범위", panel_cmd_ok(&idle, PC_COURSE, d, 1) && (d[0] = 8, !panel_cmd_ok(&idle, PC_COURSE, d, 1)) && !panel_cmd_ok(&run, PC_COURSE, d, 1));
  int e = 0; for (int i = 0; i < 256; i++) { d[0] = (uint8_t)i; PanelCtx g = idle; g.st_level = STL_GENERAL; e += panel_cmd_ok(&idle, PC_SERVICE_ITEM, d, 1); e += panel_cmd_ok(&g, PC_SERVICE_ITEM, d, 1) != (i >= 1 && i <= SI_LAST_FREE && !stg_moves((uint8_t)i)); e += panel_cmd_ok(&all, PC_SERVICE_ITEM, d, 1) != (i >= 1 && i < SI_END && !stg_moves((uint8_t)i)); e += panel_cmd_ok(&run, PC_SERVICE_ITEM, d, 1); } ck("서비스 항목: 값 바꾸기는 서비스 버튼까지", !e);
  ck("빈 자료", !panel_cmd_ok(&all, PC_COURSE, 0, 1)); d[0] = 0xA1; d[1] = 5; ck("예약 24 h 넘음", !panel_cmd_ok(&a, PC_SCHEDULE, d, 2));
  d[0] = 30; d[1] = 0; ck("예약: 대기 때는 받음", panel_cmd_ok(&a, PC_SCHEDULE, d, 2));
  { PanelCtx r = a; r.sched_armed = 0; PanelCtx q = a; q.remote_armed = 0; uint8_t z[2] = { 0, 0 }; ck("예약 허용은 원격 허용과 따로 (인증 12-27)", !panel_cmd_ok(&r, PC_SCHEDULE, d, 2) && panel_cmd_ok(&q, PC_SCHEDULE, d, 2) && !panel_cmd_ok(&q, PC_REMOTE_START, 0, 0)); ck("0분 예약 거절 (인증 12-27)", !panel_cmd_ok(&a, PC_SCHEDULE, z, 2)); }
  { PanelCtx w = idle, r = a; w.sched_armed = 1; w.held = r.held = 1; ck("누르고 기다리는 중: 원격 허용 없으면 코스·시간·예약 못 바꿈", !panel_cmd_ok(&w, PC_COURSE, d, 1) && !panel_cmd_ok(&w, PC_TIMED, d, 2) && !panel_cmd_ok(&w, PC_SCHEDULE, d, 2) && panel_cmd_ok(&w, PC_STOP, 0, 0));
    uint8_t c1 = 1; ck("원격을 허용했으면 바꿈", panel_cmd_ok(&r, PC_COURSE, &c1, 1) && panel_cmd_ok(&r, PC_TIMED, d, 2) && panel_cmd_ok(&r, PC_SCHEDULE, d, 2)); }
  for (int l = STL_GENERAL; l <= STL_REFRIG; l++) { PanelCtx s = a; s.st_level = (uint8_t)l; ck("점검 중 예약·원격·코스 거절, 정지는 받음", !panel_cmd_ok(&s, PC_SCHEDULE, d, 2) && !panel_cmd_ok(&s, PC_REMOTE_START, 0, 0) && !panel_cmd_ok(&s, PC_COURSE, d, 1) && panel_cmd_ok(&s, PC_STOP, 0, 0)); }
  { uint8_t c1 = 1, c0 = 0, c2 = 2; PanelCtx s1 = a, h1 = a; s1.st_level = STL_GENERAL; h1.held = 1; h1.remote_armed = 0; ck("구김 방지: 켜기는 대기만, 끄기는 운전 중에도, 점검 중·이상한 값 거절", panel_cmd_ok(&a, PC_CREASE, &c1, 1) && !panel_cmd_ok(&run, PC_CREASE, &c1, 1) && panel_cmd_ok(&run, PC_CREASE, &c0, 1) && !panel_cmd_ok(&s1, PC_CREASE, &c0, 1) && !panel_cmd_ok(&h1, PC_CREASE, &c1, 1) && !panel_cmd_ok(&a, PC_CREASE, &c2, 1)); }
  d[0] = 150; d[1] = 0; PanelCtx sv = a; sv.st_level = STL_GENERAL; ck("시간 건조: 대기만, 점검·운전 중 거절", panel_cmd_ok(&a, PC_TIMED, d, 2) && !panel_cmd_ok(&sv, PC_TIMED, d, 2) && !panel_cmd_ok(&run, PC_TIMED, d, 2) && !panel_cmd_ok(&a, PC_TIMED, d, 1)); d[1] = 9; ck("시간 건조 분 범위", !panel_cmd_ok(&a, PC_TIMED, d, 2));
  printf("조작 기판 명령 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
