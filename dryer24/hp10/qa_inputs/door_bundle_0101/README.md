# QA 문 묶음 입력 (설계, 열다섯째 판 2027-01-01 23:28 UTC (사발 bowl_fix 둘째 판, 테 나사 열둘, 강판 보강 테 door_band 들어감), out/parts 에서 그대로 복사)
- 좌표는 본 조립체 그대로 (문 닫힘). 경첩 축 HX, HY = 525, −22 (hinge_pin 가운데), 축은 z 방향.
- 문 쪽 부품 무게 합 약 2.50 kg (CAD 부피 × 어림 밀도, bom.json). QA 가정 4.5 kg 보다 가벼움: 실물 무게는 시제품으로.
- 문 쪽: door_ring (기둥 Ø12.4 넷 + 강 통 ring_sleeve_*), door_trim, door_lens (강화유리 3.2), door_bowl (PC 사발), glass_foam·glass_pads·glass_tape (유리 잡는 완충), door_gasket, door_magnet, latch_hook (문 안쪽 M4 둘), hinge_door (강 3.0).
- 본체 쪽 (경계 조건용): hinge_fixed, hinge_barrel_1·2, hinge_bush_1·2, hinge_pin, pin_plug_1·2, hinge_tap_1·2 (앞판 뒤 닫힌 상자), door_catch, door_switch, door_hall, door_seal_soft.
- 나사: bom.json 의 fasteners (scr_hdoor_* 넷 = M5x8 강 통 → hinge_door 탭, 3.5 ±0.4 N·m + 고정제; scr_latch_hook_* 둘, scr_trim_* 열둘 = ST2.9x9.5 고리 뒤 y−21.6 -> 테, scr_bowl_* 여섯 = ST2.9x13 T10 사발 뒤 y−5 -> 고리 기둥 (21:4x), 테 나사는 T8, 0.6 ±0.1 N·m).
- 유리·사발이 고리에 붙는 방식은 디자인 D2 그대로 (유리 = 완충 띠·패드에 얹고 테 사이에 낌, 사발 = 고리에 딸깍·나사는 design/step_d2_hp10 README). 접착 가정이 필요하면 디자인에 확인.
- bearing_cup_tie 부피 −1.0 %: QA 입력 make.py 의 통 끝 판 앞 용접 너트 셋 (ytube 8/5) 을 따로 부품 tie_weldnut_1~3 (DIN 929 M5, Ø11) 으로 뺐기 때문 (모양은 같음).

- **22:5x 강판 보강 테 door_band** (27인치 door_frame 과 같은 ㄷ 단면, 반지름 28.8 줄임): 냉연 340 급 1.6, 바닥 r195~218.1 y−25~−23.4, 안 벽 r195~196.6 ~y−12.5, 바깥 벽 r216.5~218.1 ~y−19, 360° (경첩 원통 둘레·x505 밖은 비움). 경첩판과 레이저 겹침 용접 + 경첩 나사 넷 (강 통 3.4 -> 테 -> 경첩판), 걸쇠 나사 M4x14 는 테 바닥 탭. 유리와 안 닿음 (경첩판 앞 고무 띠 hinge_glass_pad 0.9, 유리와 0.5). QA 해석: 강판만 세는 모델 (유리·플라스틱 강성 뺌, 인증 283), 용접은 겹친 선, 사발 나사는 아직 고리 기둥 (27인치처럼 M4 로 테에 물릴지는 다음).
