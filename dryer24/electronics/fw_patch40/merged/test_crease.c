// 구김 방지 (마케팅·QA 12-27)
#include "hp_ctrl.h"
#include <stdio.h>
#include <string.h>
static HpCtrl c; static HpIn in; static HpOut o; static uint32_t t = 1000; static int n, bad; static float moist = 60, tdo = 30, tfan; static int hot, tank, fault, turns, dirs, heat, early; static float blow; static uint8_t was;
static void go(float sec, int door, int start) { for (int k = 0; k < (int)(sec * 5); k++) { t += 200; memset(&in, 0, sizeof in);
    in.t_ms = t; in.t_drum_in = 40; in.t_cond = 45; in.t_dis = 60; in.t_hs = 40; in.v_in = 230; in.t_amb = 23; in.t_drum_out = tdo; in.fan_rpm = o.fan_pct ? 2500 : 0; in.filter_in = 1; in.hp_switch_ok = 1; in.moist_pct = moist; in.tank_full = tank; in.mot_fault = fault;
    in.door_closed = in.door2 = door; in.start_pressed = start && k < 4; hp_step(&c, &in, &o);
    if (o.drum_dir && !was) { turns++; dirs |= o.drum_dir; if (blow < 29) early++; } was = o.drum_dir; blow = o.fan_pct ? blow + .2f : 0; heat |= o.comp || o.aux_fan || o.pump || o.preheat; tfan += o.drum_dir ? .2f : 0; } }
static void ck(const char* s, int ok) { n++; if (!ok) bad++; printf("%s %s (상태 %d, 드럼 %d, 송풍 %d, 오류 %d/%d)\n", ok ? "합격" : "불합격", s, o.state, o.drum_dir, o.fan_pct, o.error, o.err_detail); }
static void dry(int set) { tank = fault = 0; tdo = 30; moist = 60; go(5, 0, 0); hp_init(&c, PRG_COTTON); hp_crease(set); go(3, 1, 0); go(2, 1, 1); go(1800, 1, 0); moist = 0; if (hot) tdo = 58; for (int k = 0; k < 5000 && o.state != ST_DONE && o.state != ST_CREASE; k++) go(1, 1, 0); turns = dirs = heat = early = 0; tfan = 0; }
int main(void) {
  dry(0); ck("설정 안 함: 그냥 끝", o.state == ST_DONE); go(3600, 1, 0); ck("  드럼 안 움직임", !turns);
  dry(1); ck("켜면 건조 끝 뒤 구김 방지, 끝 소리와 필터 알림", o.state == ST_CREASE && o.buzzer && o.warn_lint); go(255, 1, 0); ck("  쉼", !turns && !o.fan_pct); go(30, 1, 0); ck("  드럼 앞에 송풍 먼저 (25초 넘게)", !turns && o.fan_pct == 60); go(10, 1, 0); ck("  그 뒤 드럼", o.drum_dir && o.fan_pct == 60); go(1505, 1, 0); ck("  30분까지 6번", turns == 6);
  go(5300, 1, 0); ck("  2시간 안쪽: 계속", o.state == ST_CREASE); go(110, 1, 0); ck("  120분에 끝", o.state == ST_DONE); printf("  돈 횟수 %d, 합 %.0f 초\n", turns, tfan); ck("  두 방향, 열·압축기·펌프·보조 팬 없음, 송풍 30초 전에 드럼 안 돎", turns == 15 && dirs == 3 && !heat && !early); turns = 0; go(3600, 1, 0); ck("  끝난 뒤 안 움직임", !turns);
  dry(1); go(295, 1, 0); go(1, 0, 0); ck("도는 중 문을 열면 바로 멈추고 끝", o.state == ST_DONE && !o.drum_dir && !o.fan_pct); turns = 0; go(3600, 1, 0); ck("  닫아도 다시 안 돎", !turns);
  dry(1); go(60, 1, 0); go(1, 1, 1); ck("시작을 누르면 끝", o.state == ST_DONE); go(600, 1, 0); ck("  새 운전으로 이어지지 않음", o.state == ST_DONE && !heat);
  dry(1); go(60, 1, 0); hp_crease(0); go(1, 1, 0); ck("도는 중 끄면 끝", o.state == ST_DONE);
  tdo = 30; hot = 1; dry(1); hot = 0; ck("20분 식혀도 출구 58 C: 구김 방지 안 함", o.state == ST_DONE);
  dry(1); tank = 1; go(295, 1, 0); ck("물통이 가득이어도 돎", o.state == ST_CREASE && o.drum_dir);
  dry(1); go(295, 1, 0); fault = ERRD_BELT; go(2, 1, 0); ck("벨트 끊김: 드럼 멈춤", !o.drum_dir && o.err_detail == ERRD_BELT);
  dry(1); go(60, 1, 0); tdo = 91; go(3, 1, 0); ck("출구 91 C: E50", o.state == ST_FAULT && o.error == ERR_FIRE); memset(&hp_log, 0, sizeof hp_log);
  hp_crease_quiet(1); dry(1); go(7100, 1, 0); int early20 = early; go(120, 1, 0); printf("  저소음: %d 번\n", turns); ck("저소음: 6번, 송풍 먼저, 120분에 끝", turns == 6 && dirs == 3 && !early && !early20 && o.state == ST_DONE); hp_crease_quiet(0);
  dry(1); hp_log.refc = 1; go(1, 1, 0); ck("누설 의심: 구김 방지 멈춤", o.state != ST_CREASE && !o.drum_dir); hp_log.refc = 0;
  printf("전체 %d, 불합격 %d\n", n, bad); return bad != 0; }
