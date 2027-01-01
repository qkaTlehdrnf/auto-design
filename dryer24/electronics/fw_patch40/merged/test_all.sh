#!/bin/sh
# 펌웨어 시험 전부 (7 kg 빌드와 -DHP_10KG 빌드). 인증·QA·서비스·전장 시험을 한 번에 (설계 12-26 3판)
# QA R50: 빠진 시험 파일, 빌드 실패, 실행 실패, 결과 줄에 불합격이 있으면 모두 불합격으로 셈. 마지막 줄 "전체 N, 불합격 K", 불합격이 있으면 종료 코드 1
# 다른 부서 파일은 ext/ (sync_ext.sh 로 복사, 묶음에 들어 있음) 만 씀. 묶음을 풀어 이 폴더에서 sh test_all.sh 하나로 돎
cd "$(dirname "$0")"
N=0; K=0; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
# 요약 (마지막 줄) 의 불합격 수, 그리고 출력 어디든 FAIL·Traceback. 중간 줄의 "거짓 n/40" 같은 정보 줄 (예: 자석 하나 + 잡음 겹친 고장) 은 시험 자체가 판정
bad_line() { tail -1 "$1" | grep -Eq '불합격 [1-9]|틀림 [1-9]|bad=[1-9]|거짓 [1-9]' || grep -Eq 'FAIL|Traceback' "$1"; }
# ct 이름 "플래그" 소스...  (C 시험: 빌드 -> 실행 -> 종료 코드 + 출력 검사)
ct() { nm=$1; fl=$2; shift 2; N=$((N+1))
  for s in "$@"; do case $s in -*) ;; *) [ -f "$s" ] || { echo "불합격 [$nm] 파일 없음: $s"; K=$((K+1)); return; } ;; esac; done
  if ! gcc $fl -std=gnu99 -O2 -w -I. -Iext/service "$@" -lm -o "$T/x" 2> "$T/cc"; then echo "불합격 [$nm] 빌드 실패: $(head -c 300 $T/cc)"; K=$((K+1)); return; fi
  if ! timeout 900 "$T/x" > "$T/out" 2>&1; then echo "불합격 [$nm] 실행 실패 (종료 코드): $(tail -1 $T/out)"; K=$((K+1)); return; fi
  if bad_line "$T/out" || [ ! -s "$T/out" ]; then echo "불합격 [$nm] $(grep -E 'FAIL|불합격|틀림|bad=' $T/out | head -3 | tr '\n' ' ')"; K=$((K+1)); return; fi
  echo "합격 [$nm] $(tail -1 $T/out)"; }
# pt 이름 스크립트  (파이썬 HIL: 마지막 줄 "a / b" 에서 a == b)
pt() { nm=$1; N=$((N+1)); [ -f "$2" ] || { echo "불합격 [$nm] 파일 없음: $2"; K=$((K+1)); return; }
  timeout 500 python3 "$2" > "$T/out" 2>&1; rc=$?; l=$(tail -1 "$T/out")
  a=$(echo "$l" | sed -n 's/^\([0-9]*\) *\/ *\([0-9]*\).*/\1/p'); b=$(echo "$l" | sed -n 's/^\([0-9]*\) *\/ *\([0-9]*\).*/\2/p')
  if [ $rc -ne 0 ] || [ -z "$a" ] || [ "$a" != "$b" ]; then echo "불합격 [$nm] $l"; K=$((K+1)); else echo "합격 [$nm] $l"; fi; }
L="hp_main.c hp_safety.c hp_ctrl.c drum_hall.c ntc_conv.c ntc_mix.c rl78_app.c tank_sense.c time_left.c aux_mon.c app_nv.c pump_test.c cmac.c nv_lock.c nv_map.c wifi_gate.c press.c moist_link.c hp_region.c"
for F in "-DHP_7KG" "-DHP_10KG"; do
  ct "인증 고장 정지 $F" "$F" ext/compliance/test_fault_stop.c hp_ctrl.c
  ct "인증 문 재시작 $F" "$F" ext/compliance/test_door_restart.c hp_ctrl.c hp_region.c
  ct "전장 회전수 점 $F" "$F" ext/electronics/test_points.c hp_ctrl.c
  ct "서비스 코드 도달 $F" "$F" ext/service/test_reach.c hp_ctrl.c
  ct "서비스 코드 조합 $F" "$F" ext/service/test_codes.c hp_ctrl.c
  ct "안전 자체 점검 $F" "$F" test_safety.c hp_safety.c hp_ctrl.c
  ct "주 루프 $F" "$F" test_main.c hp_main.c drum_hall.c hp_ctrl.c
  ct "앱 전체 $F" "$F" test_app.c rl78_app.c tank_sense.c time_left.c aux_mon.c app_nv.c pump_test.c cmac.c nv_lock.c nv_map.c wifi_gate.c ntc_conv.c ntc_mix.c press.c moist_link.c blow_cmd.c hp_main.c hp_safety.c drum_hall.c hp_ctrl.c hp_region.c
  ct "필터 판정 $F" "$F" test_filter.c hp_ctrl.c
  ct "추위·예열·물받이 $F" "$F" test_cold.c hp_ctrl.c
  ct "문 살짝 열림 $F" "$F" test_door_partial.c hp_ctrl.c
  ct "전극 끊김 E19 $F" "$F" test_moist_link.c rl78_app.c tank_sense.c time_left.c aux_mon.c app_nv.c pump_test.c cmac.c nv_lock.c nv_map.c wifi_gate.c moist_link.c ntc_conv.c ntc_mix.c press.c hp_main.c hp_safety.c drum_hall.c hp_ctrl.c comp_sup.c comp_guard.c comp_prot.c sd_sense.c rx_status.c hp_region.c
  ct "H63 화면 $F" "$F" test_h63.c rl78_app.c tank_sense.c time_left.c aux_mon.c app_nv.c pump_test.c cmac.c nv_lock.c nv_map.c wifi_gate.c ntc_conv.c ntc_mix.c press.c moist_link.c blow_cmd.c hp_main.c hp_safety.c drum_hall.c hp_ctrl.c comp_sup.c comp_guard.c comp_prot.c sd_sense.c rx_status.c hp_region.c
  ct "정전 $F" "$F" test_outage.c rl78_app.c tank_sense.c time_left.c aux_mon.c app_nv.c pump_test.c cmac.c nv_lock.c nv_map.c wifi_gate.c ntc_conv.c ntc_mix.c press.c moist_link.c blow_cmd.c hp_main.c hp_safety.c drum_hall.c hp_ctrl.c comp_sup.c comp_guard.c comp_prot.c sd_sense.c rx_status.c hp_region.c
  ct "코스 회전수 $F" "$F" test_course_rpm.c $L
  ct "고지대 $F" "$F" test_alt.c $L
  ct "RX26T 상태 $F" "$F" test_rx.c rx_status.c $L
  ct "끔 상태 문 $F" "$F" test_door_power.c door_power.c hp_ctrl.c
done
ct "모터 고장 입력" "" test_mot.c hp_ctrl.c
ct "34판 섬세 보조 팬·데우기 잠금" "-DHP_10KG" test_fw34.c hp_ctrl.c
ct "34판 (운전 중에도 팬 판단)" "-DHP_10KG -DAMB_FAN_ONCE=0" test_fw34.c hp_ctrl.c
ct "35판 이어 돌리는 섬세 H66, 지역 값" "-DHP_10KG" test_fw35.c hp_region.c
ct "서비스 메뉴의 냉매 점검, r40" "-DHP_10KG" test_svcmenu.c svc_menu.c selftest_gate.c preheat_lock.c hp_diag.c rl78_app.c tank_sense.c time_left.c aux_mon.c app_nv.c pump_test.c cmac.c nv_lock.c nv_map.c wifi_gate.c ntc_conv.c ntc_mix.c press.c moist_link.c blow_cmd.c hp_main.c hp_safety.c drum_hall.c hp_ctrl.c comp_sup.c comp_guard.c comp_prot.c sd_sense.c rx_status.c hp_region.c
ct "서비스 메뉴의 냉매 점검 (제품 빌드)" "-DHP_10KG -DHP_PRODUCT" test_svcmenu.c svc_menu.c selftest_gate.c preheat_lock.c hp_diag.c rl78_app.c tank_sense.c time_left.c aux_mon.c app_nv.c pump_test.c cmac.c nv_lock.c nv_map.c wifi_gate.c ntc_conv.c ntc_mix.c press.c moist_link.c blow_cmd.c hp_main.c hp_safety.c drum_hall.c hp_ctrl.c comp_sup.c comp_guard.c comp_prot.c sd_sense.c rx_status.c hp_region.c
ct "냉매 자가 점검 문턱" "" test_diag.c hp_diag.c hp_region.c
ct "드럼 홀" "" test_drum_hall.c drum_hall.c
ct "드럼 홀 -> 압축기" "" test_drum_chain.c drum_hall.c hp_ctrl.c
ct "자석 하나" "" test_one_magnet.c drum_hall.c
ct "홀 잡음" "" test_noise.c drum_hall.c
ct "지역 고장" "" test_region_fault.c hp_region.c
ct "지역 규칙" "" test_region.c hp_region.c
ct "예약·원격·자동 끔 연결" "-DHP_10KG" test_power_app.c rl78_app.c tank_sense.c time_left.c aux_mon.c app_nv.c pump_test.c cmac.c nv_lock.c nv_map.c wifi_gate.c ntc_conv.c ntc_mix.c press.c moist_link.c blow_cmd.c hp_main.c hp_safety.c drum_hall.c hp_ctrl.c comp_sup.c comp_guard.c comp_prot.c sd_sense.c rx_status.c hp_region.c
ct "압축기 보호 E39·E49·E51·E52" "-DHP_10KG" test_trip.c rl78_app.c tank_sense.c time_left.c aux_mon.c app_nv.c pump_test.c cmac.c nv_lock.c nv_map.c wifi_gate.c ntc_conv.c ntc_mix.c press.c moist_link.c blow_cmd.c hp_main.c hp_safety.c drum_hall.c hp_ctrl.c comp_sup.c comp_guard.c comp_prot.c sd_sense.c rx_status.c hp_region.c
ct "제품 빌드에서 점검 건너뛰기 막기" "-DHP_10KG -DHP_PRODUCT" test_trip.c rl78_app.c tank_sense.c time_left.c aux_mon.c app_nv.c pump_test.c cmac.c nv_lock.c nv_map.c wifi_gate.c ntc_conv.c ntc_mix.c press.c moist_link.c blow_cmd.c hp_main.c hp_safety.c drum_hall.c hp_ctrl.c comp_sup.c comp_guard.c comp_prot.c sd_sense.c rx_status.c hp_region.c
ct "냉매 회로 불합격 E31·팬 고장 E27" "-DHP_10KG" test_leak.c rl78_app.c tank_sense.c time_left.c aux_mon.c app_nv.c pump_test.c cmac.c nv_lock.c nv_map.c wifi_gate.c ntc_conv.c ntc_mix.c press.c moist_link.c blow_cmd.c hp_main.c hp_safety.c drum_hall.c hp_ctrl.c comp_sup.c comp_guard.c comp_prot.c sd_sense.c rx_status.c hp_region.c
ct "온도 센서 바꿔 꽂힘 E54" "" test_ntc_mix.c ntc_mix.c
ct "저장 층: 빈 기판, 시리얼 명령, 정전" "-DHP_10KG" test_appnv.c rl78_boot.c svc_inputs.c rl78_app.c tank_sense.c time_left.c aux_mon.c app_nv.c pump_test.c cmac.c nv_lock.c nv_map.c wifi_gate.c ntc_conv.c ntc_mix.c press.c moist_link.c blow_cmd.c hp_main.c hp_safety.c drum_hall.c hp_ctrl.c comp_sup.c comp_guard.c comp_prot.c sd_sense.c rx_status.c hp_region.c
ct "32판 되풀이·더운 방·넘침" "-DHP_10KG" test_fw32.c hp_ctrl.c
ct "덜 말랐음 안내 남기기" "-DHP_10KG" test_hot_note.c rl78_app.c tank_sense.c time_left.c aux_mon.c app_nv.c pump_test.c cmac.c nv_lock.c nv_map.c wifi_gate.c moist_link.c ntc_conv.c ntc_mix.c press.c hp_main.c hp_safety.c drum_hall.c hp_ctrl.c comp_sup.c comp_guard.c comp_prot.c sd_sense.c rx_status.c hp_region.c
ct "물통 홀 둘, H68·H69, 배수 호스" "-DHP_10KG" test_tank33.c panel_cmd.c selftest_gate.c $L
ct "물통 홀 둘, H68·H69, 배수 호스 (H68 안내만)" "-DHP_10KG -DTANK_CHK_STOP=0" test_tank33.c panel_cmd.c selftest_gate.c $L
ct "릴레이 유지" "" test_relay_hold.c relay_hold.c
ct "물통에 물이 안 들어감, 송풍 먼저 30 s" "-DHP_10KG" test_tank.c hp_ctrl.c
ct "실내 센서와 되돌아온 바람 H05·H06" "-DHP_10KG" test_room.c hp_ctrl.c
ct "데우기 끝: 기동 직후 튐" "-DHP_10KG" test_warm.c hp_ctrl.c
ct "압축기 회전수 57 Hz 감시 (RX26T)" "" test_hzg.c hz_guard.c
ct "구김 방지" "-DHP_10KG" test_crease.c hp_ctrl.c
ct "코스 7개" "-DHP_10KG" test_course.c hp_ctrl.c
ct "남은 시간 표시" "-DHP_10KG" test_time_left.c time_left.c hp_ctrl.c
ct "보조 팬과 감속의 순서, 오일 회수" "-DHP_10KG" test_aux_order.c
ct "버튼 짧게·2초·서비스 조합" "" test_keys.c panel_keys.c
ct "버튼 (저소음을 켰을 때)" "-DFEATURE_QUIET=1" test_keys.c panel_keys.c
ct "10 kg 빌드 기본값" "-DHP_10KG" test_build10.c hp_ctrl.c
for p in "대기압:test_press.c press.c" "점검 문지기:test_gate.c selftest_gate.c" "EEPROM 배치:test_eeprom.c" "압축기 전류 보호 (RX26T):test_prot.c comp_prot.c comp_guard.c" "차단 핀 읽기 (RX26T):test_sd.c sd_sense.c comp_guard.c rx_status.c rl78_app.c tank_sense.c time_left.c aux_mon.c app_nv.c pump_test.c cmac.c nv_lock.c nv_map.c wifi_gate.c ntc_conv.c ntc_mix.c press.c moist_link.c blow_cmd.c hp_main.c hp_safety.c drum_hall.c hp_ctrl.c hp_region.c" "송풍 지령:test_blow.c blow_cmd.c" "보조 팬 늘 최소·팬 감시:test_aux.c aux_mon.c hp_ctrl.c" "잠금 기록 (비었음 = 가열 금지):test_nvlock.c nv_lock.c nv_map.c hp_ctrl.c" "잠금 상태 (인증):test_lock_states.c nv_lock.c nv_map.c hp_ctrl.c" "E50 해제 순서:test_unlock.c svc_unlock.c" "기록 자리 (데이터 플래시):test_nv.c nv_map.c" "보정 저장:test_cal.c cal_store.c" "예열 금지:test_plock.c preheat_lock.c" "조작 기판 명령:test_panel.c panel_cmd.c selftest_gate.c" "서비스 코드 보기:test_svc.c svc_codes.c" "토크 상수:test_ke.c ke_meas.c" "압축기 멈춤 감시:test_guard.c comp_guard.c" "점검 중 원격 막기:test_wifi_gate.c wifi_gate.c hp_region.c"; do
  ct "${p%%:*}" "" ${p#*:}; done
N=$((N+1)); if python3 ext/service/gen_codes.py --check hp_ctrl.h > "$T/g" 2>&1; then echo "합격 [코드 표 일치] $(tail -1 $T/g)"; else echo "불합격 [코드 표 일치] $(tail -2 $T/g)"; K=$((K+1)); fi
N=$((N+1)); for f in $L svc_menu.c preheat_lock.c hp_diag.c; do gcc -std=c99 -DHP_10KG -Wimplicit-function-declaration -c $f -o "$T/x.o" 2>&1 | grep implicit; done > "$T/g"; if [ -s "$T/g" ]; then echo "불합격 [선언 없이 쓴 함수] $(head -2 $T/g)"; K=$((K+1)); else echo "합격 [선언 없이 쓴 함수] 없음"; fi
N=$((N+1)); if python3 ext/electronics/gen_sensor.py --check > "$T/g" 2>&1; then echo "합격 [센서 상수와 부품표] $(tail -1 $T/g)"; else echo "불합격 [센서 상수와 부품표] $(tail -2 $T/g)"; K=$((K+1)); fi
gcc -std=c99 -O2 -w -shared -fPIC -o libhpctrl.so hp_ctrl.c -lm || { echo "불합격 [HIL 라이브러리 빌드]"; K=$((K+1)); }
pt "HIL 문" hil_door.py
pt "HIL 고장 식힘" hil_fault_cool.py
echo "전체 $N, 불합격 $K"
[ $K -eq 0 ]
