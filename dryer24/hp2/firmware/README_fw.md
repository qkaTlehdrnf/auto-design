
## 12-26 16:00 묶음 (설계)
- 필터 판정 교체 (QA 고정 기준안, 법률 허용): 공장 기준 두 개 `hp_factory_ref(식힘 송풍 rpm, 드럼 멈춤 송풍 rpm)`. 식힘 끝 1분 평균이 +8 % 3번 이어지면 H01, +15 % 한 번이면 다음 시작 처음 60 s 압축기·드럼 멈춤 송풍으로 다시 재어 +10 % 아래면 풀림, 아니면 그 운전 송풍만 (H09). H01·H09 뒤에도 +8 % 3번이면 H04. 경고 없는 90회가 모두 +4 % 이상이면 hp_log.coil_check (고객 화면 없음), 기준 재측정 때 초기화.
- 지움: 회전수 학습 (청소 감지 재설정, 10회당 +0.5 %), runs_since_filter_out 으로 경고·송풍만 (HpLog 칸은 자리만 남김). 운전 중 안전망 (3,400 rpm 넘으면 45 Hz, 최대 회전 60 s 면 청소 표시) 과 필터 없으면 시작 안 함은 그대로.
- 주 루프: hp_main.c (드럼 홀 -> mot_fault -> hp_step, 송풍 회전수 0 이 3 s), 전장 rl78_app.c·ntc_conv.c 가 감쌈. drum_hall 은 전장 merged 판 (간격 3.5배, 절반 신호 기록만).
- 시험: test_filter.c 26, test_main.c 63, test_app.c 168, test_one_magnet.c 211, test_drum_chain.c 124 (모두 7 kg·10 kg). retired/ 의 hil_lint_seq·hil_rpm_seq 는 옛 학습 방식 시험이라 뺌.

## 12-26 17:3x 판 (설계)
- 시험 실행기 test_all.sh 3판 (QA R50): 빠진 파일·빌드 실패·실행 실패·요약 줄 불합격을 모두 불합격으로 셈, "전체 N, 불합격 K", 하나라도 있으면 종료 1. 다른 부서 시험은 ext/ (sync_ext.sh 로 복사) 만 봐서 묶음 안에서 혼자 돎. 파일 하나를 빼면 불합격 1 로 나오는 것 확인.
- 추위·예열 (QA 사양, 법률 조건): 센서 하나라도 5 °C 미만이면 시작 거부 H61. 모두 5 °C 이상이면 펌프 60 s 확인 (물받이 정상이면 풀림, 실패 한 번은 10 분 뒤 다시, 이어 두 번 E21). 시작 뒤 토출 < 실내 −5 K (예열 가능하면 + 10 °C 미만) 이면 ST_PREHEAT: preheat_ok 면 예열 지령 (최대 120 분, 문 열면 취소·새 누름), 아니면 추위 풀린 뒤 4 시간. 기다린 뒤 첫 3 분 가장 낮은 점. 날짜·시각·온도 변화율은 조건에 안 씀. HpIn sump_hi·preheat_ok, HpOut preheat·wait_min.
- 물받이 플로트: 5 s 걸러 압축기 끔 + 펌프 60 s, 그래도 높으면 E21 식힘. 대기 중 한 번 펌프 뒤 E21. 추위 풀린 뒤 30 분 안이면 H61. IPM NTC 없음: 대기 중 기록만 (svc_ipm_nan), 시작 때 E18 (추우면 H61 먼저). 시험 test_cold.c 48.
- 문 둘째 채널 값의 뜻을 hp_ctrl.h 한 곳 (door2_closed/door2_open, 254 = 열림) 에서 정하고 hp_ctrl·hp_safety·hp_main 이 씀.
- 전장 fw_patch9 (QA 수용): E29 새 규칙, 정전 대기, hp_comp_lost (밖에서 멈춘 압축기 3 분), SafeOut.hot_load -> rl78_app 가 H63 (고장 코드가 먼저). 새 시험 test_door_partial, test_outage, test_guard, test_h63 (설계, 복귀 직후 E50 먼저 포함).
- 알려진 불합격 1: 전장 fw_patch4/test_points.c 23행 "운전 중 걸쇠만 열림 -> 잠금" 은 QA 가 바꾼 E29 규칙 전 기대값. 전장이 고쳐야 함.

## 12-26 21:1x (설계) QA·인증 필수 항목
- panel_cmd: 점검 중 PC_SCHEDULE·PC_COURSE 거절 (전장 fw_patch10 판 사용). PC_SCHEDULE 은 이제 `sched_armed` (앱 예약 허용, 원격 허용과 따로) 와 1~1440분만 받음 (인증 12-27).
- hp_region: RG_NA 기본 코스 "Normal". RegionSpec.timed (시간 건조 / Timed Dry, 캐나다 프랑스어 REGION_TIMED_FR_CA). hp_power_started(): 시작 신호 (예약 끝·원격·본체) 때 예약과 두 허용을 모두 지움. hp_power_set_delay 1분 미만 거절. hp_power_arm_sched.
- rl78_app: HpPower 연결. AppIn remote_req·arm_remote_btn·arm_sched_btn·delay_min·delay_local·wifi_set·st_level, AppOut powered·wifi_on·delay_on·remote_armed·sched_armed. 매 주기 hp_power_fault → wg_rl78_step → 명령 → hp_power_step, 운전이 시작되면 hp_power_started. 예약·원격 대기 중에는 s.hold.
- fw_patch10 은 20:33 묶음 기준이라 git merge-file 3-way (기준 = hp10_package.zip 20:33) 로 합침. 겹침 5개 파일은 손으로.
- 시험: test_power_app.c 29 (되돌림 확인: 시작 때 지우는 코드를 빼면 3건 불합격), test_region_fault.c 판정, test_region.c 추가, test_panel 예약 허용·0분. 전체 58, 불합격 0 (hp2·hp10).

## 12-26 22:0x (설계) fw_patch11·12·13 합침
- fw_patch11 held.diff (누르고 기다리는 중 명령 잠금, 히터 없는 판 히터 시험 건너뜀), fw_patch12 (E39·재시도), fw_patch13 (E49·E51·E52, 식는 중 표시) 와 서비스 codes.h 22:00 판. test_all.sh 는 git merge-file 3-way (기준 = 앞 패치 merged).
- RX26T 압축기 전류 보호 comp_prot.c + test_prot.c (전장 fw_rx26, 23건) 를 본판 실행기에 넣음. comp_guard.c 는 본판과 같은 판 확인.
- test_eeprom.c: HpLog 176 B + SafeLog 40 B + 머리 16 B = 한 벌 232 B (한도 1 KB, 두 벌 464 B). 배치표 (주소) 는 아직 없음 -> 전장이 cal_store 와 함께 정할 것.
- 전체 61, 불합격 0 (hp2·hp10·QA용 zip 따로 풀어서).

## 12-27 01:2x UTC fw_patch21 합침 (fw_patch20 은 안 합침, 21 이 대신함)
- 23:27 본판에 electronics/fw_patch21/merged 를 덮음 (파일마다 "내 것에만 있는 줄" 확인: 모두 전장이 고친 같은 줄). codes.h 는 서비스 새 판, sync_ext.sh 뒤 70/70.
- 켤 때 순서: rl78_boot.c/h 새로 (anv_boot → app_init → app_set_nv → app_set_region). 하드웨어 main 은 이것만 부를 것. 지금은 링크 확인만 (test_appnv 줄), 순서를 바꾸면 잡는 시험은 아직 없음.
- 20 에 내가 넣었던 lock_feed 는 버림 (21 의 app_set_nv 가 같은 일).
- 남음 (전장): 플래시·UART·난수 하드웨어 코드, 기사 화면 → lk_svc_step, axis_stall_1ms 부르는 RX26T 구동 코드, 홀 신호선 단락 찾기.
- 01:2x 덧: fw_patch22 (23:55 본판 기준, 21 을 담음) 의 merged 로 다시 덮음. 내 것에만 있던 줄은 rl78_boot 링크 한 줄뿐 → 다시 넣음. 70/70. 서비스 요청 (85 °C 넘은 순간 정전 → 복귀 때 E50) 은 전장 수정판이 오면 덮을 것.
- 01:5x: fw_patch23 (온도 퓨즈 c05, 송풍기 권선 E25, E50·E53 구분, 기록은 멈춘 뒤만) patch 로 얹음, codes.h 는 서비스 01:42 판. 70/70.
- 02:1x: fw_patch24 (23 위, 인증 잠금 빈틈: 85 °C 표시 켜진 채 다른 잠금 쓰다 정전) patch 로 얹음. 71/71.
- 03:1x: fw_patch25 (센서 값 바뀐 부품표, 최대 420/460분, E37 빈틈, 막힘 알림). 주의: sync_ext.sh 가 전장 ext/ 사본 (인증 test_fault_stop 440분) 을 원본 400분으로 되돌리므로 merged/ext 를 다시 덮음. 72/72 (/tmp 사본에서; 마운트 위에서는 getcwd 오류로 파이썬 시험 4개가 거짓 불합격).

## 12-27 1346 UTC: 전장 fw_patch27 (26판 포함) 1차 + 2차 갱신 (서비스 문구 표, H02 화면, 까닭 c01·c02 유지)
patch --binary -p1 두 번, 실패 0. test_all (/tmp 사본): 전체 74, 불합격 0. QA용 zip: hp10/firmware_1346.zip

## 12-27 1437 UTC: 전장 fw_patch28 (55.7 Hz 전 시장, test_hzcap 지움) + fw_patch29 (H05·H06 방 온도, 30 °C 단계, 45 Hz 잠금 10분+60 s, E27)
patch --binary -p1 차례로, 실패 0. test_all (/tmp 사본): 28 뒤 74/74, 29 뒤 전체 76, 불합격 0. QA용 zip: hp10/firmware_1437.zip

## 12-27 15:2x UTC: 전장 fw_patch30 얹음 (본판 firmware_1437 위, patch 거부 0)
구김 방지 ST_CREASE 9, eco 신호, 방 온도 60분 규칙 (H05·H06, 30·35 °C 감속), 보조 팬 10분 기다림·28판 "설치 틈" 기준 거둠, 보정 칸 AMB_FIX_C. test_all: 전체 78, 불합격 0. QA zip: hp10/firmware_1525.zip
CAD 같은 때: 실내 NTC 를 z62 -> z78 (주머니 ntc_amb_pocket), 배수 이음 위 자리 z800 (P x100, T x45).

## 12-27 17:4x UTC: 전장 fw_patch31 얹음 (본판 firmware_1525 위, patch 거부 0)
43 °C 제어 규칙 (10분 뒤 64 °C 잠금, 62 °C 상한, 느린 기동), 둘째 넘침 센서 (젖으면 1초 뒤 E21; CAD overflow_probe), 더 마름 식, 물통 가득 뒤 이어 돌기, 시작 시간표. test_all: 전체 82, 불합격 0. QA zip: hp10/firmware_1745.zip

## 12-28 15:4x UTC: 전장 fw_patch32 얹음 (본판 firmware_1745 위, patch 거부 0)
내용은 electronics/fw_patch32/README.md (31판의 뜨거운 방 규칙·남은 시간·더 마름은 그대로). test_all.sh: 전체 85, 불합격 0. 계산·모의 시험이며 실물 측정은 없음. QA용 묶음 hp10/firmware_1545.zip (옛 1745·32 묶음은 지움).

## 12-28 16:2x UTC: 전장 fw_patch33 얹음 (본판 firmware_1545 위, patch 거부 0)
물통 쪽만 (감지 문턱 60 %, H68·H69, 배수 호스 맞춤). test_all.sh: 전체 87, 불합격 0. 알려진 문제 (전장): 35 °C 방 섬세 2 kg 이 43분에 38 % 젖은 채 H67 로 끝남, 34판에서 고침. 묶음에서 hp_ctrl.c.orig·__pycache__ 뺌 (인증 요청). QA용 hp10/firmware_1620.zip.

## 12-28 18:3x UTC fw_patch34 합침 (기준 firmware_1620 = 33판)
- `patch --binary -p1 < electronics/fw_patch34/sw.diff` 한 번, 거절 0. 방 30.5 °C 넘으면 시작 때 한 번 보조 팬 고속 (모든 코스), 데우기 잠금 61.5 °C 4초, 섬세 시작값 1:30, 출고 지역 저장 (REGION 0~3, ERR 8), r38 냉매량, r39 보조 팬 분, hp_diag.c (서비스 메뉴와는 아직 안 이어짐).
- 글 표: 전장 묶음의 ext/service 는 약 1시간 전 판이라 service/codes 의 최신 codes.csv, fr_ca.csv, manual_text.csv 로 바꿈 (17:24~17:47 판).
- test_all.sh 전체 90, 불합격 0 (글 표 바꾼 뒤 다시 돌림). QA 묶음 hp10/firmware_1835.zip (.orig·__pycache__ 없음).
- 35판은 잘못 셋 (E31 뒤 서비스 메뉴, 모듈 교체 뒤 시작 막음, E31 3분 쉼 기록) 때문에 따로 내지 않음. 34 -> 35 -> 36 -> 37 차례로 patch, 거절 0.
- 들어간 것: 냉매 점검 서비스 메뉴 (svc_menu.c, r38~r40), 호주 지역 4, SERIAL?, TEMP?, E31 푸는 길, E56, E26 (방열팬을 RL78 이 돌림, 멈추면 E26), r41·r42, 섬세 40 Hz 상한 (방 30 °C 초과), H66 시작 때 값으로. 부르는 쪽: svm_init 둘째 값이 NvIo 주소.
- 글 표는 37판 묶음 것 = service/codes 최신과 같음 (36판 시험 때 서비스 display.csv 의 E26 줄 "남은 시간과 번갈아" 가 "E 번호 항상 보임" 규칙에 걸렸음; 37판에서 정리됨).
- test_all.sh 전체 93, 불합격 0. QA 묶음 hp10/firmware_2045.zip.
- 아직: 냉매 점검 하드웨어 코드 (관 온도 센서 둘, 화면), 송풍기·드럼까지 함께 끊는 줄.

## 01-01 01:0x UTC 전장 40판 합침 (hp10/firmware_40.zip, 00:38 UTC 전체 묶음; 38·39판은 따로 안 합침)
- 전장 묶음을 그대로 쓰고 글 표 넷 (app_fr_ca, codes, fr_ca, manual_text) 만 service/codes 최신으로 바꿈. test_all.sh 전체 94, 불합격 0 (저장 층 시험이 약 10분 걸림).
- 인증 163절: 시제품용으로 받음 (7분·15분 쉼 포함). 저압 스위치·E58 은 41판.
- QA 묶음 hp10/firmware_0105.zip (.orig·__pycache__ 없음).
