// 서비스 메뉴와 압축기·냉매 점검 잇기 (전장 35판, 서비스 요청 12-28). 주 루프에서 app_step 바로 앞에 svm_pre, 바로 뒤에 svm_post 를 부름
// 냉매 점검 순서: 송풍 회전수 확인 → 압축기 45 Hz 가 6분 이어짐 → 마지막 30초 평균으로 hp_diag → 식힘. 처음부터 약 13~20분
// 판정하지 못하는 때는 억지로 답하지 않고 r40 = 2 로 남김: 도중에 문을 엶·정지·고장, 방이 18~37 °C 밖, 45 Hz 를 못 지킴, 필터 막힘, 기준 회전수 없음
#ifndef SVC_MENU_H
#define SVC_MENU_H
#include "rl78_app.h"
#include "selftest_gate.h"
#include "preheat_lock.h"
#include "hp_diag.h"
#define SVM_HOLD_MS   360000u    // 45 Hz 로 이어 돈 시간 (hp_diag.h 의 "45 Hz 고정 6분 뒤")
#define SVM_AVG_MS     30000u    // 마지막 평균 구간
#define SVM_MAX_MS   1680000u    // 이 안에 못 끝내면 판정 못 함 (hp_ctrl 의 30분 상한보다 짧게)
#define SVM_BLOW_MS    20000u    // 송풍을 켠 뒤 이만큼 지나 회전수를 봄
#define SVM_ROOM_LO 18.0f        // 문턱은 방 20~35 °C 로 계산. 센서 폭 2 K 를 더함
#define SVM_ROOM_HI 37.0f
#define SVM_BLOW_LO 0.85f        // 공장 기준 (드럼 멈춤 송풍) 에 견준 회전수. 풍량을 맞추는 송풍이라 막히면 회전수가 오름
#define SVM_BLOW_HI 1.15f        // hp_ctrl 의 운전 중 막힘 판정 (FR_RUN_K) 과 같은 값
enum { SVR_JUDGED = 0, SVR_NO_CHARGE = 1, SVR_CANNOT = 2, SVR_NONE = 255 };   // r40
enum { SVW_NONE = 0, SVW_STOP, SVW_FAULT, SVW_ROOM, SVW_HZ, SVW_BLOW, SVW_REF, SVW_SENSOR, SVW_FLOW_DT, SVW_OTHER };   // 판정하지 못한 까닭 (시리얼 기록용)
typedef struct { uint8_t combo, svc_btn, stop, leave, comp_ban, heater_fit; } SvmIn;   // selftest_gate.h 의 뜻 그대로
typedef struct { StGate g; PLock* pl; uint8_t item, pass_btn, ran, judged, why, n, save, busy; uint8_t code[8]; uint32_t t0, hz_ms, on_ms; float sum[NTC_N]; uint32_t cnt; float rpm; } SvcMenu;
// out: item 지금 도는 항목 (팬·펌프·드럼·히터·기준 회전수는 부르는 쪽이 돌리고 끝나면 end 를 줌). next 다음에 돌 항목. code 냉매 점검이 낸 번호들 (E31 은 냉매 단계에서만). need_save 1 = g.need_refrig 와 PLock 을 EEPROM 에 쓸 것
typedef struct { uint8_t item, next, busy, end, need_save; uint8_t r40, why; uint8_t code[8], n; } SvmOut;
void    svm_init(SvcMenu* m, uint8_t need_refrig_saved, PLock* pl);
void    svm_pre(SvcMenu* m, App* a, AppIn* in, const SvmIn* k, uint8_t end);   // in 의 st_level 과 start_btn 을 고침
void    svm_post(SvcMenu* m, App* a, const AppIn* in, const AppOut* o, SvmOut* s);
uint8_t svm_r40(void);
#endif
