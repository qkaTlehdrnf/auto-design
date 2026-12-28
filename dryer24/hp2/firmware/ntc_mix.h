// 온도 센서 바꿔 꽂힘 점검 E54 (전장 12-27, QA·서비스·생산기술). RL78 용
// 드럼 출구 1.5 kohm, 드럼 입구 10 kohm, 송풍기 권선 100 kohm: 바꿔 꽂히면 -10~60 °C 어디서나 36 K 넘게 다르게 읽힘
#pragma once
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
enum { NS_IN = 0, NS_OUT, NS_WIND, NS_N };
enum { NM_OK = 0, NM_IN, NM_OUT, NM_WIND, NM_MULTI, NM_WAIT };   // 서비스 모드 E54 c01~c05: 입구, 출구, 권선, 둘 이상, 아직 확인 못 함 (송풍만)
#define NM_UNIFORM_K 3.0f    // 다른 센서들이 이 안에서 서로 같을 때만 봄 (QA)
#define NM_MATCH_K   8.0f    // 다른 값의 센서로 보면 방 온도와 이 안에서 맞음 -> 바꿔 꽂힘
#define NM_WIND_K    34.0f   // 권선은 송풍 뒤에 공기보다 뜨거울 수 있음
#define NM_HOLD_MS   2000u
#define NM_WIND_MS   600000u  // 권선 자리만 어긋남: 막 멈춘 뜨거운 모터일 수 있으므로 10분 동안 식지 않아야 틀린 센서로 봄 (그 사이는 E25 가 맡음)
#define NM_COOL_K    1.5f
// 고르지 않을 때 (막 멈춘 따뜻한 제품, 운전 중) 의 점검 (QA 12-27). 틀린 센서는 36 K 넘게 벗어나므로 정상에서 못 나오는 차이만 봄
#define NM_OUT_LOW_K 30.0f    // 출구 < 화재 센서 (같은 자리) - 이 값: 언제나 시작 거부
#define NM_IN_LOW_K  20.0f    // 송풍 5분 뒤 입구 < 출구 쪽 (화재 센서) - 이 값
#define NM_IN_HIGH_K 20.0f    // 송풍 5분 뒤 입구 > 응축·출구 가운데 뜨거운 쪽 + 이 값
#define NM_WIND_HI_K 60.0f    // 운전 중 송풍 5분 뒤 권선 > 출구 쪽·실내 가운데 뜨거운 쪽 + 이 값. 정상 모터는 45 K 이하여야 함 (모터 사양에 넣을 것). 140 °C 에 먼저 닿으면 E25
#define NM_FLOW_MS   300000u
#define NM_IO_OK     32u      // odd 의 비트: 입구와 출구는 맞음 (권선은 모름)
#define NM_PASS_MS   900000u  // 권선만 모르는 채 송풍 15분: 그 운전은 가열로 넘어감 (QA 12-27. 권선은 비교기·송풍기 잠김 감지·전류 한도가 지킴)
#define NM_BLOW_MAX  3600000u // 한 운전에서 확인 송풍의 상한 (인증 12-27, 잠정). 넘으면 멈추고 E54
#define NM_RUN_MS    60000u
typedef struct { uint8_t code, cand, seen; uint32_t t0; float w0; float t[NS_N]; uint32_t w1, w2; uint8_t odd; } NtcMix;   // t: 자리의 값으로 읽은 온도 (서비스 화면)
// r: 세 자리의 전압 비율. ref: 다른 센서 온도 n 개 (응축, 실내, 화재, 토출, 몸통 차례. NAN 은 뺌). 서로 3 K 안인 셋 이상의 가장 큰 무리 (실내나 화재 센서가 든 것) 의 평균을 씀. odd = 무리에서 빠진 센서 비트 (서비스 12-27). 반환 = 이번 판정: 0 모름, 1 모두 맞음, 2 + NM_* 바뀜
uint8_t ntc_mix_judge(const float r[NS_N], const float* ref, uint8_t n, float t[NS_N], uint8_t* odd);
uint8_t ntc_mix_step(NtcMix* m, uint32_t t, uint8_t look, const float r[NS_N], const float* ref, uint8_t n);   // 1 = 이번에 모두 맞음을 확인
uint8_t ntc_mix_warm(NtcMix* m, uint32_t t, uint8_t run, uint8_t flow, float t_cond, float t_fire, float t_amb);   // ntc_mix_step 다음에. run: 운전 중, flow: 송풍 5분 넘음. 반환 = 새로 찾은 NM_*
#ifdef __cplusplus
}
#endif
