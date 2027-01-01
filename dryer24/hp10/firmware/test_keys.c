#include "panel_keys.h"
#include <stdio.h>
static PanelKeys p; static uint32_t t = 5000; static int n, bad; static uint8_t lk, dr, bs; static uint16_t all;
static uint16_t go(uint32_t ms, uint8_t k) { uint16_t e = 0; for (uint32_t i = 0; i < ms; i += 10) { t += 10; e |= pk_step(&p, t, k, lk, dr, bs); } all |= e; return e; }
static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격 %s\n", s); } else printf("합격 %s\n", s); }
static void boot(uint8_t k) { pk_init(&p, t); go(300, k); lk = dr = bs = 0; }
int main(void) {
  uint16_t e; boot(0);
  e = go(500, K_SCHED); ck("예약 짧게: 누르는 동안은 없음", !e); e = go(100, 0); ck("  뗄 때 예약", e == KE_SCHED);
  e = go(2200, K_SCHED); ck(FEATURE_QUIET ? "예약 2초: 저소음만" : "예약 2초: 아무 일 없음 (저소음 꺼짐)", e == (FEATURE_QUIET ? KE_QUIET : 0)); e = go(5000, K_SCHED) | go(100, 0); ck(FEATURE_QUIET ? "  더 눌러도, 떼도 예약은 그대로" : "  떼면 예약", e == (FEATURE_QUIET ? 0 : KE_SCHED));
  e = go(1900, K_DRY) | go(100, 0); ck("건조 정도 1.9초: 짧은 누름", e == KE_DRY); e = go(2200, K_DRY) | go(100, 0); ck("건조 정도 2초: 구김 방지만", e == KE_CREASE);
  e = go(20, K_DRY) | go(200, 0); ck("20 ms 튐은 무시", !e);
  e = go(1000, K_SCHED) | go(2500, K_SCHED | K_DRY) | go(3000, K_SCHED) | go(100, 0); ck("다른 버튼이 겹치면 모두 버림", !e);
  lk = 1; e = go(200, K_SCHED) | go(100, 0) | go(2500, K_SCHED) | go(100, 0) | go(2500, K_DRY) | go(100, 0); ck("버튼 잠금 중: 예약·저소음·구김 방지 안 됨", !e); e = go(200, K_LOCK) | go(100, 0); ck("  잠금 버튼은 됨", e == KE_LOCK);
  boot(0); dr = 1; lk = 1; e = go(300, K_LOCK) | go(4900, K_DRY | K_LOCK); ck("조합 4.9초: 아직", !e); e = go(200, K_DRY | K_LOCK); ck("  5초: 서비스 모드 (버튼 잠금 중에도)", e == KE_SVC_IN); e = go(300, K_DRY) | go(100, 0); ck("  떼도 잠금·건조 정도 안 바뀜", !e);
  e = go(200, K_POWER) | go(100, 0); ck("전원 버튼으로 나감", (e & KE_SVC_OUT) != 0); e = go(6000, K_DRY | K_LOCK) | go(100, 0); ck("  켠 지 한 번 쓰면 다시 켜야 들어감", !e);
  boot(0); e = go(8000, K_DRY | K_LOCK) | go(100, 0); ck("문이 닫혀 있으면 안 들어감", !e); dr = 1; e = go(6000, K_DRY | K_LOCK | K_SCHED) | go(100, 0); ck("세 버튼은 안 됨", !e);
  boot(0); dr = 1; go(121000, 0); e = go(6000, K_DRY | K_LOCK) | go(100, 0); ck("켠 지 2분이 지나면 안 됨", !e);
  boot(K_DRY | K_LOCK); dr = 1; e = go(20000, K_DRY | K_LOCK); ck("켤 때부터 붙어 있으면 안 됨", !e); e = go(100, 0) | go(5200, K_DRY | K_LOCK); ck("  떨어진 뒤 새로 누르면 됨", e == KE_SVC_IN);
  go(100, 0); bs = 1; e = go(2400000, 0); ck("단계가 진행 중이면 40분도 안 나감", !e); bs = 0; e = go(1790000, 0); ck("  29분 50초 입력 없음: 그대로", !e); e = go(20000, 0); ck("  30분: 나감", e == KE_SVC_OUT);
  boot(0); dr = 1; go(100, 0); e = go(2200, K_LOCK) | go(100, 0); ck("잠금만 오래 눌러도 짧은 누름과 같음", e == KE_LOCK);
  // 배수 호스 맞춤 (QA·디자인·인증 12-27)
  boot(0); go(200000, 0); e = go(4900, K_DRY | K_SCHED); ck("배수 호스 4.9초: 아직", !e); e = go(200, K_DRY | K_SCHED); ck("  5초: 맞춤 (켠 지 2분이 지나도)", e == KE_HOSE); e = go(9000, K_DRY | K_SCHED) | go(100, K_DRY) | go(5500, K_DRY | K_SCHED) | go(100, 0); ck("  더 눌러도, 하나만 떼었다 눌러도, 다 떼도 다른 일 없음", !e); e = go(5200, K_DRY | K_SCHED) | go(100, 0); ck("  다 뗀 뒤 다시: 한 번 더", e == KE_HOSE);
  e = go(1800, K_DRY) | go(5200, K_DRY | K_SCHED) | go(3000, K_DRY) | go(100, 0); ck("  1.8초 어긋나 눌러도 구김 방지·건조 정도 안 바뀜", e == KE_HOSE); e = go(1500, K_SCHED) | go(1000, K_DRY | K_SCHED) | go(3000, K_DRY) | go(100, 0); ck("  1초만 겹치면 아무 일 없음", !e);
  e = go(5500, K_DRY) | go(100, 0); ck("  건조 정도만 5초: 본래 동작만", e == KE_CREASE); e = go(5500, K_SCHED) | go(100, 0); ck("  예약만 5초: 본래 동작만", e == (FEATURE_QUIET ? KE_QUIET : KE_SCHED));
  dr = 1; e = go(6000, K_DRY | K_SCHED) | go(100, 0); ck("  문이 열려 있으면 안 됨", !e); dr = 0; lk = 1; e = go(6000, K_DRY | K_SCHED) | go(100, 0); ck("  버튼 잠금 중에는 안 됨", !e); lk = 0; e = go(6000, K_DRY | K_SCHED | K_LOCK) | go(100, 0); ck("  세 버튼은 안 됨", !e);
  boot(0); dr = 1; go(100, 0); e = go(5200, K_DRY | K_LOCK) | go(100, 0); dr = 0; e |= go(6000, K_DRY | K_SCHED) | go(100, 0); ck("  서비스 모드 안에서는 이 조합 안 됨", e == KE_SVC_IN);
  printf("전체 %d, 불합격 %d\n", n, bad); return bad != 0; }
