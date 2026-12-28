// 추위 H61·예열 대기·물받이 E21·IPM NTC E18 시험 (설계 12-26, QA 사양 + 법률 조건). 7 kg·10 kg 빌드 둘 다
#include "hp_ctrl.h"
#include "codes.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
static int bad = 0, n = 0;
#define CHECK(c, ...) do { n++; if (!(c)) { bad++; printf("틀림: " __VA_ARGS__); printf("\n"); } } while (0)
static HpCtrl c; static HpIn in; static HpOut o; static uint32_t T = 1000;
static int pre_seen, comp_seen, pump_seen, drum_seen;
static void base(float amb, float tdis) {
  memset(&in, 0, sizeof in); in.t_drum_in = amb; in.t_cond = amb; in.t_dis = tdis; in.t_hs = amb; in.v_in = 230; in.t_amb = amb; in.t_drum_out = amb;
  in.moist_pct = 40; in.door_closed = 1; in.door2 = 1; in.filter_in = 1; in.hp_switch_ok = 1;
}
static void go(uint32_t ms) { uint32_t e = T + ms; for (; T < e; T += 200) { in.t_ms = T; hp_step(&c, &in, &o); pre_seen |= o.preheat; comp_seen |= o.comp; pump_seen |= o.pump; drum_seen |= o.drum_dir; } }
static void clr(void) { pre_seen = comp_seen = pump_seen = drum_seen = 0; }
static void door_cycle(void) { in.door_closed = 0; in.door2 = 0; go(2000); in.door_closed = 1; in.door2 = 1; go(3000); }
static void press(void) { in.start_pressed = 1; go(400); in.start_pressed = 0; go(400); }
static int code(void) { return code_show(o.error, o.err_detail, 0, 0, 0, 0, o.warn_lint, o.blow_only, o.warn_filter, o.warn_sponge); }
static void fresh(void) { T += 10u * 3600000u; hp_init(&c, PRG_COTTON); memset(&o, 0, sizeof o); }   // 앞 시험의 4 시간·30 분 창 밖으로
int main(void) {
  memset(&hp_log, 0, sizeof hp_log);
  float lo = hp_param.hz_pts[0] > 0.0f ? hp_param.hz_pts[0] : hp_param.hz_min;
  // 1) 보통 방: 바로 운전, 예열 지령 없음
  fresh(); base(23, 22); go(1000); door_cycle(); clr(); press(); go(20000);
  CHECK(o.state == ST_RUN && !pre_seen, "보통 방 바로 운전 (상태 %d, 예열 %d)", o.state, pre_seen);
  // 2) 추운 방 5 °C 미만: 시작 거부 H61, 압축기·드럼·예열 없음
  fresh(); base(3, 3); go(1000); door_cycle(); clr(); press(); go(5000);
  CHECK(o.state == ST_IDLE && o.err_detail == ERRD_COLD_ROOM && code() == C_COLD_ROOM && !comp_seen && !drum_seen && !pre_seen, "3 °C 시작 거부 (상태 %d 세부 %d 코드 %d)", o.state, o.err_detail, code());
  base(4.9f, 6); go(60000); clr(); press(); go(5000); CHECK(o.state == ST_IDLE && code() == C_COLD_ROOM, "센서 하나 4.9 °C 도 거부");
  //    풀림: 모두 5 °C 이상 -> 펌프 60 s 확인, 물받이 정상이면 H61 지움
  base(12, 12); clr(); { int on = 0, run2 = 0, mx = 0; for (int k = 0; k < 150; k++) { go(200); if (o.pump) { on++; if (++run2 > mx) mx = run2; } else run2 = 0; } printf("  얼었던 펌프 첫 30초: 켜진 시간 %.1f초, 가장 길게 %.1f초\n", on * .2, mx * .2); CHECK(pump_seen && on <= 32 && mx <= 11 && o.err_detail == ERRD_COLD_ROOM, "풀린 뒤 펌프를 끊어 돌림 (%d)", on); }
  go(2000); CHECK(o.pump && o.err_detail == ERRD_COLD_ROOM, "30초 뒤 이어서 돌며 확인 중 (펌프 %d)", o.pump);
  go(33000); CHECK(!o.pump && o.err_detail == 0 && code() == 0, "펌프 확인 합격 뒤 H61 지움 (세부 %d)", o.err_detail);
  //    예열 없는 기계 (preheat_ok 0): 풀린 뒤 4 시간 기다림, "준비 중" 남은 분, 예열 지령 없음
  door_cycle(); clr(); press(); go(5000);
  CHECK(o.state == ST_PREHEAT && !o.preheat && o.wait_min > 230 && o.wait_min <= 240, "예열 없음 4 시간 대기 (상태 %d 남은 %u)", o.state, o.wait_min);
  go(3600000u); CHECK(o.state == ST_PREHEAT && !comp_seen && !drum_seen && !pre_seen && o.fan_pct == 0, "기다리는 동안 압축기·드럼·송풍·예열 없음");
  go(2u * 3600000u + 3000000u); CHECK(o.state == ST_PREHEAT, "4 시간 전에는 대기");
  for (int k = 0; k < 4000 && o.state == ST_PREHEAT; k++) go(1000);
  CHECK(o.state == ST_RUN, "4 시간 뒤 운전 (상태 %d)", o.state);
  go(5000); { int cap = 1; uint32_t e = T + 170000u; for (; T < e; T += 200) { in.t_ms = T; hp_step(&c, &in, &o); if (o.comp && fabsf(o.comp_hz - lo) > 0.01f) cap = 0; } CHECK(cap && comp_seen | o.comp, "기다린 뒤 첫 3 분 가장 낮은 점 %.1f Hz (지금 %.1f)", lo, o.comp_hz); }
  // 3) 예열 가능 (preheat_ok 1): 토출 8 °C, 방 20 °C -> 예열, 실내 −5 K·10 °C 이상에서 운전
  fresh(); base(20, 8); in.preheat_ok = 1; go(1000); door_cycle(); clr(); press(); go(2000);
  CHECK(o.state == ST_PREHEAT && o.preheat && o.ipm_fan && !o.comp && !o.drum_dir && o.wait_min == 120, "예열 시작 (상태 %d 예열 %d 남은 %u)", o.state, o.preheat, o.wait_min);
  for (int k = 0; k < 60 && o.state == ST_PREHEAT; k++) { in.t_dis += 0.25f; go(60000); }
  CHECK(o.state == ST_RUN && !o.preheat && in.t_dis >= 15.0f && in.t_dis < 15.5f, "토출 %.1f °C 에서 운전 (상태 %d)", in.t_dis, o.state);
  //    예열 중 문 열기: 취소, 닫아도 새 누름 전에는 대기
  fresh(); base(20, 8); in.preheat_ok = 1; go(1000); door_cycle(); press(); go(60000);
  in.door_closed = 0; go(1000); CHECK(o.state == ST_IDLE && !o.preheat, "예열 중 문 열림 -> 취소 (상태 %d)", o.state);
  in.door_closed = 1; clr(); go(60000); CHECK(o.state == ST_IDLE && !pre_seen, "문 닫아도 새 누름 전 예열 없음");
  //    방 15 °C 는 실내 −5 K 가 10 °C 라 토출 9 °C 면 예열
  fresh(); base(15, 9); in.preheat_ok = 1; go(1000); door_cycle(); press(); go(2000); CHECK(o.state == ST_PREHEAT && o.preheat, "15 °C 방 토출 9 °C 예열");
  in.t_dis = 10.0f; go(2000); CHECK(o.state == ST_RUN, "토출 10 °C 이면 운전 (상태 %d)", o.state);
  //    상한 120 분: 데워지지 않으면 예열을 멈추고 예열 없는 길로 기다림 (운전 안 함)
  fresh(); base(20, 8); in.preheat_ok = 1; go(1000); door_cycle(); press(); go(119u * 60000u); CHECK(o.preheat, "119 분 예열 중");
  go(2u * 60000u); CHECK(o.state == ST_PREHEAT && !o.preheat && !o.comp, "120 분 상한 뒤 예열 끔, 운전 안 함 (상태 %d 예열 %d)", o.state, o.preheat);
  in.t_dis = 15.5f; go(2000); CHECK(o.state == ST_RUN, "예열 없는 길: 토출이 실내 −5 K 면 운전");
  //    예열 금지 (plock) 로 바뀌면 바로 예열 끔
  fresh(); base(20, 8); in.preheat_ok = 1; go(1000); door_cycle(); press(); go(5000); in.preheat_ok = 0; go(1000); CHECK(o.state == ST_PREHEAT && !o.preheat, "예열 금지면 바로 끔");
  //    예열 중 다시 5 °C 미만 -> H61
  fresh(); base(20, 8); in.preheat_ok = 1; go(1000); door_cycle(); press(); go(5000); in.t_amb = 4; go(1000);
  CHECK(o.state == ST_IDLE && !o.preheat && code() == C_COLD_ROOM, "예열 중 추워짐 H61 (상태 %d 코드 %d)", o.state, code());
  base(20, 20); go(70000);   // 풀림 + 펌프 확인
  //    예열 중 센서 고장 -> 바로 고장 (센서 번호)
  fresh(); base(20, 8); in.preheat_ok = 1; go(1000); door_cycle(); press(); go(5000); in.t_dis = NAN; go(1000);
  CHECK(o.state == ST_FAULT && o.err_detail == ERRD_NTC_DIS && !o.preheat, "예열 중 토출 센서 고장 (상태 %d 세부 %d)", o.state, o.err_detail);
  // 4) E18: 대기 중 IPM NTC 없음 = 기록만, 시작하면 E18
  fresh(); base(23, 22); uint16_t nan0 = hp_log.svc_ipm_nan; in.t_hs = NAN; go(10000);
  CHECK(o.state == ST_IDLE && hp_log.svc_ipm_nan == nan0 + 1, "대기 중 IPM NTC 없음 기록만 (상태 %d 기록 %u)", o.state, hp_log.svc_ipm_nan);
  door_cycle(); press(); CHECK(o.state == ST_FAULT && o.error == ERR_SENSOR && code() == C_NTC_IPM, "시작하면 E18 (코드 %d)", code());
  fresh(); base(3, 3); in.t_hs = NAN; go(1000); door_cycle(); press(); CHECK(o.state == ST_IDLE && code() == C_COLD_ROOM, "추운 방이면 H61 이 E18 보다 먼저 (코드 %d)", code());
  base(20, 20); go(70000);
  // 5) 운전 중 물받이 높음
  fresh(); base(23, 22); go(1000); door_cycle(); press(); go(300000); CHECK(o.comp, "운전 중 압축기 켜짐");
  in.sump_hi = 1; go(4000); CHECK(o.comp, "물받이 4 s 는 걸러냄");
  go(13000); CHECK(!o.comp && o.pump && o.state == ST_RUN, "펌프 바로, 10 s 돌려도 높으면 압축기 끔 (압축기 %d 펌프 %d)", o.comp, o.pump);
  go(25000); in.sump_hi = 0; go(1000); CHECK(o.state == ST_RUN && !o.comp, "내려가면 계속 운전 (최소 정지 기다림)");
  go(200000); CHECK(o.comp, "3 분 뒤 압축기 다시 켬");
  in.sump_hi = 1; go(66000); CHECK(o.state == ST_PAUSE_TANK && o.error == ERR_NONE && !o.comp && !o.pump && o.fan_pct > 0, "60 s 더 높음 -> 물통 가득처럼 (상태 %d)", o.state);   // QA 12-27
  in.tank_full = 1; go(20000); in.tank_full = 0; go(2000); press(); go(1000); CHECK(o.state == ST_RUN, "물통을 비워 끼우고 누르면 이어서 (상태 %d)", o.state);
  go(66000); CHECK(o.state == ST_COOL && o.error == ERR_SENSOR && o.err_detail == C_PUMP_JAM && !o.comp && o.fan_pct > 0, "비운 뒤에도 높음 -> E21 식힘 (상태 %d 세부 %d 펌프 %d)", o.state, o.err_detail, o.pump);
  go(25u * 60000u); CHECK(o.state == ST_FAULT && code() == C_PUMP_JAM, "식힌 뒤 E21 (상태 %d 코드 %d)", o.state, code());
  // 6) 대기 중 물받이 높음: 펌프 한 번 60 s, 그래도 높으면 E21. 내려가면 아무 일 없음
  fresh(); base(23, 22); in.sump_hi = 1; clr(); go(30000); CHECK(o.pump && o.state == ST_IDLE, "대기 중 물받이 높음 펌프");
  in.sump_hi = 0; go(40000); CHECK(o.state == ST_IDLE && !o.pump && o.err_detail == 0, "대기 중 내려가면 정상");
  in.sump_hi = 1; go(70000); CHECK(o.state == ST_FAULT && code() == C_PUMP_JAM, "대기 중 60 s 뒤에도 높음 E21 (코드 %d)", code());
  // 7) 추위가 풀린 뒤 30 분 안의 물받이 높음 = H61 (펌프 얼음), 펌프 확인도 실패하면 이어서 두 번 -> E21
  fresh(); base(3, 3); go(1000); door_cycle(); press(); base(12, 12); go(70000); CHECK(o.err_detail == 0, "풀림");
  in.preheat_ok = 1; in.t_dis = 12; in.t_amb = 12; door_cycle(); press(); go(5u * 60000u); CHECK(o.state == ST_RUN, "풀린 뒤 운전 (상태 %d)", o.state);
  in.sump_hi = 1; go(70000); CHECK(o.state == ST_COOL && o.error == ERR_NONE && o.err_detail == ERRD_COLD_ROOM, "30 분 안 물받이 높음 -> H61 식힘 (상태 %d 오류 %d 세부 %d)", o.state, o.error, o.err_detail);
  go(185000u); CHECK(o.state == ST_IDLE && code() == C_COLD_ROOM, "식힌 뒤 대기 H61 (상태 %d 코드 %d)", o.state, code());
  go(70000); CHECK(o.state == ST_FAULT && code() == C_PUMP_JAM, "펌프 확인도 실패 -> 이어 두 번 E21 (상태 %d 코드 %d)", o.state, code());
  // 8) 추위 뒤 펌프 확인 실패 한 번은 H61 유지, 10 분 뒤 다시 확인해 합격하면 풀림
  fresh(); base(3, 3); in.sump_hi = 1; clr(); go(120000); CHECK(!pump_seen && o.err_detail == ERRD_COLD_ROOM && o.error == ERR_NONE, "추운 방에서 물받이 높음: 얼었을 수 있어 안 돌림 (펌프 %d 세부 %d)", pump_seen, o.err_detail);
  base(12, 12); go(5000); CHECK(pump_seen, "  풀리면 끊어 돌림"); in.sump_hi = 0; go(60000); CHECK(o.err_detail == 0 && !o.pump, "  빠지면 H61 지움");
  fresh(); base(3, 3); go(1000); door_cycle(); press(); base(12, 12); in.sump_hi = 1; go(70000);
  CHECK(o.state == ST_IDLE && code() == C_COLD_ROOM, "펌프 확인 실패 한 번 H61 유지 (상태 %d 코드 %d)", o.state, code());
  in.sump_hi = 0; go(11u * 60000u); CHECK(o.state == ST_IDLE && o.err_detail == 0, "10 분 뒤 다시 확인 합격 (세부 %d)", o.err_detail);
  //    법률: 어느 시험에서도 예열 지령은 preheat_ok 없이 나오지 않음, 날짜·시각 입력 없음 (HpIn 에 없음)
  fresh(); base(20, 8); in.preheat_ok = 0; go(1000); door_cycle(); clr(); press(); go(30u * 60000u); CHECK(!pre_seen && o.state == ST_PREHEAT, "예열 금지 기계는 예열 지령 없이 대기");
  // 9) QA 12-26: 압축기가 밖에서 멈춤 (전장 hp_comp_lost) -> 그때부터 3 분 안 켬
  fresh(); base(23, 22); go(1000); door_cycle(); press(); go(300000); CHECK(o.comp, "운전 중 압축기");
  hp_comp_lost(&c, T); clr(); go(170000); CHECK(!comp_seen && o.state == ST_RUN, "밖에서 멈춘 뒤 170 s 안 켬 (켬 %d)", comp_seen);
  go(20000); CHECK(o.comp, "3 분 뒤 다시 켬");
  printf("추위·예열·물받이 시험 %d, 불합격 %d\n", n, bad);
  return bad != 0;
}
