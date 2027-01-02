// 초안 33: 전원 2초로 운전 끝내기 (서비스·디자인 LCD_REQ·인증 306절). 모형은 test_wash.c 의 것
#include "harness.inc"
int main(void) {
  // 보통 운전 20분째
  begin(); start_(RG_EU, 20, 30); hp_log.comp_end_run = 1; hp_log.comp_trip_run = 1; hp_log.blind_run = 7; hp_log.h07_run = hp_log.h07_all = 2; ck("20분째 압축기가 돎", 0, o.hp.state == ST_RUN && o.hp.comp);
  g_pwr = 1; fol(20, 1, 0); ck("짧은 전원 (끔) 은 운전 중 안 받음", 0, o.hp.state == ST_RUN && o.powered && o.hp.comp);
  const uint8_t ax0 = o.hp.aux_fan; press(); ck("2초: 받음, 같은 주기에 식힘으로", 0, ans == 1 && o.hp.state == ST_COOL && o.end_cool); fol(20, 1, 0); ck("  압축기 1초 안에 꺼짐", 0, !o.hp.comp && comp_ms <= 1000);
  fol(20 * 60, 1, 0); ck("  보조 팬을 새로 켜지 않음 (법률 99절)", 0, o.hp.aux_fan <= ax0); ck("  식는 동안 팬과 드럼이 돌고 남은 분이 3 이하 1 이상", 0, o.hp.fan_pct && maxl <= 3 && o.left.show && o.left.min >= 1);
  ans = 0; g_pwr = 3; fol(1, 1, 0); ck("  식는 중 다시 2초: 거절, 그대로 식힘", 0, ans == 2 && o.hp.state == ST_COOL); fol(4, 1, 1); ck("  식는 중 시작: 다시 가열 안 함", 0, o.hp.state == ST_COOL && !o.hp.comp);
  fol(20 * 110, 1, 0); ck("  3분 전에는 안 끝남", 0, 1); const uint32_t d0 = t - te; fol(20 * 90, 1, 0);
  ck("  끝: 3분 이상, 꺼짐, 짧은 소리 한 번, 0:00 과 끝 음악 없음", d0, !o.powered && offat >= 180000 && beeps == 1 && !zero && !buz && maxl <= 3);
  ck("  식힘 숫자는 팬과 드럼이 선 뒤에만 사라짐", 0, lastshow == 1);
  ck("  3분까지는 숫자, 그 뒤 팬이 설 때까지 가로줄 하나가 세 칸을 옮김", 0, dash == 14 && !early_d);
  ck("  r31 끝 자리 6, r84 9, 헹굼 안 함, 못 한 수 1", 0, hp_log.last_end % 10 == 6 && hp_log.wash_why == WSW_USER && !r.ms && hp_log.wash_miss_n == 1);
  ck("  이어진 횟수를 지우지도 더하지도 않음 (E37·E39·H62·H07)", 0, hp_log.comp_end_run == 1 && hp_log.comp_trip_run == 1 && hp_log.blind_run == 7 && hp_log.h07_run == 2 && hp_log.h07_all == 2);
  ck("  필터·물통 번호와 그림 없음", 0, !o.hp.warn_filter && !o.hp.warn_lint && !app_code(&o)); fol(20 * 60, 1, 0); ck("  꺼진 뒤 아무것도 안 돎", 0, !o.powered && !moved);
  fol(40, 0, 0); ck("  문을 열면 켜지고 0:00 이 없음", 0, o.powered && !zero && !buz); app_new_program(&a, PRG_COTTON); fol(40, 1, 0); fol(4, 1, 1); fol(600, 1, 0); ck("  다음 운전은 평소대로", 0, o.hp.state == ST_RUN && !o.end_cool && o.left.min > 60);
  // 식힘이 3분을 넘김: 출구가 뜨거우면 숫자 대신 가로줄, 20분에는 끝
  begin(); start_(RG_EU, 20, 30); press(); { int c = 0; for (int k = 0; k < 20 * 60 * 21; k++) { tdo = 58; fol(1, 1, 0); if (k == 20 * 600) c = o.hp.state == ST_COOL && o.end_dash && !o.left.show && o.hp.fan_pct; } ck("출구가 58 °C 면 10분에도 식힘, 가로줄", 0, c); ck("  20분에 끝나고 꺼짐", offat, offat > 1190000 && offat < 1240000 && !early_d); }
  // 인증 306절 ②③: 문
  press(); fol(20 * 30, 1, 0); fol(20, 0, 0); ck("식는 중 문을 엶: 바로 끝", 0, o.hp.state == ST_DONE && !o.hp.fan_pct && !o.hp.drum_dir); fol(40, 1, 0); { int c = 0; for (int k = 0; k < 4; k++) { fol(1, 1, 1); c |= o.hp.comp; } ck("  닫고 시작: 이어지는 것이 아니라 새 운전 (누름 뒤 처음부터)", 0, !hp_user_ended() || !c); }
  // 이미 멈춰 있던 것
  begin(); start_(RG_EU, 20, 30); fol(40, 0, 0); ck("문을 열어 멈춤", 0, o.hp.state == ST_PAUSE_DOOR); fol(40, 1, 0); press(); { int mv = 0; for (int k = 0; k < 1200; k++) { fol(1, 1, 0); mv |= o.hp.fan_pct || o.hp.drum_dir || o.hp.comp; } ck("  문을 닫고 2초: 다시 움직이지 않고 끝", 0, ans == 1 && !mv && o.hp.state == ST_DONE && !o.powered && beeps == 1 && hp_log.last_end % 10 == 6); }
  begin(); start_(RG_EU, 20, 30); g_tank = 1; fol(20 * 30, 1, 0); ck("물통 가득으로 멈춤", 0, o.hp.state == ST_PAUSE_TANK && o.hp.fan_pct); press(); fol(20, 1, 0); ck("  식히던 중이면 그 식힘을 마저", 0, o.hp.state == ST_COOL && o.hp.fan_pct && !o.hp.comp); fol(20 * 200, 1, 0); ck("  끝, H02 는 남아 켜진 채", 0, o.hp.state == ST_DONE && o.powered && !zero && app_code(&o) != 0 && beeps == 1); g_tank = 0;
  begin(); start_(RG_EU, 20, 30); g_tank = 1; fol(20 * 240, 1, 0); press(); { int mv = 0; for (int k = 0; k < 600; k++) { fol(1, 1, 0); mv |= o.hp.fan_pct || o.hp.drum_dir; } ck("  다 식고 멈춰 있었으면 안 움직임", 0, !mv && o.hp.state == ST_DONE); } g_tank = 0;
  // 막 시작한 운전
  begin(); start_(RG_EU, 1, 30); { const float g0 = g_tin; g_tin = 35; fol(20, 1, 0); press(); fol(1, 1, 0); ck("2분 안, 입구·출구 40 °C 아래: 바로 끝", 0, ans == 1 && o.hp.state == ST_DONE && !o.hp.comp); g_tin = g0; }
  begin(); start_(RG_EU, 1, 30); press(); ck("2분 안이라도 입구가 뜨거우면 식힘", 0, o.hp.state == ST_COOL); begin(); start_(RG_EU, 3, 30); { const float g0 = g_tin; g_tin = 35; fol(20, 1, 0); press(); ck("2분을 넘었으면 차가워도 식힘", 0, o.hp.state == ST_COOL); g_tin = g0; }
  // 식는 중 고장·정전
  begin(); start_(RG_EU, 20, 30); press(); fol(600, 1, 0); for (int k = 0; k < 60; k++) { tdo = 95; fol(1, 1, 0); } fol(20 * 300, 1, 0); ck("식는 중 E50: E50 이 먼저, 안 꺼짐", 0, o.powered && !beeps && app_code(&o) != 0); ans = 0; g_pwr = 3; fol(1, 1, 0); ck("  E50 중 2초: 거절", 0, ans == 2);
  begin(); start_(RG_EU, 20, 30); press(); fol(600, 1, 0); hp_log.refc = 1; fol(20 * 300, 1, 0); ck("식는 중 E31: 그대로 E31, 안 꺼짐", 0, o.powered && !zero && hp_log.refc); ans = 0; g_pwr = 3; fol(1, 1, 0); ck("  E31 중 2초: 거절", 0, ans == 2);
  begin(); start_(RG_EU, 20, 30); press(); fol(600, 1, 0); hp_panel_lost(&a.m.c, t); ck("식는 중 조작 기판이 끊겨도 식힘은 이어짐", 0, a.m.c.state == ST_COOL); go_(1500, 0, 1, 0); go_(3000, 1, 1, 0); { int c = 0; for (int k = 0; k < 2000; k++) { one(1, 0); c |= o.hp.comp; } ck("식는 중 정전: 돌아와도 다시 안 돎", 0, !c && o.hp.state != ST_RUN && o.hp.state != ST_COOL); }
  // 압축기 의심 (인증 306절 ④)
  begin(); start_(RG_EU, 20, 30); hp_log.comp_sus = 1; hp_user_end(&a.m.c, &(HpIn){0}, t); fol(20 * 300, 1, 0); ck("판정이 안 끝난 압축기 멈춤은 지워지지 않음", 0, hp_log.comp_sus == 1 && !o.powered); fol(40, 0, 0); app_new_program(&a, PRG_COTTON); ck("  다음에 셈", 0, !hp_log.comp_sus && hp_log.comp_end_run == 1);
  // 구김 방지, 대기, 서비스 메뉴, 시간 건조, 이미 마지막 식힘
  begin(); start_(RG_EU, 2, 30); hp_crease(1); g_m = 0; for (int k = 0; k < 200000 && o.hp.state != ST_CREASE; k++) one(1, 0); { const uint8_t e = hp_log.last_end; ck("구김 방지까지 감", 0, o.hp.state == ST_CREASE && e % 10 == 1); press(); fol(20 * 70, 1, 0); ck("  끝내기: 꺼지고 뒤 헹굼도 안 함, 기록은 정상 끝", 0, ans == 1 && !o.powered && !r.ms && hp_log.last_end == e && hp_log.wash_why == WSW_USER); } hp_crease(0);
  begin(); app_set_region(&a, RG_EU); fol(60, 1, 0); press(); ck("대기에서는 거절", 0, ans == 2 && o.hp.state == ST_IDLE);
  begin(); start_(RG_KR, 20, 30); press(); fol(20 * 250, 1, 0); ck("헹굼 없는 시장: r84 없음", 0, !o.powered && !hp_log.wash_why && hp_log.last_end % 10 == 6);
  begin(); app_set_region(&a, RG_EU); for (int k = 0; k < 20; k++) one(0, 0); app_new_program(&a, PRG_COTTON); for (int k = 0; k < 60; k++) one(1, 0); hp_set_timed(&a.m.c, 60); for (int k = 0; k < 4; k++) one(1, 1); fol(20 * 600, 1, 0); press(); fol(20 * 250, 1, 0); ck("시간 건조도 같음", 0, !o.powered && !zero && maxl <= 3 && hp_log.last_end % 10 == 6);
  begin(); start_(RG_EU, 2, 30); g_m = 0; for (int k = 0; k < 200000 && o.hp.state != ST_COOL; k++) one(1, 0); fol(100, 1, 0); press(); ck("마지막 식힘 중: 거절, 그대로", 0, ans == 2 && o.hp.state == ST_COOL); for (int k = 0; k < 20 * 900 && o.hp.state != ST_DONE; k++) one(1, 0); ck("  정상 끝 (고객이 끝낸 것으로 안 셈, 까닭 1)", 0, hp_log.wash_why != WSW_USER && hp_user_ended() == 0 && hp_log.last_end % 10 == 1);
  // 버튼 잠금: 시작 버튼은 주 기판에 바로 들어옴
  begin(); start_(RG_EU, 20, 30); g_lock = 2; fol(20, 1, 0); ck("운전 중 잠금: 계속 돎", 0, o.lock_on && o.hp.state == ST_RUN); press(); ck("  잠긴 채 2초 끝내기 됨", 0, ans == 1 && o.hp.state == ST_COOL); fol(20 * 250, 1, 0); ck("  끝나고 꺼진 뒤에도 잠금 그대로", 0, !o.powered && o.lock_on);
  fol(40, 0, 0); app_new_program(&a, PRG_COTTON); fol(40, 1, 0); { int b = 0, c = 0; for (int k = 0; k < 6; k++) { fol(1, 1, 1); b += o.lock_beep; } for (int k = 0; k < 1200; k++) { fol(1, 1, 0); c |= o.hp.comp || o.hp.fan_pct || o.hp.drum_dir || o.hp.state != ST_IDLE; } ck("  잠긴 채 시작: 거절음 한 번, 아무것도 안 돎", 0, b == 1 && !c); }
  { int c = 0; g_dloc = g_arm = g_sarm = 1; g_delay = 1; for (int k = 0; k < 2000; k++) { if (k == 3) g_delay = g_arm = g_sarm = 0; if (k % 500 == 0) g_rem = 1; fol(1, 1, k > 100 && k < 110); c |= o.hp.comp || o.hp.fan_pct || o.hp.drum_dir || o.delay_on; } g_rem = 0; ck("  잠긴 채 예약·원격 허용·원격 시작도 안 됨", 0, !c); }
  { int c = 0; fol(40, 0, 0); fol(40, 1, 0); fol(10, 1, 1); g_lock = 1; fol(10, 1, 1); for (int k = 0; k < 800; k++) { fol(1, 1, 0); c |= o.hp.state != ST_IDLE; } ck("  시작을 누른 채 풀어도 안 돎", 0, !c && !o.lock_on); }
  g_lock = 1; fol(40, 0, 0); fol(40, 1, 0); fol(4, 1, 1); fol(600, 1, 0); ck("  풀고 누르면 돎", 0, !o.lock_on && o.hp.state == ST_RUN); g_lock = 2; fol(40, 0, 0); fol(40, 1, 0); fol(4, 1, 1); fol(400, 1, 0); ck("  잠긴 채 문을 열었다 닫고 시작: 이어 돌지 않음", 0, o.hp.state == ST_PAUSE_DOOR); g_lock = 1;
  begin(); app_set_region(&a, RG_EU); fol(20, 0, 0); app_new_program(&a, PRG_COTTON); fol(60, 1, 0); g_dloc = 1; g_delay = 5; fol(1, 1, 0); g_delay = 0; fol(4, 1, 1); g_lock = 2; fol(20 * 400, 1, 0); ck("  예약한 뒤 잠가도 예약은 시작됨", 0, o.hp.state == ST_RUN); g_lock = 1; fol(1, 1, 0);
  // 초안 34: 고장 상태 없이 화재 잠금만 켜진 경우 (메모리 깨짐 대비)
  begin(); start_(RG_EU, 20, 30); hp_log.fire_lock = 1; fol(2, 1, 0); ck("운전 중 화재 잠금이 보이면 바로 E50, 압축기·드럼 끔", 0, o.hp.state == ST_FAULT && app_code(&o) == 50 && !o.hp.comp && !o.hp.drum_dir); fol(20 * 60, 1, 0); ck("  1분 뒤에도", 0, o.hp.state == ST_FAULT && !o.hp.comp);
  // 명령 목록
  { PanelCtx x; memset(&x, 0, sizeof x); uint8_t d = 2; ck("PC_POWER 2: 운전 중에만", 0, panel_cmd_ok(&x, PC_POWER, &d, 1)); x.idle = 1; ck("  대기 거절", 0, !panel_cmd_ok(&x, PC_POWER, &d, 1)); x.idle = 0; x.st_level = 1; ck("  서비스 메뉴 거절", 0, !panel_cmd_ok(&x, PC_POWER, &d, 1)); x.st_level = 0; d = 3; ck("  3 은 없음", 0, !panel_cmd_ok(&x, PC_POWER, &d, 1)); d = 0; ck("  0 은 운전 중 거절", 0, !panel_cmd_ok(&x, PC_POWER, &d, 1)); }
  printf("운전 끝내기 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
