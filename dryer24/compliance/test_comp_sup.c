// 인증: RX26T 압축기 보호 한 줄 (comp_sup.c, fw_patch16). 입력을 하나씩 못 쓰게 하거나 이상 전류를 넣고 멈추는 시간과 까닭을 봄
// 펌웨어 폴더에서: gcc -I. test_comp_sup.c comp_sup.c comp_prot.c comp_guard.c sd_sense.c rx_status.c <링크되는 나머지> -lm
#include "comp_sup.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
static CompSup s; static CompIn in; static const AxisCfg ax = {0.045f, 0.5f, 200, 200};   // 상 꼭지 V/rpm 은 시험용 가정
static int bad; static void base(void) { memset(&s, 0, sizeof s); in = (CompIn){0, 0, 0, {0, 0, 0}, 0, 0, 230, 15, 370, 0, 1, 0};
  for (int i = 0; i < 500; i++) comp_sup_1ms(&s, &ax, &in); in.cmd_hz = 45; for (int i = 0; i < 3000; i++) { in.rpm_est = 2700; in.emf_v = 121; for (int k = 0; k < 3; k++) in.rms[k] = 2; in.i_peak = 3; comp_sup_1ms(&s, &ax, &in); } }
static int run(int ms) { for (int i = 1; i <= ms; i++) if (!comp_sup_1ms(&s, &ax, &in)) { comp_sup_1ms(&s, &ax, &in); return i; } return -1; }
#define T(n, lim, code) do { base(); int up = s.pwm; code; int r = run(200000); int ok = up && ((lim) ? r > 0 && r <= (lim) : r < 0); bad += !ok; printf("%s %s: %d ms, 까닭 %d, 알림 %d\n", ok ? "합격" : "불합격", n, r, s.snap.why, comp_sup_flag(&s, in.cmd_hz)); } while (0)
int main(void) {
  T("정상", 0, ); T("상전류 NaN", 500, in.rms[1] = NAN); T("전류 합 NaN", 500, in.inst_sum = NAN); T("전류 합 1 A", 500, in.inst_sum = 1);
  T("추정 회전 NaN", 1000, in.rpm_est = NAN); T("역기전력 NaN", 1000, in.emf_v = NAN); T("역기전력 0 (멈춤, 추정은 정상인 척)", 1000, in.emf_v = 0);
  T("15 V NaN", 10, in.v15_comp = NAN); T("버스 NaN", 10, in.v_bus = NAN); T("입력 NaN", 0, in.v_in = NAN); T("지령 NaN", 10, in.cmd_hz = NAN);
  T("차단 핀 낮음", 50, in.sd_pin = 0); T("순간 과전류", 10, in.oc = 1);
  T("과부하 4.5 A", 60000, for (int k = 0; k < 3; k++) in.rms[k] = 4.5f); T("구속 3.8 A 실효 (상 꼭지 5.39)", 120000, for (int k = 0; k < 3; k++) in.rms[k] = 3.81f); T("5.1 A", 2500, for (int k = 0; k < 3; k++) in.rms[k] = 5.1f);
  T("한 상 빠짐", 1500, in.rms[2] = 0); T("모두 빠짐", 2500, in.rms[0] = in.rms[1] = in.rms[2] = 0.05f);
  T("과부하 4.5 A + 입력 80 V", 60000, in.v_in = 80; for (int k = 0; k < 3; k++) in.rms[k] = 4.5f);
  base(); in.oc = 1; run(10); in.oc = 0; int again = 0; for (int i = 0; i < 600000; i++) again |= comp_sup_1ms(&s, &ax, &in); printf("%s 멈춘 뒤 지령이 남아 있어도 10분 동안 스스로 안 돎\n", again ? "불합격" : "합격"); bad += again;
  printf("불합격 %d\n", bad); return bad != 0; }
