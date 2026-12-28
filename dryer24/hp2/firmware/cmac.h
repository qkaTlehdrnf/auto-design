// AES-128 과 AES-CMAC (RFC 4493). 공장 시리얼 명령의 답을 계산. 전장 12-27
#ifndef CMAC_H
#define CMAC_H
#include <stdint.h>
void aes128(const uint8_t key[16], const uint8_t in[16], uint8_t out[16]);
void aes_cmac(const uint8_t key[16], const uint8_t* m, uint16_t n, uint8_t out[16]);
#endif
