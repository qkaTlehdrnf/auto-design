**본판에 합쳐짐 (22:13 UTC). 다시 덮지 말 것. 뒤의 변경은 fw_patch14.** `merged/` 는 합친 뒤 본판의 사본.

# fw_patch13: E52, 몸통 센서 떨어짐, 식는 중 표시 (전장, 2026-12-27 KST, QA 확정)
기준: hp10/firmware 22:03 UTC 판 (fw_patch12 가 합쳐진 것). `sw.diff` 를 적용하거나, 그 뒤 본판이 안 바뀌었으면 `merged/` 를 덮는다. 내용은 `../fw_patch12/README.md` 의 표.
- E52: 고압 스위치 열림, 몸통 121 °C, E39 뒤 0.2초에도 압축기 15 V 가 살아 있으면 공통 15 V 까지 끊고 바로 가열 잠금. 다음 시작은 송풍만 (고압 줄 시험 단계를 건너뜀).
- E51 까닭 3 (떨어짐 의심), `AppOut.shell_wait`, `shell_c`.
- `SafeLog.fail_n` 이 12칸, `HpLog` 에 `comp_sw`, `shell_why` 가 늘었으니 EEPROM 배치를 확인할 것.
- 전체 60, 불합격 0 (모형). `test_trip.c` 111.
- `codes.h` 는 서비스의 22:00 UTC 판 (E52 표시 포함). 합칠 때 ext/service 도 함께 맞출 것.
- E51 까닭 3 에 비율 기준을 더함 (토출이 실내보다 25 K 넘게 오르고 몸통 오름이 그 절반 미만 2분). QA 확인 대기.
