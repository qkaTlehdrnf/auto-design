#!/bin/bash
# QA R57 tests. Run from the firmware source folder (n41): bash run_qa_r57.sh
# harness.inc / tank_h.inc are generated from test_end.c / test_tank33.c so the plant models stay in sync.
set -e; Q=$(dirname "$0")
head -60 test_end.c > harness.inc
grep -v "^int main" test_tank33.c | sed 's/static float V1(double z) { return/static float g_fix1 = -1; static float V1(double z) { if (g_fix1 >= 0) return g_fix1; return/' > tank_h.inc
L="hp_main.c hp_safety.c hp_ctrl.c drum_hall.c ntc_conv.c ntc_mix.c rl78_app.c tank_sense.c time_left.c aux_mon.c app_nv.c preheat_lock.c low_press.c pump_test.c cmac.c nv_lock.c nv_map.c wifi_gate.c press.c blow_cmd.c moist_link.c hp_region.c"
rc=0
gcc -O1 -DHP_10KG -I. -o qa_r57 $Q/qa_r57.c read_menu.c cal_store.c panel_cmd.c selftest_gate.c comp_sup.c comp_guard.c comp_prot.c sd_sense.c rx_status.c $L -lm && ./qa_r57 | tail -1 || rc=1
for d in "" "-DTANK_CHK_STOP=1"; do gcc -O1 -DHP_10KG $d -I. -o qa_r57_tank $Q/qa_r57_tank.c panel_cmd.c selftest_gate.c $L -lm && ./qa_r57_tank | tail -1 || rc=1; done
exit $rc
