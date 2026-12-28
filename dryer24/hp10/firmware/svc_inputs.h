// 서비스 모드 입력 보기 (service/codes/service_inputs.csv, 서비스 12-27). 고장 기록 다음 자리. 문이 열려 있어도 읽힘: 값만 보고 아무것도 돌리지 않음
#ifndef SVC_INPUTS_H
#define SVC_INPUTS_H
#include "rl78_app.h"
#define SVI_N 5u                                              // F, L, t, A, b 순서
void svi_text(uint8_t idx, const AppIn* in, char out[3]);     // "F1" 처럼 글자와 값. 매 주기 부르면 입력이 바뀌는 대로 바뀜
uint8_t svi_next(uint8_t idx);                                // 버튼 한 번에 다음 입력
#endif
