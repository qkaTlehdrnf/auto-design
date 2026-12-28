#!/bin/sh
# 전장 새 코드 시험 한 번에. 본판을 임시 폴더에 새로 복사한 뒤 전장 파일을 덮어 돌린다 (원본은 안 건드림)
set -e
E=$(cd "$(dirname "$0")/.." && pwd); D=$(mktemp -d); trap 'rm -rf "$D"' EXIT
cp "$E"/../hp10/firmware/*.[ch] "$D"; cp "$E"/fw_patch7/merged/*.[ch] "$E"/fw_app/*.[ch] "$E"/fw_patch8/*.[ch] "$E"/fw_rx26/*.[ch] "$D"; cd "$D"
L="hp_main.c hp_safety.c hp_ctrl.c drum_hall.c ntc_conv.c rl78_app.c press.c"
for K in "-DHP_7KG" "-DHP_10KG"; do echo "== $K"; for t in "test_app.c $L" "test_main.c $L" "test_course_rpm.c $L" "test_alt.c $L" "test_filter.c $L" "test_drum_chain.c $L" "test_safety.c $L" "test_rx.c rx_status.c $L" "test_door_power.c door_power.c hp_ctrl.c"; do gcc $K -std=gnu99 -O2 -w -I. $t -lm -o x; ./x | tail -1; done; done
echo "== 공통"; for t in "test_noise.c drum_hall.c" "test_one_magnet.c drum_hall.c" "test_drum_hall.c drum_hall.c" "test_press.c press.c" "test_blow.c blow_cmd.c" "test_cal.c cal_store.c" "test_plock.c preheat_lock.c" "test_gate.c selftest_gate.c" "test_panel.c panel_cmd.c" "test_svc.c svc_codes.c" "test_ke.c ke_meas.c"; do gcc -std=gnu99 -O2 -w -I. $t -lm -o x; ./x | tail -1; done
