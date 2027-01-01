// RL78/G23 (R7F100GLG) 데이터 플래시 8 KB 의 자리표와 두 벌 번갈아 쓰기. 전장 12-27
// 지우는 단위 256 B. 자리마다 두 벌 (A, B) 은 늘 다른 블록이고, 새 값은 오래된 쪽을 지운 뒤 씀 -> 쓰다가 꺼져도 앞의 값이 남음
// 머리 16 B: 표식, 자리, 판, 길이, 순번, CRC32. 표식 칸은 맨 나중에 씀
#ifndef NV_MAP_H
#define NV_MAP_H
#include <stdint.h>
#define NV_SIZE  8192u
#define NV_BLOCK 256u
#define NV_HEAD  16u
enum { NV_LOG = 0, NV_LOCK, NV_CAL, NV_PLOCK, NV_BOARD, NV_PRESS, NV_FACTORY, NV_KEYS, NV_SHIP, NV_TANK, NV_N };
#define NV_FLAG_OFF 0x1400u   // 잠금 표시 블록 (256 B). 평소 모두 0xFF. 잠금 기록을 고치기 전에 1 바이트를 써 두고, 두 벌이 다 맞게 쓰인 뒤에만 지움
#define NV_HOT_OFF  (NV_FLAG_OFF + 1u)   // 같은 블록의 둘째 바이트: 화재 의심. 드럼 출구 85 도를 넘거나 화재로 판정하면 씀. 켤 때 남아 있으면 E50
#define NV_RUN_OFF  0x1A00u   // 되풀이 고장 횟수 (256 B 둘). 바뀔 때마다 2 바이트를 덧붙임: 지우기가 없어 2 ms 아래, 정전에도 남음 (QA·인증 12-27). app_nv.c
enum { NV_OK = 0, NV_BLANK, NV_LOST };   // BLANK: 한 번도 안 씀 (새 기판). LOST: 쓴 적은 있는데 두 벌 다 깨짐 -> 잠금 자리면 잠긴 것으로 볼 것
typedef struct { uint16_t off, slot, max; } NvPlace;   // 시작 주소, 한 벌 크기 (256 의 배수), 내용의 가장 큰 길이
extern const NvPlace NV_PLACE[NV_N];
typedef struct { void (*read)(uint16_t a, void* p, uint16_t n); uint8_t (*erase)(uint16_t a); uint8_t (*write)(uint16_t a, const void* p, uint16_t n); } NvIo;   // 1 = 성공. 하드웨어 코드가 채움
// 안전 잠금 사본: 큰 기록이 깨져도 잠금은 남게 따로 둔다. 내용은 HpLog·SafeLog 에서 베낌. 읽을 때는 둘 중 하나라도 잠겨 있으면 잠김
typedef struct { uint8_t prov, fire_lock, comp_lock, comp_sw, hps_lock, comp_trip, shell_hot, safe_lock, fire_latch_bad, refc, lost; } NvLock;   // lost: 기록이 한 번이라도 깨졌음 -> 기사의 원인 점검 전에는 가열 금지   // prov 1 = 출하 시험이나 기사 확인을 마치고 쓴 기록. 0 이면 잠긴 것이 없어도 가열 금지
uint8_t nv_load(const NvIo* io, uint8_t id, uint8_t ver, void* p, uint16_t n);         // 판이 다르거나 길이가 넘으면 LOST. 저장된 길이가 짧으면 (칸을 끝에 더한 새 프로그램) 나머지는 0
uint16_t nv_len(const NvIo* io, uint8_t id, uint8_t* ver);   // 맞는 새것의 길이와 판 번호. 없으면 0
uint8_t nv_slot(const NvIo* io, uint8_t id, uint8_t ver, uint8_t k, void* p, uint16_t n);   // 두 벌을 따로 읽기 (k 0 = A, 1 = B): NV_OK, NV_BLANK (256 바이트가 모두 0xFF), NV_LOST
uint8_t nv_save2(const NvIo* io, uint8_t id, uint8_t ver, const void* p, uint16_t n);       // 두 벌 모두 같은 값으로 씀 (값이 같아도 씀). 1 = 둘 다 되읽어 확인
uint8_t nv_save(const NvIo* io, uint8_t id, uint8_t ver, const void* p, uint16_t n);   // 1 = 쓰고 되읽어 확인함. 값이 같으면 쓰지 않음 (수명)
#endif
