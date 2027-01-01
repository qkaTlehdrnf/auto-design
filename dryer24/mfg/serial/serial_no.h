/* 제품 일련번호 검사 (serial_number.md). 1 = 맞음. s 는 12 글자, 줄표 없음, 대문자 */
#ifndef SERIAL_NO_H
#define SERIAL_NO_H
#include <stdint.h>
#include <string.h>
static uint8_t sn_valid(const char* s) {
  static const char A[] = "0123456789ACDEFGHJKLMNPRTUVWXYZ"; uint16_t t = 0;
  for (uint8_t i = 0; i < 12u; i++) { const char* p = s[i] ? strchr(A, s[i]) : 0; if (!p) return 0; t = (uint16_t)(t + (12u - i) * (uint16_t)(p - A)); }
  if (s[12] || t % 31u) return 0;
  if ((s[0] != 'D' && s[0] != 'X') || s[1] != 'K') return 0;                 /* 공장이 늘면 여기에 더함 */
  for (uint8_t i = 2; i < 11u; i++) if (s[i] < '0' || s[i] > '9') return 0;
  const uint8_t w = (uint8_t)((s[4] - '0') * 10 + s[5] - '0');
  return w >= 1u && w <= 53u && s[6] <= '4' && memcmp(s + 7, "0000", 4) != 0; }
static inline uint8_t sn_region(const char* s) { return (uint8_t)(s[6] - '0'); }   /* REGION 값과 같은 수 */
#endif
