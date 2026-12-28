// 서비스 모드 코드 넘겨 보기 (서비스·QA 12-26). 보기만 함: 여기서는 아무것도 풀리거나 지워지지 않음
// 들어가면 "n03" (켜진 개수), 한 번 누를 때마다 다음 번호, 끝나면 개수로. 저절로 안 넘어감. 시작 버튼은 넘기는 데 쓰지 말 것
#ifndef SVC_CODES_H
#define SVC_CODES_H
#include <stdint.h>
#include "hp_ctrl.h"
#define SVC_MAX 16u
#define SVC_LIST (SVC_MAX + 4u)
typedef struct { uint8_t e31 /* HpLog.leak 그대로: 1~3 이면 E31 뒤에 c01~c03 */, e35, e37, e39, e49, e44, e45, e50, preheat_ban, cal_differ, cal_none, blower_check, discharge_warn, coil_check, e52, e53; uint8_t stop_ok, stop_why; } SvcIn;   // 지금 켜진 것만. 지난 기록은 넣지 않음
typedef struct { uint8_t list[SVC_LIST], n, all, pos, btn_prev, open; } SvcView;
void    svc_view_step(SvcView* v, const SvcIn* in, uint8_t service_mode, uint8_t next_btn);   // 50 ms 마다. service_mode 0 이면 닫힘
void    svc_view_text(const SvcView* v, char out[4]);     // "n03", "E70", 닫혀 있으면 "". E52·E37·E39·E49 바로 뒤에 마지막 멈춤의 까닭 "c07" (service/codes/stop_reasons.csv, c00 = 기록을 못 받음), 있을 때만 "o1" 그때 과전류, "u1" 그때 입력 낮음
void    svc_stop_in(SvcIn* in, const HpLog* log);         // 마지막 멈춤 기록을 stop_ok, stop_why 에. 합친 번호 (0x80, 0x40) 는 시리얼과 서버에만 쓰고 화면에는 나눠 보임 (서비스 12-27)
uint8_t code_customer_ok(uint8_t code);                   // 0 = 70~79 (서비스 전용). 고객 화면·앱·code_show 앞에서 거칠 것
#endif
