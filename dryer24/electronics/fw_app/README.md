# fw_app: RL78 주 프로그램의 제어 부분 (전장, 2026-12-26)
app_step 을 50 ms 마다 부른다. 순서: RX26T 상태 묶음 (CRC, 순번, 300 ms 끊김) → NTC 변환 → 송풍기 감시 → safe_step → 설계의 hp_tick.
hp_main 만으로는 (1) 처음부터 안 도는 송풍기, (2) 아주 느린 송풍기, (3) 통신이 같은 값만 되풀이하는 고장, (4) safe_step 연결이 빠져 있어 여기서 채운다.
시험 test_app.c: 안전 회로·통신·드럼·송풍기 모형을 모두 이어 14가지 고장 x 12시각 = 168, 7 kg·10 kg 빌드 모두 불합격 0. 정역 전환과 겹치는 최악은 fw_patch7 에서 따로 봄.
**아직 없음:** RL78 핀·ADC·UART·감시 타이머, EEPROM 저장, H61 추위 거절 연결, 수분 전극 변환, RX26T 쪽 전부 (모터 구동, 상태 묶음 보내기, RXF_DRUM_TURN 판정). 그래서 실제 기판에서는 아직 돌지 않는다.

## press.c (12-26)
대기압 센서 E48: 응답 없음·범위 밖 5 s, 값 굳음 120 s. 고장이면 저장값, 없으면 해수면 값이고 그동안 H01·H09 판정은 쉼. 저장은 전원 켤 때 한 번, 0.5 kPa 넘게 다를 때만. app_step 에 이음 (12-26 저녁). 해수면 값을 쓰는 동안 H01·H09 를 쉬는 것은 press_filter_ok 를 설계 filter_judge 에서 봐야 하며 아직 안 이음.

## selftest_gate.c (12-26)
버튼 조합만으로는 냉매 판정 (E31) 이 열리지 않고, T20 마개 안 서비스 버튼을 60 s 안에 1 s 눌러야 열린다. E31 은 stg_code 를 거쳐 다른 때는 나오지 않는다. 모듈을 바꿨을 때만 냉매 점검이 끝나야 시작된다 (기사가 고름, 기판이 스스로 알 수 없음. 서버 없음).
**아직 없음:** 자가 점검 순서 자체 (팬, 펌프, 냉매 판정 등) 와 E31 을 정하는 코드. 만들 때 이 문지기를 먼저 부르고, 화면과 기록 앞에서 stg_code 를 거친다.

## 12-26 저녁에 더한 것
door_power (끔 상태 홀 전원), blow_cmd (목표 풍량, 밀도비), 고지대 최대 시간 (hp_ctrl 고침은 ../fw_patch8/changes.diff). 시험: test_door_power 19, test_blow, test_press 13, test_gate 29.
door_power 는 app_step 바깥에서 부른다: run 이 1 일 때만 app_step, start 를 start_btn 에. 화재 감시는 끔 상태에서 쉬므로 dp_can_sleep 조건을 줄이지 말 것.

cal_store: 풍량 계수와 기준 회전수를 두 기판에 두고 맞춤 (test_cal). 값은 hp_factory_ref 와 blow_cmd 의 gain 으로 넘긴다. NONE·CONFLICT 면 ref 0 이라 filter_judge 가 저절로 쉰다.
**아직 없음:** 조작 기판 쪽 저장 코드와 통신 명령, EEPROM 쓰기, 서비스 메뉴 화면.

preheat_lock: 예열 금지 (test_plock). 켤 때 plock_boot → EEPROM 쓰기 → cal_sync 복사 순서를 지킬 것. 콘솔 명령 (보정 읽기, 모두 지우기, 쓰기) 은 serial_port.md 에 정했고 코드는 아직 없음.

panel_cmd: 조작 기판 → RL78 명령 목록 8개, 나머지 거절 (test_panel).

svc_codes: 서비스 모드에서 코드 개수와 번호 넘겨 보기 (test_svc). 서비스 모드는 문을 열고 버튼 조합, 넘기기는 시작이 아닌 버튼.

## 12-26 밤 (QA·인증 판정 반영)
- panel_cmd: 점검 중에는 예약·원격·코스를 받지 않고, 움직이는 시험 (팬·펌프·드럼·히터·기준 회전수·냉매) 은 명령으로 고르지도 시작하지도 못한다. 켤 때 보내는 사본은 36 바이트 (사본 32 + 짝 표식 4).
- selftest_gate 의 stg_motion_step: 움직이는 시험은 본체 시작 버튼을 누를 때마다 정해진 순서로 하나씩. 문을 열면 멈추고 새로 눌러야 한다. opened 가 1 인 순간에 remote_armed 와 예약을 지우고 ESP32 에 Wi-Fi 끄기를 보낸다.
- preheat_lock: 제품 번호 대신 짝 표식. EEPROM 기록이 12 → 8 바이트.
- **아직 없음:** 위 셋을 주 루프와 통신에 잇는 코드, PC_STOP 뒤 식힘 유지 확인. Wi-Fi 끄기 판단은 wifi_gate.c 에 있고 ESP32 에서 빌드·시험은 안 함 (../fw_patch10/README.md).
- 문을 살짝 연 경우의 E29 는 ../fw_patch9.
