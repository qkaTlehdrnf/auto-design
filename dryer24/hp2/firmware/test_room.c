// 방 온도 판단 (H05·H06, 30·35 °C 감속). 센서는 앞 아래에 있어 운전 중 캐비닛 공기로 데워짐 (성능 어림 +1~4 K, 식는 데 약 1시간)
#include "hp_ctrl.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
static HpCtrl c; static HpIn in; static HpOut o; static uint32_t t = 1000; static int n, bad;
static int dryto; static float room, over = 4, rise, tc = 50, sens;
static void go(float sec, int door, int start) {
  for (int k = 0; k < (int)(sec * 2); k++) { t += 500; rise += ((o.comp ? over : 0) - rise) * 0.5f / (o.comp ? 900.0f : 1500.0f); sens = room + rise;
    memset(&in, 0, sizeof in); in.t_ms = t; in.t_drum_in = 45; in.t_cond = tc; in.t_dis = 70; in.t_hs = 50; in.v_in = 230; in.t_amb = sens; in.t_drum_out = 40; in.fan_rpm = 2800; in.filter_in = 255; in.hp_switch_ok = 1; in.moist_pct = dryto ? 0 : 40;
    in.door_closed = in.door2 = door; in.start_pressed = start && k < 4; hp_step(&c, &in, &o); } }
static void run(float sec) { hp_init(&c, PRG_COTTON); go(5, 0, 0); go(5, 1, 0); go(sec, 1, 1); }
static void rest(float sec) { go(sec, 0, 0); }
static void ck(const char* s, int ok) { n++; if (!ok) bad++; printf("%s %s (방 %.0f, 센서 %.1f, 안내 %d, %.1f Hz, 보조 팬 %d)\n", ok ? "합격" : "불합격", s, room, sens, o.warn_hot, o.comp_hz, o.aux_fan); }
int main(void) {
  room = 29; run(5400); ck("29 C 방: 센서가 33 C 까지 올라도 감속·안내 없음", o.comp && sens > 32.5 && o.comp_hz > 55 && !o.warn_hot);
  room = 24; rest(7200); run(5400); rest(300); run(900); ck("24 C 방, 5분 뒤 이어 돌림: 감속 없음", sens > 27 && o.comp_hz > 55 && !o.warn_hot); go(3600, 1, 0); rest(300); run(900); ck("  세 번째도", o.comp_hz > 55 && !o.warn_hot);
  rest(7200); room = 32; run(900); ck("32 C 방: 데우기 45 Hz", o.comp_hz > 44 && o.comp_hz < 46 && !o.warn_hot);
  rest(7200); room = 38; run(900); ck("38 C 방: H05, 45 Hz 까지, 보조 팬 고속", o.warn_hot == 5 && o.comp_hz > 44 && o.comp_hz < 46 && o.aux_fan == 2); rest(300); run(900); ck("  이어 돌려도 그대로", o.warn_hot == 5 && o.comp_hz > 44 && o.comp_hz < 46);
  rest(7200); room = 28; run(3600); room = 38; go(5400, 1, 0); ck("운전 중 방이 28 -> 38 C: H06 과 감속", o.warn_hot == 6 && o.comp_hz > 44 && o.comp_hz < 46); rest(300); run(900); ck("  바로 다시 시작: H05", o.warn_hot == 5);
  rest(7200); room = 24; run(900); ck("시원해진 뒤 2시간 쉬면 다시 정상", o.comp_hz > 55 && !o.warn_hot);
  rest(1800); room = 36; rise = 0; rest(1); run(900); ck("끝난 지 30분에 방이 정말 36 C 로 뛰면: 데워진 만큼 늦게라도 잡음", o.warn_hot == 6); tc = 63.2f; go(1, 1, 0); ck("  응축 63.2 C 면 감속은 바로", o.comp_hz < 41); tc = 66.5f; go(1, 1, 0); ck("  응축 66.5 C 면 바로 정지", !o.comp); tc = 50;
  rest(7200); room = 24; run(5400); rest(300); run(60); tc = 66.5f; go(.5f, 1, 0); ck("60분 안에 다시 시작 + 응축 66.5 C: 바로 정지 (QA)", !o.comp); tc = 50;
  rest(7200); room = 28; run(900); in.t_amb = NAN; { HpIn x = in; x.t_ms = t += 500; hp_step(&c, &x, &o); x.t_ms = t += 500; hp_step(&c, &x, &o); } ck("운전 중 센서 끊김: 가장 낮은 점", o.comp_hz < 28.5f && c.err_detail == ERRD_NTC_AMB);
  // 법률 12-27: 방 온도로는 압축기와 보조 팬만 바뀜. 송풍, 드럼, 필터 판정, 끝 판정은 같음
  { static uint8_t rec[2][40000]; uint32_t len[2]; for (int j = 0; j < 2; j++) { rest(7200); rise = 0; room = j ? 40 : 18; hp_log.hot5_n = 0; hp_init(&c, PRG_COTTON); go(5, 0, 0); go(5, 1, 0); uint32_t k = 0; dryto = 0; for (; k < 12000 && o.state != ST_DONE; k++) { if (k > 9000) dryto = 1; go(1, 1, k < 2); rec[j][k] = (uint8_t)(o.fan_pct ^ o.drum_dir << 5 ^ o.warn_filter << 7 ^ o.state << 1 ^ o.blow_only); } len[j] = k; dryto = 0; }
    ck("방 18 C 와 40 C: 송풍·드럼·필터·끝나는 때가 같음", len[0] == len[1] && len[0] > 9000 && len[0] < 12000 && !memcmp(rec[0], rec[1], len[0])); }
  printf("전체 %d, 불합격 %d\n", n, bad); return bad != 0; }
