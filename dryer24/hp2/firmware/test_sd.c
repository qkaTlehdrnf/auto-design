// 차단 핀 읽기 (sd_sense.c) 시험. 전장 12-27
#include "sd_sense.h"
#include "rx_status.h"
#include <stdio.h>
#include <string.h>
static int n, bad; static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격 %s\n", s); } }
static SdSense s; static CompGuard g; static CompSnap r; static int pwm, hold, sent; static float cmd;
static void run(int ms, int pin, int bits) { for (int i = 0; i < ms; i++) { const uint8_t b = sd_sense_1ms(&s, (uint8_t)pin, g.st == CG_START || g.st == CG_RUN); pwm = comp_guard_1ms(&g, cmd, 1, (uint8_t)(b | bits)); comp_snap_1ms(&r, &g, 45, 6, 380); hold = sd_snap_1ms(&s, &r); if (r.left && !hold && !sent) sent = r.why; } }
static void fresh(void) { memset(&s, 0, sizeof s); memset(&g, 0, sizeof g); memset(&r, 0, sizeof r); sent = 0; cmd = 0; run(300, 1, 0); cmd = 45; run(3000, 1, 0); }
int main(void) {
  fresh(); ck("정상 운전", pwm && !s.low && !r.left);
  run(4, 0, 0); ck("4 ms 눌림은 무시", pwm && !s.low); run(10, 1, 0); for (int i = 0; i < 200; i++) { run(1, 0, 0); run(1, 1, 0); } ck("1 ms 떨림 200번 무시", pwm && !s.low);
  run(6, 0, 0); ck("6 ms: PWM 끔, 알림", !pwm && s.low); ck("까닭을 정하기 전에는 기록을 안 보냄", hold && !sent); run(100, 0, 0); ck("0.1초: 까닭 11 로 처음 보냄", sent == 11 && !hold && !(r.why & CS_OC_BIT));
  run(5000, 0, 0); ck("붙들려도 그대로", sent == 11 && r.id == 1 && !pwm); run(1000, 1, 0); ck("풀려도 지령이 이어지면 다시 안 돌림", !pwm && !s.low); cmd = 0; run(300, 1, 0); cmd = 45; run(100, 1, 0); ck("지령 0 뒤에는 돎", pwm);
  fresh(); run(1, 0, CG_F_OC); run(200, 1, 0); ck("순간 과전류 (SD 1 ms): 까닭 1", (sent & CS_WHY_MASK) == CS_OC && !pwm);
  fresh(); run(1, 0, CG_F_OC); run(200, 0, 0); ck("과전류와 함께 길게 눌림: 11 + 과전류 표시", sent == (11 | CS_OC_BIT));
  fresh(); run(50, 0, 0); run(200, 1, 0); ck("50 ms 만 눌림 (문 여닫기 같은 것): 15 V 상실 쪽", sent == CS_SUPPLY);
  memset(&s, 0, sizeof s); memset(&g, 0, sizeof g); memset(&r, 0, sizeof r); sent = 0; cmd = 0; run(300, 1, 0); run(300, 0, 0); ck("시작 점검 (멈춘 채 눌림): 낮음만 알리고 기록 없음", s.low && !r.left && !sent); cmd = 45; run(50, 0, 0); ck("눌린 채 지령이 오면 안 돌림, 11 아님", !pwm && (r.why & CS_WHY_MASK) != 11); run(20, 1, 0); ck("풀림을 5 ms 뒤 앎", !s.low);
  uint8_t f[LINK_LEN], q = 0; RxStat x; AxisMon d = {0}, b = {0}; for (int i = 0; i < 2; i++) { rx_status_make_sd(f, &q, &d, &b, 230, 15, 15, 50, 0, (uint8_t)i); ck("묶음의 SD 표시", link_unpack(f, &x) && x.flags == (i ? RXF_SD_LOW : 0)); }
  rx_status_make(f, &q, &d, &b, 230, 15, 15, 50, 0); ck("옛 함수는 낮지 않음 (제품은 거부)", link_unpack(f, &x) && !x.flags);
  printf("차단 핀 읽기 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
