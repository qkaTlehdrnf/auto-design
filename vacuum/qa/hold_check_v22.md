# VS1 22판: 붙드는 것 검사 (2027-01-02, CAD 만)
**부품 137개 가운데 붙드는 꼴이 없는 것 0 (21판은 33), 이음이 안 정해진 것 0 (21판은 27).** 가 (꼴이나 나사) 94, 나 (접착·누름·함께 사출·납땜) 43.
이것은 모양이 막는지만 본 것. 걸쇠가 힘에 휘는지, 접착이 견디는지는 QA 당김 시험 (배터리 200 N, 바닥 헤드·먼지통 120 N, 1 m 낙하 뒤) 으로 볼 것.

방법은 qa/hold_check_v21.md 와 같음 (부품마다 26 방향, 이웃과 겹침이 0.12 mm3 넘게 느는지). 봉 관과 위아래 이음은 접착된 것으로 봄. 못 보는 것: 기울여 빠지는 것, 걸쇠가 휘는 것.

## 잠긴 채 묶음을 통째로 민 값 (mm, 0.25 씩 밀어 처음 막힌 거리)
| 묶음 | 앞 | 뒤 | 왼 | 오른 | 위 | 아래 |
|---|---|---|---|---|---|---|
| 먼지통 | 0.25 | 0.5 | 0.5 | 0.5 | 0.25 | 0.25 |
| 배터리 | 0.25 | 0.75 | 0.5 | 0.5 | 0.5 | 0.25 |
| 바닥 헤드 | 0.5 | 0.25 | 0.25 | 0.25 | 0.25 | 0.25 |
| 봉+바닥 헤드 | 0.5 | 0.25 | 0.25 | 0.25 | 0.25 | 0.25 |
| 바닥 헤드 몸 (목 뺌) | 0.5 | 0.25 | 0.25 | 0.25 | 0.5 | 0.25 |
| 필터 서랍 | 0.25 | 0.25 | 0.75 | 0.5 | 0.25 | 0.25 |
| 모터 묶음 | 0.25 | 0.25 | 0.25 | 0.25 | 0.25 | 0.25 |
| 모터 누름 테 | 0.5 | 0.5 | 0.5 | 0.5 | 0.25 | 0.25 |
| 방아쇠 | 0.25 | 0.25 | 0.5 | 0.5 | 0.5 | 0.5 |
| 스위치 판 | 0.25 | 0.25 | 0.5 | 0.5 | 0.5 | 0.5 |
| 단추 | 0.5 | 0.5 | 0.5 | 0.5 | 0.5 | 0.25 |
| 불빛 관 | 0.25 | 0.25 | 0.25 | 0.25 | 0.5 | 0.25 |
| 윗 덮개 (단추·불빛과 함께) | 0.25 | 0.5 | 0.25 | 0.25 | 0.5 | 0.25 |
| 보호 기판 | 1.25 | 0.25 | 0.25 | 0.25 | 0.25 | 0.25 |
| 셀 운모 | 0.25 | 0.25 | 0.5 | 0.5 | 1.5 | 0.25 |
| 롤 | 0.25 | 0.25 | 0.25 | 0.25 | 0.25 | 0.25 |

걸쇠를 누른 모양으로 돌리면 먼지통, 배터리, 봉, 바닥 헤드가 모두 빠짐 (cad/out/check.json). 먼지통은 뒤를 약 4도 내려야 풀리므로 손으로 받쳐야 함.

## 부품 표 (qa/hold_table.csv 와 같음)
| 부품 | 묶음 | 판정 | 무엇이 붙드나 |
|---|---|---|---|
| head | 본체 | 가 | 나사 S1_0, S1_50, S1_100, S1_150 등 |
| socket_contact | 전장 | 가 | 이웃 꼴에 갇힘: head, wand_contact, harness_tip |
| tip_seal | 먼지통 | 가 | 이웃 꼴에 갇힘: cone_pack, shroud_core |
| shroud_core | 먼지통 | 가 | 이웃 꼴에 갇힘: shroud_mesh, head, cone_pack |
| shroud_mesh | 먼지통 | 가 | 이웃 꼴에 갇힘: shroud_core |
| cone_pack | 본체 | 가 | 나사 S2_40, S2_160, S2_280 |
| vf_plug_0 | 본체 | 가 | 이웃 꼴에 갇힘: cone_pack, vf_plate, plug_seal_plug |
| vf_plug_1 | 본체 | 가 | 이웃 꼴에 갇힘: cone_pack, vf_plate, plug_seal_plug |
| vf_plug_2 | 본체 | 가 | 이웃 꼴에 갇힘: cone_pack, vf_plate, plug_seal_plug |
| vf_plug_3 | 본체 | 가 | 이웃 꼴에 갇힘: cone_pack, vf_plate, plug_seal_plug |
| vf_plug_4 | 본체 | 가 | 이웃 꼴에 갇힘: cone_pack, vf_plate, plug_seal_plug |
| vf_plug_5 | 본체 | 가 | 이웃 꼴에 갇힘: cone_pack, vf_plate, plug_seal_plug |
| vf_plug_6 | 본체 | 가 | 이웃 꼴에 갇힘: cone_pack, vf_plate, plug_seal_plug |
| vf_plug_7 | 본체 | 가 | 이웃 꼴에 갇힘: cone_pack, vf_plate, plug_seal_plug |
| vf_plug_8 | 본체 | 가 | 이웃 꼴에 갇힘: cone_pack, vf_plate, plug_seal_plug |
| vf_plug_9 | 본체 | 가 | 이웃 꼴에 갇힘: cone_pack, vf_plate, plug_seal_plug |
| vf_plug_10 | 본체 | 가 | 이웃 꼴에 갇힘: cone_pack, vf_plate, plug_seal_plug |
| vf_plug_11 | 본체 | 가 | 이웃 꼴에 갇힘: cone_pack, vf_plate, plug_seal_plug |
| plug_seal_plug | 본체 | 나 | 마개와 판에 함께 사출 |
| plug_seal_plate | 본체 | 나 | 마개와 판에 함께 사출 |
| vf_plate | 본체 | 가 | 이웃 꼴에 갇힘: vf_plug_3, plug_seal_plate, vf_plug_1 |
| head_seal | 본체 | 가 | 이웃 꼴에 갇힘: head, wire_belt_R, wire_belt_L |
| cone_seal | 본체 | 가 | 이웃 꼴에 갇힘: chassis, cone_pack, vf_plug_5 |
| motor_clamp | 모터 | 가 | 이웃 꼴에 갇힘: chassis, fan_shroud, hepa |
| chassis | 본체 | 가 | 나사 S1_0, S1_50, S1_100, S1_150 등 |
| lead_grommet | 전장 | 가 | 이웃 꼴에 갇힘: chassis, motor_leads, rear_R |
| harness | 전장 | 가 | 이웃 꼴에 갇힘: wire_belt_R, chassis, head |
| harness_front | 전장 | 가 | 이웃 꼴에 갇힘: belt_front, head, harness_tip |
| harness_tip | 전장 | 가 | 이웃 꼴에 갇힘: head, socket_contact, belt_front |
| neck | 본체 | 가 | 이웃 꼴에 갇힘: neck_cover, head, wand_upper |
| neck_glue | 본체 | 나 | 구조용 접착제 자체 (목과 머리 볼, 걸이 0.6 이 둘째 막이) |
| neck_cover | 본체 | 가 | 이웃 꼴에 갇힘: neck, belt_front, head |
| filter_drawer | 필터 | 가 | 이웃 꼴에 갇힘: chassis, filter_seal, filter_seal_b |
| pre_filter | 필터 | 가 | 이웃 꼴에 갇힘: chassis, filter_drawer, motor_leads |
| filter_seal | 필터 | 나 | 서랍에 함께 사출 (v20·v21) |
| filter_seal_b | 필터 | 나 | 서랍에 함께 사출 (v20·v21) |
| hepa | 필터 | 가 | 이웃 꼴에 갇힘: chassis, motor_clamp, motor_mount_r |
| top_cap | 필터 | 가 | 이웃 꼴에 갇힘: chassis, bridge, hepa |
| belt_front | 본체 | 가 | 이웃 꼴에 갇힘: head, neck, harness |
| wire_belt_L | 본체 | 가 | 이웃 꼴에 갇힘: chassis, head, head_seal |
| wire_belt_R | 본체 | 가 | 이웃 꼴에 갇힘: harness, chassis, head |
| impeller | 모터 | 나 | 축에 누름 끼움 + 접착 (mfg v22_joints) |
| fan_shroud | 모터 | 나 | 서로 누름 끼움 + 접착 (mfg v22_joints); 묶음은 motor_clamp 가 붙듦 |
| diffuser | 모터 | 나 | 서로 누름 끼움 + 접착 (mfg v22_joints); 묶음은 motor_clamp 가 붙듦 |
| stator | 모터 | 나 | 고정자는 통에 접착, 베어링은 축에 누름, 앞뒤 컵과 물결 와셔가 축 방향을 막음 |
| motor_leads | 전장 | 가 | 이웃 꼴에 갇힘: chassis, lead_grommet, hepa |
| rotor | 모터 | 나 | 고정자는 통에 접착, 베어링은 축에 누름, 앞뒤 컵과 물결 와셔가 축 방향을 막음 |
| motor_can | 모터 | 나 | 서로 누름 끼움 + 접착 (mfg v22_joints); 묶음은 motor_clamp 가 붙듦 |
| bearing_f | 모터 | 나 | 고정자는 통에 접착, 베어링은 축에 누름, 앞뒤 컵과 물결 와셔가 축 방향을 막음 |
| bearing_r | 모터 | 나 | 고정자는 통에 접착, 베어링은 축에 누름, 앞뒤 컵과 물결 와셔가 축 방향을 막음 |
| wave_washer | 모터 | 나 | 고정자는 통에 접착, 베어링은 축에 누름, 앞뒤 컵과 물결 와셔가 축 방향을 막음 |
| motor_mount_f | 모터 | 가 | 이웃 꼴에 갇힘: fan_shroud, chassis, motor_mount_r |
| motor_mount_r | 모터 | 가 | 이웃 꼴에 갇힘: chassis, fan_shroud, hepa |
| rear_L | 손잡이 | 가 | 나사 S7_20, S3_16_100, S3_16_158, S4_0 등 |
| rear_R | 손잡이 | 가 | 나사 S7_-20, S3_-16_100, S3_-16_158, S4_0 등 |
| trigger | 손잡이 | 가 | 이웃 꼴에 갇힘: rear_R, trig_spring, rear_L |
| trig_switch | 전장 | 가 | 이웃 꼴에 갇힘: rear_R, rear_L, trigger |
| trig_spring | 전장 | 가 | 이웃 꼴에 갇힘: trigger, trig_switch, rear_L |
| ctrl_pcb | 전장 | 가 | 이웃 꼴에 갇힘: rear_R, rear_L, chassis |
| pcb_conn | 전장 | 나 | 제어 기판에 납땜 |
| pcb_conn_m | 전장 | 나 | 제어 기판에 납땜 |
| terminal | 전장 | 가 | 이웃 꼴에 갇힘: rear_R, rear_L, mica_front |
| bridge | 손잡이 | 가 | 윗 덮개 걸이 혀 둘이 손잡이 윗면 밑에 0.85 걸림. 관과 단추는 덮개 집게와 턱에 |
| led_pipe | 전장 | 가 | 윗 덮개 걸이 혀 둘이 손잡이 윗면 밑에 0.85 걸림. 관과 단추는 덮개 집게와 턱에 |
| mode_button | 전장 | 가 | 윗 덮개 걸이 혀 둘이 손잡이 윗면 밑에 0.85 걸림. 관과 단추는 덮개 집게와 턱에 |
| mode_switch | 전장 | 나 | 제어 기판에 납땜 |
| vent_film | 배터리 | 나 | 배터리 상자 윗면에 붙임, 뒤쪽 끝만 세게 |
| charge_jack | 배터리 | 나 | 보호 기판에 납땜 (기판은 상자 턱에 갇힘) |
| charge_cap | 배터리 | 가 | 끈 끝 매듭이 상자 안쪽에 걸림 (당겨 뺄 수 있음) |
| batt_case | 배터리 | 가 | 나사 S5_-1, S5_1 |
| batt_front | 배터리 | 가 | 나사 S5_-1, S5_1 |
| cell_barrier_v1 | 배터리 | 가 | 이웃 꼴에 갇힘: cell_holder_1, cell_holder_2, series_link_1 |
| cell_barrier_v2 | 배터리 | 가 | 이웃 꼴에 갇힘: cell_holder_1, cell_holder_2, series_link_2 |
| cell_barrier_v3 | 배터리 | 가 | 이웃 꼴에 갇힘: cell_holder_1, cell_holder_2, series_link_5 |
| cell_barrier_v4 | 배터리 | 가 | 이웃 꼴에 갇힘: cell_holder_1, cell_holder_2, series_link_4 |
| cell_barrier_h | 배터리 | 가 | 이웃 꼴에 갇힘: cell_holder_1, cell_holder_2, batt_case |
| series_link_1 | 배터리 | 나 | 셀 끝에 점 용접, 끝마다 넷 |
| series_link_2 | 배터리 | 나 | 셀 끝에 점 용접, 끝마다 넷 |
| series_link_3 | 배터리 | 나 | 셀 끝에 점 용접, 끝마다 넷 |
| series_link_4 | 배터리 | 나 | 셀 끝에 점 용접, 끝마다 넷 |
| series_link_5 | 배터리 | 나 | 셀 끝에 점 용접, 끝마다 넷 |
| mica_cells | 배터리 | 가 | 이웃 꼴에 갇힘: batt_case, series_link_3, cell_barrier_v1 |
| mica_rear | 배터리 | 나 | 접착면 (v14) |
| mica_bms | 배터리 | 나 | 접착면 (v14), 보호 기판 밑면에 |
| batt_contact | 배터리 | 가 | 이웃 꼴에 갇힘: batt_front, mica_front, rear_L |
| mica_front | 배터리 | 나 | 접착면 (v14) |
| cell_holder_1 | 배터리 | 가 | 이웃 꼴에 갇힘: cell_barrier_h, cell_3, cell_2 |
| cell_holder_2 | 배터리 | 가 | 이웃 꼴에 갇힘: cell_barrier_h, cell_3, cell_2 |
| cell_1 | 배터리 | 가 | 이웃 꼴에 갇힘: cell_holder_1, cell_holder_2, batt_case |
| cell_2 | 배터리 | 가 | 이웃 꼴에 갇힘: cell_holder_1, cell_holder_2, series_link_2 |
| cell_3 | 배터리 | 가 | 이웃 꼴에 갇힘: cell_holder_1, cell_holder_2, batt_case |
| cell_4 | 배터리 | 가 | 이웃 꼴에 갇힘: cell_holder_1, cell_holder_2, batt_case |
| cell_5 | 배터리 | 가 | 이웃 꼴에 갇힘: cell_holder_1, cell_holder_2, series_link_5 |
| cell_6 | 배터리 | 가 | 이웃 꼴에 갇힘: cell_holder_1, cell_holder_2, batt_case |
| bms | 배터리 | 가 | 이웃 꼴에 갇힘: batt_case, charge_cap, series_link_5 |
| batt_latch | 배터리 | 가 | 이웃 꼴에 갇힘: batt_latch_pin, rear_L, rear_R |
| batt_latch_pin | 배터리 | 가 | 이웃 꼴에 갇힘: batt_case, batt_latch, batt_latch_spring |
| batt_latch_spring | 배터리 | 가 | 이웃 꼴에 갇힘: batt_case, batt_latch, batt_latch_pin |
| cup | 먼지통 | 가 | 이웃 꼴에 갇힘: head, hinge_pin, flap |
| cup_seal | 먼지통 | 나 | 통·바닥 덮개에 함께 사출 |
| flap | 먼지통 | 가 | 이웃 꼴에 갇힘: cup, hinge_pin, flap_seal |
| tube_seal | 먼지통 | 나 | 통·바닥 덮개에 함께 사출 |
| flap_seal | 먼지통 | 나 | 통·바닥 덮개에 함께 사출 |
| hinge_pin | 먼지통 | 나 | 막힌 구멍 + 들어가는 쪽 0.1 턱 |
| cup_latch | 먼지통 | 가 | 이웃 꼴에 갇힘: latch_pin, latch_spring, head |
| latch_pin | 먼지통 | 나 | 걸쇠 귀에 누름 끼움 |
| latch_spring | 먼지통 | 가 | 이웃 꼴에 갇힘: cup, cup_latch |
| wand_tube | 봉 | 나 | 알루미늄 관과 위아래 이음에 접착 (틈 0.15) |
| wand_latch | 봉 | 가 | 이웃 꼴에 갇힘: wand_upper, wand_latch_spring, head |
| wand_latch_spring | 봉 | 가 | 이웃 꼴에 갇힘: wand_latch, wand_upper, wand_tube |
| wand_contact | 봉 | 가 | 이웃 꼴에 갇힘: wand_upper, head, socket_contact |
| wand_upper | 봉 | 나 | 알루미늄 관과 위아래 이음에 접착 (틈 0.15) |
| wand_socket_low | 봉 | 가 | 이웃 꼴에 갇힘: wand_lower, fh_contact, fh_spigot |
| wand_latch_low | 봉 | 가 | 이웃 꼴에 갇힘: wand_lower, wand_latch_spring_low, fh_spigot |
| wand_latch_spring_low | 봉 | 가 | 이웃 꼴에 갇힘: wand_latch_low, wand_lower, wand_tube |
| wand_lower | 봉 | 나 | 알루미늄 관과 위아래 이음에 접착 (틈 0.15) |
| wand_wire | 봉 | 나 | 양 끝 납땜·단자, 관 위 골과 아래 이음의 둥근 홈에 갇힘 |
| fh_cover | 바닥헤드 | 가 | 나사 S6_0, S6_1, S6_2, S6_3 |
| fh_base | 바닥헤드 | 가 | 나사 S6_0, S6_1, S6_2, S6_3 |
| fh_core | 바닥헤드 | 가 | 이웃 꼴에 갇힘: fh_bristle, fh_motor, fh_motor_flange |
| fh_bristle | 바닥헤드 | 가 | 이웃 꼴에 갇힘: fh_core, fh_motor, fh_cover |
| fh_motor | 바닥헤드 | 가 | 나사 S8_-8, S8_8 |
| fh_drive | 바닥헤드 | 나 | 모터 축에 누름 |
| fh_motor_flange | 바닥헤드 | 가 | 나사 S8_-8, S8_8 |
| fh_endcap | 바닥헤드 | 가 | 이웃 꼴에 갇힘: fh_cover, fh_bearing, fh_base |
| fh_bearing | 바닥헤드 | 나 | 끝마개 축에 누름 |
| fh_neck_seal | 바닥헤드 | 나 | 목 고리 끝에 함께 사출 |
| fh_pivot_L | 바닥헤드 | 나 | 안쪽 머리 + 목 구멍에 누름 |
| fh_wheel_L | 바닥헤드 | 가 | 이웃 꼴에 갇힘: fh_yoke, fh_wheel_cap_L, fh_spigot |
| fh_wheel_cap_L | 바닥헤드 | 나 | 바퀴에 눌러 끼움 (바퀴는 축 끝 굵은 머리가 따로 붙듦) |
| fh_pivot_R | 바닥헤드 | 나 | 안쪽 머리 + 목 구멍에 누름 |
| fh_wheel_R | 바닥헤드 | 가 | 이웃 꼴에 갇힘: fh_yoke, fh_wheel_cap_R, fh_pivot_R |
| fh_wheel_cap_R | 바닥헤드 | 나 | 바퀴에 눌러 끼움 (바퀴는 축 끝 굵은 머리가 따로 붙듦) |
| fh_yoke | 바닥헤드 | 가 | 이웃 꼴에 갇힘: fh_base, fh_cover, fh_wheel_R |
| fh_spigot | 바닥헤드 | 가 | 이웃 꼴에 갇힘: fh_contact, fh_hose, wand_lower |
| fh_hose | 바닥헤드 | 가 | 이웃 꼴에 갇힘: fh_spigot, fh_yoke, fh_pivot_R |
| fh_contact | 바닥헤드 | 가 | 이웃 꼴에 갇힘: fh_spigot, wand_socket_low, wand_lower |
