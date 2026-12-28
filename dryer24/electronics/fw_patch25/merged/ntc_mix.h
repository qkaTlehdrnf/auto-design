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
typedef struct { uint8_t code, cand, seen; uint32_t t0; float w0; float t[NS_N]; } NtcMix;   // t: 자리의 값으로 읽은 온도 (서비스 화면)
// r: 세 자리의 전압 비율. ref: 다른 센서 온도 n 개 (NAN 은 뺌, 셋 이상 필요). 반환 = 이번 판정: 0 모름, 1 모두 맞음, 2 + NM_* 바뀜
uint8_t ntc_mix_judge(const float r[NS_N], const float* ref, uint8_t n, float t[NS_N]);
uint8_t ntc_mix_step(NtcMix* m, uint32_t t, uint8_t look, const float r[NS_N], const float* ref, uint8_t n);   // 1 = 이번에 모두 맞음을 확인
#ifdef __cplusplus
}
#endif
