// 안전 회로 모형 + RX26T 흉내 + 드럼·송풍기 모형 + 앱 전체 (전장 2026-12-26). 모형 값은 가정
#include "rl78_app.h"
#include "ntc_plant.h"
#include "ntc_conv.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
#include <unistd.h>
#include <sys/wait.h>
#define DT 50
enum { OK, BELT, JAM, HALL, BLOW, LINK, FROZEN, NOISE5, HANG_JAM, DOOR, LATE_BELT, BLOW_COOL, BLOW_NEVER, BLOW_SLOW, NK };
static const char* N[] = {"정상 운전 끝까지", "벨트 끊김", "드럼 걸림", "홀 센서 고장", "송풍기 멈춤", "통신 끊김", "통신이 같은 값만 되풀이", "묶음 20 % 깨짐", "걸림 (첫 기동부터)", "문 여닫고 다시 시작", "벨트 끊긴 채 시작", "식힘 중 송풍기 멈춤", "송풍기가 처음부터 안 돎", "송풍기가 200 rpm 으로만 돎"};
static const int WANT[] = {0, 22, 23, 22, 25, 46, 46, 0, 23, 0, 22, 25, 25, 25};
static float inv(float T) { float lo = 0.011f, hi = 0.969f; for (int i = 0; i < 40; i++) { float m = (lo + hi) / 2; if (ntc_c(m) > T) lo = m; else hi = m; } return (lo + hi) / 2; }
static float invd(float T) { float lo = 0.011f, hi = 0.969f; for (int i = 0; i < 40; i++) { float m = (lo + hi) / 2; if (ntc_dis_c(m) > T) lo = m; else hi = m; } return (lo + hi) / 2; }
static int one(int k, uint32_t tf, float* lat) {
  App a; AppIn in; AppOut o; memset(&o, 0, sizeof o); memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); app_init(&a, PRG_COTTON);
  float w = 0, th = 0, fan = 0, vf = 0, vc = 0; uint8_t q = 0, pb = 0, f[LINK_LEN], fz[LINK_LEN], seq = 0; int have = 0, ran = 0, off = 0, done = 0; uint32_t rnd = 1, tfire = 0; float moist = 60; *lat = 0;
  uint32_t t0 = 0xFFF00000u;                                              // 시계가 운전 중에 넘침
  for (uint32_t n = 0; n < 7200000u; n += DT) { uint32_t t = t0 + n; memset(&in, 0, sizeof in); in.t_ms = t; int bad = n >= tf;
    int dop = n < 5000 || (k == DOOR && n >= 1200000u && n < 1230000u); uint8_t D = !dop; in.door_a = in.door_b = D;
    in.start_btn = (n >= 10000 && n < 10200) || (k == DOOR && n >= 1240000u && n < 1240200u);
    in.cmp_fire = o.safe.tst_fire; tfire = in.cmp_fire ? tfire + DT : 0; if (!D || o.safe.latch_clr || tfire >= 1200) q = 0; else if (in.start_btn && !pb) q = 1; pb = in.start_btn; in.latch_q = q;
    uint8_t e1 = D && q && !in.cmp_fire, e2 = e1 && !o.safe.tst_hps; float dec = expf(-DT / 60.f); vf = e1 ? 15 : vf * dec; vc = e2 ? 15 : vc * dec; in.hp_switch_ok = 1; in.filter_in = 255;
    int mot = vf > 10, jam = (k == JAM && bad) || k == HANG_JAM, cut = (k == BELT && bad) || k == LATE_BELT;
    float tg = mot && o.hp.drum_dir && !jam ? 46.f : 0.f, dt = cut || jam ? 0 : tg; w += dt - w > 2.3f ? 2.3f : dt - w < -2.3f ? -2.3f : dt - w; float p = th; th += w / 60.f * DT * .001f * 2.f;
    if (floorf(th) != floorf(p) && !(k == HALL && bad)) { in.hall_new = 1; in.hall_ms = t; }
    int bl = (k == BLOW && bad) || (k == BLOW_COOL && o.hp.state == ST_COOL) || k == BLOW_NEVER; float ft = mot && o.hp.fan_pct && !bl ? 28.f * o.hp.fan_pct : 0; if (k == BLOW_SLOW && bad && ft > 200) ft = 200; fan += (ft - fan) * .03f;
    if (n % 100u == 0) { RxStat r = {++seq, tg > 0 ? RXF_DRUM_TURN : 0, 230, vf, vc, 55, fan}; link_pack(f, &r); if (!bad) memcpy(fz, f, LINK_LEN);
      if (k == LINK && bad) in.frame = NULL; else if (k == FROZEN && bad) in.frame = fz; else in.frame = f;
      if (k == NOISE5) { rnd = rnd * 1103515245u + 12345u; if ((rnd >> 16) % 5u == 0) f[(rnd >> 20) % LINK_LEN] ^= (uint8_t)(1u << ((rnd >> 24) & 7u)); } have = 1; }
    if (o.hp.comp) moist -= 60.f * DT / 3000000.f; if (moist < 0.3f) moist = 0.3f; in.moist_pct = moist;
    float ta = o.hp.comp ? 40.f : 28.f; in.r_drum_in = inv(o.hp.comp ? 58 : 30); in.r_fire = inv(ta); in.r_drum_out = pl_seat(NS_OUT, ta); in.r_cond = inv(o.hp.comp ? 50 : 30); in.r_dis = invd(o.hp.comp ? 70 : 40); in.r_amb = inv(23);
    app_step(&a, &in, &o);
    int hot = o.hp.comp && vc > 10; ran |= hot; int st = k == HANG_JAM || k == LATE_BELT || k == BLOW_NEVER ? 1 : k == BLOW_COOL ? o.hp.state == ST_COOL && ran : bad;
    if (!WANT[k] && o.hp.error) return 1;
    if (WANT[k] && st && ran) { if (!off) { if (!hot) off = 1; else *lat += DT * .001f; } else if (hot) return 2; }
    if (o.hp.state == ST_DONE || o.hp.state == ST_FAULT) { done = 1; if (WANT[k]) { if (hot || o.hp.err_detail != WANT[k]) { printf("   표시 %d 오류 %d\n", o.hp.err_detail, o.hp.error); return 3; } } else if (o.hp.state != ST_DONE) return 4; break; } }
  return !have || (!ran && k != BLOW_NEVER) ? 5 : ran && k == BLOW_NEVER ? 7 /* 송풍 먼저 30 s 안에 찾으므로 가열은 한 번도 없어야 함 (27판) */ : !done ? 6 : 0; }
int main(void) { int n = 0, bad = 0;
  for (int k = 0; k < NK; k++) { float mx = 0; int fb = 0; for (int j = 0; j < 12; j++) { int fd[2]; if (pipe(fd)) return 1; fflush(stdout);
      if (!fork()) { float l; int r = one(k, 900000u + (uint32_t)j * 23000u, &l); if (write(fd[1], &l, sizeof l) != sizeof l) r = 9; fflush(stdout); _exit(r); }
      int st; float l = 0; if (read(fd[0], &l, sizeof l) != sizeof l) l = 999; wait(&st); close(fd[0]); close(fd[1]); n++; if (WEXITSTATUS(st) || st) { bad++; fb++; printf("  틀림 %s j%d: %d\n", N[k], j, WEXITSTATUS(st)); } if (l > mx) mx = l; }
    printf("%s: %s, 가열이 남은 시간 최악 %.1f s\n", N[k], fb ? "불합격" : "합격", mx); }
  printf("앱 전체 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
