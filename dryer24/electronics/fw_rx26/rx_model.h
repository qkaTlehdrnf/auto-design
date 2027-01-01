// 시험용: 모터·전류 모형 + RX26T 의 실제 판단 코드 + 실제 통신 묶음 (QA R45). 까닭이나 고장 비트를 손으로 넣지 않는다. 전기 값은 가정
#include "comp_sup.h"
#include "drum_ilim.h"
enum { M_OK, M_STALL, M_NOSTART, M_OVER, M_PHASE, M_AMP0, M_AMPOFF, M_RESET, M_BUS, M_V15 };   // 회전자 잠김, 기동 실패, 과부하 4.5 A, 한 상 빠짐, 전류 증폭기가 0, 한 상 치우침, 모터 칩 재시작, 버스만 낮음, 15 V 순간 꺼짐
static float rx_hot = 50;   // 모터 칩이 스스로 읽는 IPM 온도
static const AxisCfg CAX = {0.03f, 0.5f, 200, 300}, DAX = DM_AXIS, BAX = {0.02f, 0.5f, 200, 300};
static CompSup su; static AxisMon dm, bm; static float rot; static int mf, ocp, norec;
static void rx_reset(void) { memset(&su, 0, sizeof su); memset(&dm, 0, sizeof dm); memset(&bm, 0, sizeof bm); rot = 0; }
// 50 ms. 반환 = 압축기 PWM 을 냄
static int rx_50ms(float cmd, float vin, float v15, float vbus, int sd_pin) {
  for (int k = 0; k < 50; k++) {
    const float want = cmd * 60.0f; const int stuck = mf == M_STALL || mf == M_NOSTART;
    if (su.pwm && !stuck) rot += rot < want ? want / 2000.0f : 0.0f; else rot = 0;
    if (rot > want) rot = want;
    CompIn i = {0}; i.cmd_hz = cmd; i.sd_pin = (uint8_t)sd_pin; i.v_in = vin; i.v15_comp = v15; i.v_bus = vbus; i.t_hs = rx_hot;
    i.rpm_est = stuck && su.pwm ? want : rot;                 // 묶였는데 추정기는 정상이라 하는 나쁜 경우
    i.emf_v = CAX.ke_v_per_rpm * rot;
    const float a = !su.pwm ? 0.0f : mf == M_STALL ? 4.3f : mf == M_NOSTART ? 2.5f : mf == M_OVER ? 4.5f : 2.0f;
    i.rms[0] = i.rms[1] = i.rms[2] = a; i.i_peak = a * 1.414f;
    if (mf == M_PHASE) i.rms[2] = 0;
    if (mf == M_AMP0) i.rms[0] = i.rms[1] = i.rms[2] = i.i_peak = 0;
    if (mf == M_AMPOFF) { i.rms[1] += 1.0f; i.inst_sum = 1.0f; }
    if (!k && mf == M_BUS) i.v_bus = 150;
    if (!k && mf == M_V15) i.v15_comp = 5;
    if (!k && ocp) { i.oc = 1; i.i_peak = 21; }
    if (!k && mf == M_RESET) { rx_reset(); }
    comp_sup_1ms(&su, &CAX, &i);
  }
  ocp = 0; if (mf >= M_RESET) mf = M_OK;
  return su.pwm;
}
// 상태 묶음과 멈춤 기록을 50 ms 씩 번갈아. 드럼·송풍기도 축 감시를 거침. 반환 = 묶음 있음
static int rx_frame(uint8_t f[LINK_LEN], uint8_t* seq, uint32_t t, float cmd, float drum_cmd, float drum, float fan_cmd, float fan, float vin, float vf, float vc, float hs) {
  for (int k = 0; k < 50; k++) { axis_mon_1ms(&dm, &DAX, drum_cmd, drum, DM_KE * drum, drum_cmd != 0); axis_mon_1ms(&bm, &BAX, fan_cmd, fan, .02f * fan, fan_cmd != 0); }
  if (t % 100u < 50u) { rx_status_make_sd(f, seq, &dm, &bm, vin, vf, vc, hs, comp_sup_flag(&su, cmd), su.sd.low); return 1; }
  return comp_sup_stop_frame(&su, f) && !norec;
}
