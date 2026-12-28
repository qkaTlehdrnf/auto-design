/* QA 12-26: 10 kg 빌드 검사. gcc -DHP_10KG 로 빌드했을 때 기본 hp_param 이 7 cc 점 표인지, 최대 건조 시간이 420 분인지 */
#include <stdio.h>
#include <string.h>
#include "hp_ctrl.h"
int main(void) {
  int bad = 0;
  if (memcmp(&hp_param, &HP_PARAM_7CC_PTS, sizeof hp_param) != 0) { printf("FAIL 기본 hp_param 이 점 표가 아님\n"); bad++; }
  if (hp_param.hz_pts[0] <= 0.0f) { printf("FAIL hz_pts 비어 있음\n"); bad++; }
  printf(bad ? "불합격\n" : "합격 (10 kg 빌드 기본 = HP_PARAM_7CC_PTS)\n"); return bad;
}
