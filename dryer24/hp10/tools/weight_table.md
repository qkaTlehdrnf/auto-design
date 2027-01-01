# 10 kg CAD 무게 표 (어림, tools/weight_table.py 로 만듦)

CAD 부피 x 재료 글로 고른 밀도 + 표준품 어림 (카탈로그 기억값). 판정용 아님.

| 모듈 | kg |
|---|---|
| M1 | 25.21 |
| M3 | 16.93 |
| M2 | 13.27 |
| M7 | 11.61 |
| M4 | 4.55 |
| M5 | 1.92 |
| M6 | 0.09 |
| 고침: rear_bulkhead 비드를 꽉 찬 살로 그림 (생산기술 12-31) | -0.40 |
| **합** | **73.2** |

무거운 부품 15:

- compressor_R290: 8.00 kg
- base_pan: 4.54 kg
- rear_bulkhead: 4.02 kg
- drum_shell: 3.85 kg
- side_panel_R: 3.55 kg
- side_panel_L: 3.55 kg
- rear_panel: 2.97 kg
- drum_rear_head: 2.87 kg
- top_panel: 2.52 kg
- drum_motor: 2.10 kg
- condenser: 2.00 kg
- hp_module_lower: 1.96 kg
- front_panel: 1.94 kg
- front_bulkhead: 1.71 kg
- rear_panel_stiffener: 1.42 kg

무게를 못 정한 부품 10개: lp_switch (-, 8 cm³), hinge_bush_1 (소결 부시 Ø12x1.5 턱, 0 cm³), hinge_bush_2 (소결 부시 Ø12x1.5 턱, 0 cm³), rbr_gus_weldnut_1_285 (DIN 929 M4 육각 용접 너트 (탄소 0.25 %, 0 cm³), rbr_gus_weldnut_2_285 (DIN 929 M4 육각 용접 너트 (탄소 0.25 %, 0 cm³), rbr_gus_weldnut_1_318 (DIN 929 M4 육각 용접 너트 (탄소 0.25 %, 0 cm³), rbr_gus_weldnut_2_318 (DIN 929 M4 육각 용접 너트 (탄소 0.25 %, 0 cm³), plug_lock_screw_top (M3x12 무두나사 (육각 1.5, 풀림 막이), 0 cm³), plug_lock_screw_bot (M3x12 무두나사 (육각 1.5, 풀림 막이), 0 cm³), e50_speaker (-, 14 cm³)

## 12-27 감량안 (CAD 에 아직 없음)
| 안 | kg | 상태 |
|---|---|---|
| 옆판 0.8 -> 0.7 + 비드 | -1.0 | 문 처짐 합격 (생산기술 12-31: 15 kg 0.00, 22.5 kg 0.06), QA 떨림·눌림 판정 대기 |
| 뒤판 0.8 -> 0.6 | -0.76 | QA FEA 대기 |
| 베어링 덧판 1.5 + 채널 1.2 | -0.67 | QA 판정 대기 (생산기술 12-31 추가) |
| 뒤 칸막이 1.2 -> 1.0 + 리브 | -0.6 | QA 모달 대기 |
| 앞 칸막이 1.2 -> 1.0 | -0.29 | QA FEA 대기 (생산기술 12-31 정정, 큰 구멍 때문) |
| 바닥판 1.2 -> 1.0 | -0.68 | 미룸 |
| 롤러 받침 2.0 -> 1.6 | 0 | 거둠 (1.6 이면 약 240 MPa, 항복 초과) |
| 드럼 뒤판 얇게 | 0 | 버림 |