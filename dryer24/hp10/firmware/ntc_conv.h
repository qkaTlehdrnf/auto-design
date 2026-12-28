// NTC 전압 비율 -> 온도 (전장 2026-12-26, QA·서비스: 꽂은 채 -25 °C 에서 단선으로 읽지 않기). RL78 용
// 회로: 5 V - 24.9 kohm - (측정점) - NTC 10 kohm (B 3977) - GND. ratio = 측정값 / ADC 최대값
#pragma once
#define NTC_OPEN_RATIO  0.97f   // 이보다 크면 단선. 저항 약 805 kohm = 약 -50 °C 에 해당
#define NTC_SHORT_RATIO 0.01f   // 이보다 작으면 단락 (약 137 °C 넘음)
float ntc_c(float ratio);                      // 단선·단락이면 NAN
float ntc_dis_c(float ratio);                  // 토출관만 당김 저항 10 kohm (105 °C 근처 정확도)
float ntc_out_c(float ratio);                  // 드럼 출구 (제어용) 1.5 kohm, 당김 3.74 kohm (E54, 12-27)
float ntc_wind_c(float ratio);                 // 송풍기 권선 100 kohm, 당김 10 kohm
float ntc_shell_c(float ratio);                // 압축기 몸통만 당김 저항 1 kohm
float ntc_ipm_c(float ratio);                  // IPM 내장 85 kohm NTC. -30 °C 까지 읽힘. 못 읽으면 NAN: 대기 중에는 기록만, 시작 때 E18 (QA 12-26)
