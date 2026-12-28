// EEPROM 배치 크기 확인 (설계 12-27, 전장 fw_patch13 "EEPROM 배치가 늘었으니 확인"). RL78/G23 R7F100GLG 데이터 플래시 8 KB.
// 기록은 두 벌 (번갈아 쓰기, 쓰다 꺼짐 대비) + 블록 머리 16 B 로 본다. 한 벌 한도 1 KB (2 KB 블록 4개 중 2개만 씀, 나머지는 보정·기압).
#include <stdio.h>
#include "hp_ctrl.h"
#include "hp_safety.h"
int main(void) {
  unsigned h = sizeof(HpLog), s = sizeof(SafeLog), one = h + s + 16, n = 0, bad = 0;
  printf("HpLog %u B, SafeLog %u B, 한 벌 %u B (한도 1024), 두 벌 %u B\n", h, s, one, 2 * one);
  n++; if (one > 1024) { bad++; printf("불합격 한 벌이 1 KB 넘음\n"); }
  printf("EEPROM 배치 시험 %u, 불합격 %u\n", n, bad); return bad != 0; }
