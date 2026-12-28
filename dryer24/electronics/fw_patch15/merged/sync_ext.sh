#!/bin/sh
# 다른 부서 시험 파일을 ext/ 로 복사 (설계 쪽에서 묶음 만들기 전에 돌림). 묶음 안의 test_all.sh 는 ext/ 만 봄
set -e
cd "$(dirname "$0")"; R=../..
mkdir -p ext/compliance ext/electronics ext/service
cp $R/compliance/test_fault_stop.c $R/compliance/test_door_restart.c ext/compliance/
cp $R/electronics/fw_patch4/test_points.c ext/electronics/
cp $R/electronics/sensor/gen_sensor.py $R/electronics/chip_bom.csv ext/electronics/   # 센서 상수의 원본 (부품표가 바뀌면 python3 ext/electronics/gen_sensor.py)
cp $R/service/codes/test_reach.c $R/service/codes/test_codes.c $R/service/codes/gen_codes.py $R/service/codes/*.csv ext/service/
mkdir -p ext/hp; cp $R/hp/hpmodel.py ext/hp/   # HIL 플랜트 모형
echo "ext 복사 끝"
