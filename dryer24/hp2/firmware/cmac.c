#include "cmac.h"
#include <string.h>
static uint8_t mul2(uint8_t x) { return (uint8_t)((x << 1) ^ ((x >> 7) * 0x1Bu)); }
static uint8_t gmul(uint8_t a, uint8_t b) { uint8_t r = 0; for (int i = 0; i < 8; i++) { r ^= (uint8_t)((0u - (b & 1u)) & a); a = mul2(a); b >>= 1; } return r; }
static uint8_t sbox(uint8_t x) {   // x^254 와 아핀 변환. 표가 없어 ROM 이 작고 시간이 값에 따라 달라지지 않음. 느려도 됨 (명령 한 번에 블록 2개)
  uint8_t r = 1, p = x; for (int i = 0; i < 7; i++) { p = gmul(p, p); r = gmul(r, p); }
  uint8_t y = r; for (int i = 1; i < 5; i++) y ^= (uint8_t)((r << i) | (r >> (8 - i))); return y ^ 0x63u; }
void aes128(const uint8_t key[16], const uint8_t in[16], uint8_t s[16]) {
  uint8_t k[16], b[16], rc = 1; memcpy(k, key, 16); for (int i = 0; i < 16; i++) s[i] = in[i] ^ k[i];
  for (int r = 1; r <= 10; r++) {
    for (int c = 0; c < 4; c++) for (int w = 0; w < 4; w++) b[4 * c + w] = sbox(s[4 * ((c + w) & 3) + w]);
    if (r < 10) for (int c = 0; c < 4; c++) { uint8_t* q = b + 4 * c; const uint8_t t = q[0] ^ q[1] ^ q[2] ^ q[3], f = q[0]; q[0] ^= t ^ mul2(q[0] ^ q[1]); q[1] ^= t ^ mul2(q[1] ^ q[2]); q[2] ^= t ^ mul2(q[2] ^ q[3]); q[3] ^= t ^ mul2(q[3] ^ f); }
    for (int i = 0; i < 4; i++) k[i] ^= sbox(k[12 + ((i + 1) & 3)]); k[0] ^= rc; rc = mul2(rc); for (int i = 4; i < 16; i++) k[i] ^= k[i - 4];
    for (int i = 0; i < 16; i++) s[i] = b[i] ^ k[i];
  } }
static void dbl(uint8_t k[16]) { const uint8_t c = k[0] >> 7; for (int i = 0; i < 15; i++) k[i] = (uint8_t)((k[i] << 1) | (k[i + 1] >> 7)); k[15] = (uint8_t)(k[15] << 1) ^ (uint8_t)(c * 0x87u); }
void aes_cmac(const uint8_t key[16], const uint8_t* m, uint16_t n, uint8_t x[16]) {
  uint8_t k[16] = {0}, b[16]; aes128(key, k, k); dbl(k); memset(x, 0, 16);
  while (n > 16) { for (int i = 0; i < 16; i++) b[i] = x[i] ^ m[i]; aes128(key, b, x); m += 16; n -= 16; }
  memset(b, 0, 16); if (n) memcpy(b, m, n); if (n < 16) { b[n] = 0x80; dbl(k); }
  for (int i = 0; i < 16; i++) b[i] ^= x[i] ^ k[i]; aes128(key, b, x); }
