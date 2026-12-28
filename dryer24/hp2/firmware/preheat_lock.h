// 권선 예열 금지 (주 기판 EEPROM 에만). QA·서비스·인증·법률 12-26. 예열만 막고 운전은 막지 않음 (추운 방은 예열 없는 길)
// 빈 기판과 깨진 기록 = 금지. **새 정품이든 중고든 기판이 바뀌면 똑같이 금지** (바뀜 = 냉매 확인 전). 제품 일련번호는 보지 않음 (EU 2025/1353 부속서 IV 5.1)
// 바뀜은 두 기판이 나눠 가진 임의의 짝 표식으로 안다. 표식은 누설 확인 때마다 RL78 난수로 새로 만든다. 서버·키·계정 없음
// 순서: 켤 때 plock_boot 를 cal_sync 의 자동 복사보다 먼저 부르고 EEPROM 에 쓸 것. 짝 표식과 금지는 기판 사이에 자동 복사하지 않음
// 못 알아보는 경우: 같은 중고품에서 두 기판을 함께 옮김 → 모듈 교체 절차에서 기사가 금지를 켬
#ifndef PREHEAT_LOCK_H
#define PREHEAT_LOCK_H
#include <stdint.h>
#define PLOCK_LEN 8u
typedef struct { uint8_t free; uint32_t pair; } PLock;                       // pair 0 = 없음
void    plock_pack(uint8_t f[PLOCK_LEN], const PLock* p);
void    plock_unpack(const uint8_t f[PLOCK_LEN], PLock* p);
uint8_t plock_boot(PLock* p, uint32_t panel_pair);                           // 조작 기판과 통신이 된 뒤에만 부름 (통신이 없으면 plock_allow 가 막음). 1 반환 = 금지로 바뀌었으니 EEPROM 에 쓸 것
// 누설 확인 절차 (serial_port.md) 를 마친 뒤: 난수 rnd 를 조작 기판에 쓰게 하고 되읽은 값 readback 이 같을 때만 풀림
uint8_t plock_leak_ok(PLock* p, uint8_t confirmed, uint32_t rnd, uint32_t readback);
void    plock_set(PLock* p);                                                 // 모듈 교체 시작, E31
uint8_t plock_allow(const PLock* p, uint8_t panel_link_ok, uint8_t service_or_factory);   // 서비스·공장 모드면 시작 버튼·예약·원격 어느 길로도 0 (QA 12-26). 예열을 켜는 모든 길은 매 주기 이것을 거칠 것.                 // 1 = 예열 가능. 조작 기판과 통신이 안 되면 그동안만 막음 (기록은 안 바꿈)
#endif
