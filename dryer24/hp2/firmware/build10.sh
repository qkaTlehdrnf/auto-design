#!/bin/sh
# 10 kg 펌웨어 빌드 + 빌드 검사 (QA 12-26). 실패하면 멈춤
set -e
cd "$(dirname "$0")"
gcc -DHP_10KG -std=c99 -O2 -Wall -shared -fPIC -o libhpctrl.so hp_ctrl.c -lm
gcc -DHP_10KG -std=c99 -O2 -I. -o /tmp/tb10 test_build10.c hp_ctrl.c -lm && /tmp/tb10
CODES=../../service/codes; [ -d "$CODES" ] || CODES=../service_codes
gcc -DHP_10KG -std=c99 -O2 -Wall -I. -o /tmp/t_sf test_safety.c hp_safety.c hp_ctrl.c -lm && /tmp/t_sf | tail -1
python3 $CODES/gen_codes.py --check hp_ctrl.h
