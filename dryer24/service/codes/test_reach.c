// 진짜 hp_ctrl.c 를 돌려, 펌웨어가 내는 고장이 표의 코드에 실제로 도달하는지 본다 (QA 12-26: 나올 수 없는 코드 잡기).
//   gcc -I<펌웨어 폴더> test_reach.c <펌웨어 폴더>/hp_ctrl.c -lm && ./a.out     고압 스위치는 수동 복귀 (인증 확정 12-26): 첫 열림 5초 안에 35, 스위치를 되돌리고 전원을 다시 넣어도 잠김 유지
#include <stdio.h>
#include <math.h>
#include <string.h>
#include <unistd.h>
#include <sys/wait.h>
#include "hp_ctrl.h"
enum { S_OK, S_IN, S_OUT, S_COND, S_DIS, S_AMB, S_DOORMIS, S_NOOPEN, S_HPS, S_HPS0, S_DISHOT, S_FIRE, S_IPM, S_WET, S_TANK, S_DOOR, S_NOFILT, S_SOFT5, S_LONGTANK, S_CHSTUCK, S_HPSOFF, S_N };
static const char* NM[] = {"정상", "입구 센서", "출구(화재) 센서", "응축 센서", "토출 센서", "실내 센서", "문 두 채널 다름", "문 열림 못 봄", "운전 중 진짜 고압", "처음부터 스위치 열림", "토출 과열", "화재", "IPM 과열", "안 마름", "물통", "문 열림", "필터 없음", "응축 온도 제한 5번", "물통 6시간 정지 뒤 재개", "문 채널 붙음 3번", "돈 뒤 정지 중 스위치 열림"};
static const int WE[] = {0, 1, 1, 1, 1, 0, 1, 0, 2, 2, 2, 4, 5, 3, 0, 0, 0, 3, 0, 1, 2}, WD[] = {0, 10, 12, 15, 16, 17, 29, 60, 35, 36, 34, 0, 0, 0, 0, 0, 0, 4, 0, 29, 35};
int main(void) {
  int bad = 0;
  for (int s = 0; s < S_N; s++) {   // 펌웨어의 static 변수가 섞이지 않게 고장마다 새 프로세스
    fflush(stdout); int pid = fork(), st; if (pid) { waitpid(pid, &st, 0); bad += WEXITSTATUS(st) != 0; continue; }
    HpCtrl c; HpIn in; HpOut o; memset(&hp_log, 0, sizeof hp_log); memset(&o, 0, sizeof o); if (s == S_SOFT5) hp_param = HP_PARAM_7CC_PTS; hp_init(&c, PRG_COTTON);
    int ran = 0;
    int open = 0, ge = 0, gd = 0, tank = 0, door = 0, nof = 0; float tds = 60; uint32_t tfix = 0, tcode = 0;
    for (uint32_t t = 0; t < 12u * 3600u * 1000u; t += 1000) {
      memset(&in, 0, sizeof in); in.t_ms = t; float h = t / 3.6e6f; int run = t > 120000;
      in.t_drum_in = 55; in.t_cond = 50; in.t_dis = tds; in.t_hs = 50; in.v_in = 230; in.t_amb = 23; in.t_drum_out = 38; in.fan_rpm = 2800; in.door2 = 1; in.filter_in = 255; in.hp_switch_ok = 1;
      in.moist_pct = s == S_WET ? 60 : fmaxf(60 - 20 * h, 0.5f); in.door_closed = (s == S_NOOPEN) ? 1 : t >= 5000; in.door2 = in.door_closed; in.start_pressed = t >= 10000 && t < 12000;
      if (run) switch (s) {
        case S_IN: in.t_drum_in = NAN; break; case S_OUT: in.t_drum_out = NAN; break; case S_COND: in.t_cond = NAN; break; case S_DIS: in.t_dis = NAN; break; case S_AMB: in.t_amb = NAN; break;
        case S_DOORMIS: in.door2 = 0; break; case S_FIRE: in.t_drum_out = 95; break; case S_IPM: in.t_hs = 110; break; case S_TANK: in.tank_full = 1; break; case S_DOOR: in.door_closed = in.door2 = 0; break;
        case S_DISHOT: tds = o.comp ? 130 : 60; in.t_dis = tds; break;
        case S_HPS: if (o.comp && !open && t - tfix > 60000) { open = 1; tfix = t; } in.hp_switch_ok = !open; break; }
      if (s == S_SOFT5 && o.comp && run) in.t_cond = 70;
      if (s == S_LONGTANK) { if (t >= 3600000u && t < 7u * 3600000u) in.tank_full = 1; if (t >= 7u * 3600000u + 60000u && t < 7u * 3600000u + 62000u) in.start_pressed = 1; }
      if (s == S_CHSTUCK && t > 5000) { uint32_t p = t % 60000u; if (p >= 20000 && p < 30000) in.door_closed = 0; in.door2 = 1; in.start_pressed = p >= 40000 && p < 42000; }   // 걸쇠 스위치만 열림을 봄, 홀은 닫힘에 붙음
      if (s == S_HPSOFF) { ran |= o.comp; if (ran && t >= 3600000u && t < 3660000u) in.tank_full = 1; if (t >= 3610000u) in.hp_switch_ok = 0; if (t >= 3700000u && t < 3702000u) in.start_pressed = 1; }   // 물통 정지로 압축기가 꺼진 뒤 열리고 다시 시작
      if (s == S_HPS0) in.hp_switch_ok = 0;
      if (s == S_NOFILT) in.filter_in = 0;
      hp_step(&c, &in, &o);
      tank |= o.state == ST_PAUSE_TANK; door |= o.state == ST_PAUSE_DOOR; nof |= c.warn_lint == 2;
      if ((o.error || (o.err_detail && s != S_AMB)) && !tcode) tcode = t;
      if (o.error || o.err_detail) { ge = o.error; gd = o.err_detail; }
      if (o.state == ST_FAULT || o.state == ST_DONE) break;
    }
    int lock = 1; long late = 0;
    if (s == S_HPS) { late = (long)tcode - (long)tfix; HpCtrl c2; hp_init(&c2, PRG_COTTON); lock = c2.state == ST_FAULT; if (late > 5000 || !lock) printf("      첫 열림 뒤 %ld초 만에 표시, 전원 다시 넣은 뒤 잠김 %s\n", late / 1000, lock ? "유지" : "풀림"); }
    int wd = WD[s], ok = late <= 5000 && lock && ge == WE[s] && gd == wd && ((s != S_TANK && s != S_LONGTANK) || tank) && (s != S_LONGTANK || o.state == ST_DONE) && (s != S_DOOR || door) && (s != S_NOFILT || nof);
    printf("%s %-28s 나온 값 error %d detail %d, 표는 error %d detail %d%s\n", ok ? "맞음" : "틀림", NM[s], ge, gd, WE[s], wd, "");
    fflush(stdout); _exit(!ok);
  }
  printf("틀림 %d\n", bad); return bad != 0;
}
