// 펌웨어가 낼 수 있는 상태 조합마다 화면 코드가 하나로 정해지고 표에 있는지. gcc -Wall -Wextra test_codes.c && ./a.out
#include <stdio.h>
#include "codes.h"
static int in_table(uint8_t c) { for (int i = 0; i < CODE_TEXT_N; i++) if (CODE_TEXT[i].num == c) return 1; return 0; }
int main(void) {
  static const uint8_t EP[][2] = {{0,0},{0,17},{0,19},{0,29},{0,53},{0,56},{0,54},{0,64},{0,65},{0,68},{1,54},{0,60},{0,61},{0,63},{1,10},{1,12},{1,15},{1,16},{1,18},{1,21},{1,22},{1,25},{1,47},{1,23},{1,24},{1,29},{1,31},{0,58},{1,58},{1,59},{1,44},{1,45},{1,46},{2,34},{2,35},{2,36},{3,0},{3,4},{3,17},{3,19},{3,37},{3,38},{3,39},{3,49},{3,52},{3,57},{1,51},{1,52},{4,0},{4,17},{5,0},{5,17}};
  static const uint8_t HOT[] = {0, C_HOT_ROOM, C_VENT}; int n = 0, bad = 0;
  for (unsigned e = 0; e < sizeof EP / 2; e++) for (int st = 0; st < 4; st++) for (int h = 0; h < 3; h++) for (int l = 0; l < 3; l++) for (int m = 0; m < 8; m++) {
    uint8_t er = EP[e][0], d = EP[e][1], flt = er == 1 || er == 2 || er == 4 || er == 5;
    uint8_t c = code_show(er, d, flt, st == 1 ? 1 : st == 3 ? 2 : 0, st == 2, HOT[h], l, m & 1, m >> 1 & 1, m >> 2 & 1); n++;
    int quiet = !er && !d && !st && !h && !l && !m;
    if ((c == 0) != quiet || (c && !in_table(c))) { bad++; printf("x er%d d%d -> %d\n", er, d, c); }
    if (c >= 70 && c <= 79) bad++;                           // 70~79 는 서비스 모드 전용, 고객 화면에 나오면 안 됨
    if (er == 4 && c != C_FIRE) bad++;
    if (er == 1 && d == 31 && c != C_REFC) bad++;           // 누설 의심은 다른 안내에 가려지지 않음
    if (er == 3 && (d == 19 || d == 37 || d == 38 || d == 39 || d == 49 || d == 52 || d == 57) && c != d) bad++;
    if (er == 2 && d != 34 && c != d) bad++;                 // 고압 스위치는 더운 방으로 가려지지 않음
    if (er == 0 && (d == 17 || d == 19 || d == 53 || d == 56) && !st && l != 2 && !(m & 1) && c != d) bad++;
  }
  if (code_show(3, 4, 0,0,0,0,0,0,0,0) != C_HEAT_CYCLING || code_show(3, 0, 0,0,0,0,0,0,0,0) != C_TIMEOUT || code_show(3, 4, 0,0,0,C_HOT_ROOM,0,0,0,0) != C_HEAT_CYCLING || code_show(3, 0, 0,0,0,C_HOT_ROOM,0,0,0,0) != C_HOT_ROOM) bad++;
  if (code_show(0, 63, 0, 1, 0, C_HOT_ROOM, 1, 0, 1, 1) != C_POWER_HOT) bad++;   // 다른 안내에 가려지지 않음
  if (code_show(0, 0, 0, 2, 0,0,0,0,0,0) != C_TANK_OUT || code_show(0, 0, 0, 1, 0,0,0,0,0,0) != C_TANK || code_show(0, 68, 0,0,0,C_HOT_ROOM,2,0,0,0) != C_NO_FILTER || code_show(0, 68, 0,0,0,C_HOT_ROOM,0,0,1,0) != C_TANK_CHECK) bad++;
  if (code_show(1, 21, 1, 0,0,0,0,0,0,0) != C_PUMP_JAM) bad++;
  if (code_show(1, 40, 1, 0,0,0,0,0,0,0) != 255) bad++;      // 예전 문 번호 40 은 걸러져야 함
  printf("%d 조합, 틀림 %d\n", n, bad); return bad != 0;
}
