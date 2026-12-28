# fw_patch8 (전장, 2026-12-26): 본판 hp_ctrl·hp_main 고침 두 가지
1. 고지대 최대 시간: 표준 330 → 360 분, 나머지 x 1.1. 시작할 때 HpIn.high_alt 를 붙잡음 (성능·QA).
2. HpMainIn.drum_rpm: 코스의 실제 드럼 지령으로 홀 판정 (QA). 0 이면 46.
적용: changes.diff. 함께 넣을 것: ../fw_patch7/merged/ 의 drum_hall, ../fw_app/ 의 rl78_app·press·blow_cmd·door_power·selftest_gate.
시험: test_course_rpm 336 (20~50 rpm 8 가지, 거짓 0, 끊김에서 꺼짐까지 최악 13.3 s), test_alt 9, 기존 앱 168, 주 루프 63. 7 kg·10 kg 모두 불합격 0. 끊김이 정역 전환과 겹치는 최악은 fw_patch7 test_noise 의 18.9 s.
