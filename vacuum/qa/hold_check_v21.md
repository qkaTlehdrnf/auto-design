# VS1 21판: 붙드는 것 없는 부품 검사 (2027-01-02, CAD 만, 형상은 안 바꿈)
QA 규칙 R64 에 더한 것. **21판은 합격이 아님: 부품 124개 가운데 33개는 붙드는 꼴이 없음.**

방법: 부품마다 26 방향으로 0.5·1·2·4·8 mm 밀어 이웃과 겹침이 0.12 mm3 넘게 느는지 봄 (메시). 밀린 이웃이 또 민다고 보고, 나사로 몸통에 묶인 부품에 닿으면 그 방향은 붙들린 것. 배터리 속은 배터리 상자, 먼지통 속은 통을 기준으로 한 번 더 봄. 의심되는 묶음은 통째로 더 멀리 밀어 확인 (cad/check2/far.py).
못 보는 것: 돌려서 풀리는 것, 걸쇠가 힘에 휘는 것, 나사 힘. fh_hose 는 메시가 안 만들어져 B-rep 으로 따로 봄.

판정: **가** 꼴이나 나사로 붙들림 50 / **나** 접착·함께 사출·용접이 설계 글에 적혀 있음 14 / **다** 이음이 그림에도 글에도 없음, 도면에 정해야 함 27 / **라** 붙드는 꼴이 없음 33.

## 라: 금형 전에 꼭 고칠 것 (안은 설계 제안, 아직 안 그림)
| 자리 | 지금 | 고칠 안 |
|---|---|---|
| 배터리 묶음 563 g | 뒤로 90 까지 아무것도 안 막음. 걸쇠는 선반 뒤 끝에 대기만 하고 상자에도 안 매여 있음 | 걸쇠에 축과 스프링, 선반 밑에 걸이 홈. 걸쇠가 덜 걸린 것을 알 수 있게 |
| 바닥 헤드와 봉 | 꽂혀만 있어 들면 빠짐 | 봉 아래에 위와 같은 걸쇠 |
| 바닥 헤드 몸과 목 고리 | 면만 맞닿음 | 고리에 테를 두르고 덮개와 바닥 사이 홈에 가둠 (도는 것은 그대로) |
| 먼지통 | 걸쇠를 안 눌러도 뒤로 5 밀리면 아래로 떨어짐 | 걸쇠 갈고리가 뒤로도 막게 (되도록 통 쪽만 바꿈) |
| 롤·끝마개, 브러시 모터 | 옆으로 그냥 빠짐 | 끝마개를 돌려 잠그는 걸이, 모터 받침 나사 |
| 바퀴 둘과 축 둘 | 바깥으로 빠짐 | 축 끝 걸이 또는 E링 |
| 모터 묶음 | 위로 11 (윗뚜껑까지) 빔, 고무 마찰뿐 | 배기 필터 밑 누름 테나 걸이 셋 |
| 필터 서랍 | 혀 고무 마찰뿐 | 딸깍 걸이 하나 |
| 방아쇠, 스위치 판, 불빛 관, 단추, 덮개 (bridge) | 막는 턱이나 자리가 없음. 단추는 누를 스위치도 안 그려져 있음 | 손잡이 안 홈과 턱, 기판 자리, 걸이 혀 |
| 보호 기판, 셀 앞 운모, 걸쇠 스프링 | 앞으로 12.5 / 11, 옆으로 빔 | 받침 다리 걸이, 앞 덮개 누름 갈비, 스프링 기둥 |

앞 판들의 "빼는 길 통과" 는 길이 막히지 않는다는 뜻일 뿐, 잠겨 있다는 뜻이 아니었음. 배터리 길이 그냥 통과한 것이 바로 걸쇠가 안 걸린다는 표시였는데 읽지 못함.
휘두름 해석: 바닥 헤드와 배터리가 붙어 있다고 보고 풀었음. 몸통·머리·손잡이 꼴은 고칠 때 거의 안 바뀌나 배터리 선반 홈, 모터 누름 걸이, 손잡이 안 턱은 rear·chassis 를 건드림.

## 부품 표 (qa/hold_table.csv 와 같음)
| 부품 | 묶음 | 판정 | 무엇이 붙드나 |
|---|---|---|---|
| head | 본체 | 가 | 나사 S1_0, S1_50, S1_100, S1_150 등 |
| socket_contact | 전장 | 가 | 이웃 꼴에 갇힘: head, wand_contact, neck |
| tip_seal | 먼지통 | 가 | 이웃 꼴에 갇힘: cone_pack, shroud_core |
| shroud_core | 먼지통 | 가 | 이웃 꼴에 갇힘: head, shroud_mesh, cone_pack |
| shroud_mesh | 먼지통 | 가 | 이웃 꼴에 갇힘: shroud_core |
| cone_pack | 본체 | 가 | 나사 S2_40, S2_160, S2_280 |
| vf_plug_0 | 본체 | 가 | 이웃 꼴에 갇힘: vf_plate, plug_seal_plug, cone_pack |
| vf_plug_1 | 본체 | 가 | 이웃 꼴에 갇힘: vf_plate, plug_seal_plug, cone_pack |
| vf_plug_2 | 본체 | 가 | 이웃 꼴에 갇힘: vf_plate, plug_seal_plug, cone_pack |
| vf_plug_3 | 본체 | 가 | 이웃 꼴에 갇힘: vf_plate, plug_seal_plug, cone_pack |
| vf_plug_4 | 본체 | 가 | 이웃 꼴에 갇힘: vf_plate, plug_seal_plug, cone_pack |
| vf_plug_5 | 본체 | 가 | 이웃 꼴에 갇힘: vf_plate, plug_seal_plug, cone_pack |
| vf_plug_6 | 본체 | 가 | 이웃 꼴에 갇힘: vf_plate, plug_seal_plug, cone_pack |
| vf_plug_7 | 본체 | 가 | 이웃 꼴에 갇힘: vf_plate, plug_seal_plug, cone_pack |
| vf_plug_8 | 본체 | 가 | 이웃 꼴에 갇힘: vf_plate, plug_seal_plug, cone_pack |
| vf_plug_9 | 본체 | 가 | 이웃 꼴에 갇힘: vf_plate, plug_seal_plug, cone_pack |
| vf_plug_10 | 본체 | 가 | 이웃 꼴에 갇힘: vf_plate, plug_seal_plug, cone_pack |
| vf_plug_11 | 본체 | 가 | 이웃 꼴에 갇힘: vf_plate, plug_seal_plug, cone_pack |
| plug_seal_plug | 본체 | 나 | 마개와 판에 함께 사출 |
| plug_seal_plate | 본체 | 나 | 마개와 판에 함께 사출 |
| vf_plate | 본체 | 가 | 이웃 꼴에 갇힘: vf_plug_1, vf_plug_9, vf_plug_10 |
| head_seal | 본체 | 가 | 이웃 꼴에 갇힘: head, wire_belt_L, wire_belt_R |
| cone_seal | 본체 | 가 | 이웃 꼴에 갇힘: chassis, vf_plug_8, cone_pack |
| chassis | 본체 | 가 | 나사 S1_0, S1_50, S1_100, S1_150 등 |
| lead_grommet | 전장 | 가 | 이웃 꼴에 갇힘: chassis, motor_leads, rear_L |
| harness | 전장 | 가 | 이웃 꼴에 갇힘: wire_belt_R, chassis, head |
| harness_front | 전장 | 가 | 이웃 꼴에 갇힘: belt_front, head, harness |
| harness_tip | 전장 | 가 | 이웃 꼴에 갇힘: head, belt_front, socket_contact |
| neck | 본체 | 가 | 이웃 꼴에 갇힘: head, neck_cover, wand_upper |
| neck_glue | 본체 | 나 | 구조용 접착제 자체 (목과 머리 볼, 걸이 0.6 이 둘째 막이) |
| neck_cover | 본체 | 가 | 앞 조각 걸쇠 혀가 목에 0.13 걸림 + belt_front |
| filter_drawer | 필터 | 라 | 옆으로 나오는 것을 혀 고무 마찰만 막음. 딸깍 걸이 필요 |
| pre_filter | 필터 | 라 | 옆으로 나오는 것을 혀 고무 마찰만 막음. 딸깍 걸이 필요 |
| filter_seal | 필터 | 나 | 서랍에 함께 사출 (v20·v21) |
| filter_seal_b | 필터 | 나 | 서랍에 함께 사출 (v20·v21) |
| hepa | 필터 | 가 | 이웃 꼴에 갇힘: chassis, motor_mount_r, motor_leads |
| top_cap | 필터 | 가 | 이웃 꼴에 갇힘: chassis, bridge, hepa |
| belt_front | 본체 | 가 | 이웃 꼴에 갇힘: head, neck, harness |
| wire_belt_L | 본체 | 가 | 이웃 꼴에 갇힘: chassis, head, head_seal |
| wire_belt_R | 본체 | 가 | 이웃 꼴에 갇힘: harness, chassis, head |
| impeller | 모터 | 다 | 축에 누름 끼움 + 접착 (글에 없음) |
| fan_shroud | 모터 | 다 | 서로 누름 끼움 또는 접착 (글에 없음) |
| diffuser | 모터 | 다 | 서로 누름 끼움 또는 접착 (글에 없음) |
| stator | 모터 | 다 | 베어링 누름 끼움, 통과 디퓨저 접착 또는 누름 (글에 없음) |
| motor_leads | 전장 | 가 | 이웃 꼴에 갇힘: chassis, lead_grommet, hepa |
| rotor | 모터 | 다 | 베어링 누름 끼움, 통과 디퓨저 접착 또는 누름 (글에 없음) |
| motor_can | 모터 | 다 | 베어링 누름 끼움, 통과 디퓨저 접착 또는 누름 (글에 없음) |
| bearing_f | 모터 | 다 | 베어링 누름 끼움, 통과 디퓨저 접착 또는 누름 (글에 없음) |
| bearing_r | 모터 | 다 | 베어링 누름 끼움, 통과 디퓨저 접착 또는 누름 (글에 없음) |
| motor_mount_f | 모터 | 라 | 모터 묶음이 위로 11 (윗뚜껑까지) 막는 것 없음. 고무 마찰뿐 |
| motor_mount_r | 모터 | 라 | 모터 묶음이 위로 11 (윗뚜껑까지) 막는 것 없음. 고무 마찰뿐 |
| rear_L | 손잡이 | 가 | 나사 S7_20, S3_16_100, S3_16_158, S4_0 등 |
| rear_R | 손잡이 | 가 | 나사 S7_-20, S3_-16_100, S3_-16_158, S4_0 등 |
| trigger | 손잡이 | 라 | 앞으로 22 까지 막는 턱 없음. 뒤 날개를 막는 턱 필요 |
| trig_switch | 전장 | 라 | 자리도 고정도 없음 (옆 8, 위 19 까지 빔). 손잡이 안에 홈 필요 |
| ctrl_pcb | 전장 | 가 | 이웃 꼴에 갇힘: rear_L, rear_R, chassis |
| pcb_conn | 전장 | 다 | 제어 기판에 납땜 (글에 안 적혀 있음) |
| pcb_conn_m | 전장 | 다 | 제어 기판에 납땜 (글에 안 적혀 있음) |
| terminal | 전장 | 가 | 이웃 꼴에 갇힘: rear_L, rear_R, batt_front |
| bridge | 손잡이 | 라 | 위로 열림. 걸이 혀나 접착 필요 |
| led_pipe | 전장 | 라 | 아래로 30 까지 빔. 단추는 누를 스위치와 받침도 없음 |
| mode_button | 전장 | 라 | 아래로 30 까지 빔. 단추는 누를 스위치와 받침도 없음 |
| vent_film | 배터리 | 나 | 배터리 상자 윗면에 붙임, 뒤쪽 끝만 세게 |
| charge_jack | 배터리 | 다 | 배터리 상자에 접착 또는 걸이 (앞으로 열림) |
| charge_cap | 배터리 | 가 | 끈 끝 매듭이 상자 안쪽에 걸림 (당겨 뺄 수 있음) |
| batt_case | 배터리 | 라 | **배터리 묶음 563 g 이 뒤로 그냥 빠짐.** 레일은 위아래·옆만 잡고 걸쇠가 안 걸림 |
| batt_front | 배터리 | 라 | **배터리 묶음 563 g 이 뒤로 그냥 빠짐.** 레일은 위아래·옆만 잡고 걸쇠가 안 걸림 |
| cell_barrier_v1 | 배터리 | 가 | 이웃 꼴에 갇힘: cell_holder_2, cell_holder_1, series_link_1 |
| cell_barrier_v2 | 배터리 | 가 | 이웃 꼴에 갇힘: cell_holder_2, cell_holder_1, series_link_2 |
| cell_barrier_v3 | 배터리 | 가 | 이웃 꼴에 갇힘: cell_holder_2, cell_holder_1, series_link_5 |
| cell_barrier_v4 | 배터리 | 가 | 이웃 꼴에 갇힘: cell_holder_2, cell_holder_1, series_link_4 |
| cell_barrier_h | 배터리 | 가 | 이웃 꼴에 갇힘: cell_holder_2, cell_holder_1, batt_case |
| series_link_1 | 배터리 | 나 | 셀 끝에 점 용접, 끝마다 넷 |
| series_link_2 | 배터리 | 나 | 셀 끝에 점 용접, 끝마다 넷 |
| series_link_3 | 배터리 | 나 | 셀 끝에 점 용접, 끝마다 넷 |
| series_link_4 | 배터리 | 나 | 셀 끝에 점 용접, 끝마다 넷 |
| series_link_5 | 배터리 | 나 | 셀 끝에 점 용접, 끝마다 넷 |
| mica_cells | 배터리 | 라 | 앞으로 11 까지 밀림. v13 의 "상자 턱에 갇힘" 은 뒤쪽만 맞음 |
| mica_rear | 배터리 | 나 | 접착면 (v14) |
| mica_bms | 배터리 | 나 | 접착면 (v14), 보호 기판 밑면에 |
| batt_contact | 배터리 | 가 | 이웃 꼴에 갇힘: batt_front, rear_L, rear_R |
| mica_front | 배터리 | 나 | 접착면 (v14) |
| cell_holder_1 | 배터리 | 가 | 이웃 꼴에 갇힘: cell_barrier_h, cell_3, cell_1 |
| cell_holder_2 | 배터리 | 가 | 이웃 꼴에 갇힘: cell_barrier_h, cell_3, cell_1 |
| cell_1 | 배터리 | 다 | 받침 안에서 앞으로 약 4.5 밀림. 받침에 접착 (글에 없음) |
| cell_2 | 배터리 | 다 | 받침 안에서 앞으로 약 4.5 밀림. 받침에 접착 (글에 없음) |
| cell_3 | 배터리 | 다 | 받침 안에서 앞으로 약 4.5 밀림. 받침에 접착 (글에 없음) |
| cell_4 | 배터리 | 다 | 받침 안에서 앞으로 약 4.5 밀림. 받침에 접착 (글에 없음) |
| cell_5 | 배터리 | 다 | 받침 안에서 앞으로 약 4.5 밀림. 받침에 접착 (글에 없음) |
| cell_6 | 배터리 | 다 | 받침 안에서 앞으로 약 4.5 밀림. 받침에 접착 (글에 없음) |
| bms | 배터리 | 라 | 앞 12.5, 뒤 5 까지 밀림. 받침 다리에 걸이나 나사 필요 |
| batt_latch | 배터리 | 라 | 아무 데도 안 걸려 있고, 손잡이 선반 뒤 끝에 대기만 함. 축·스프링·걸이 홈 없음 |
| cup | 먼지통 | 라 | 걸쇠를 안 눌러도 컵이 뒤로 5 밀리면 아래로 빠짐. 실의 마찰뿐 |
| cup_seal | 먼지통 | 다 | 함께 사출 또는 홈 (글에 없음, 지금은 평평한 면에 놓임) |
| flap | 먼지통 | 라 | 걸쇠를 안 눌러도 컵이 뒤로 5 밀리면 아래로 빠짐. 실의 마찰뿐 |
| tube_seal | 먼지통 | 다 | 함께 사출 또는 홈 (글에 없음, 지금은 평평한 면에 놓임) |
| flap_seal | 먼지통 | 다 | 함께 사출 또는 홈 (글에 없음, 지금은 평평한 면에 놓임) |
| hinge_pin | 먼지통 | 다 | 핀 Ø2.5 가 구멍 Ø2.6 에 헐거움. 한쪽 끝을 누름 끼움으로 |
| cup_latch | 먼지통 | 라 | 걸쇠를 안 눌러도 컵이 뒤로 5 밀리면 아래로 빠짐. 실의 마찰뿐 |
| latch_pin | 먼지통 | 다 | 핀 Ø2.5 가 구멍 Ø2.6 에 헐거움. 한쪽 끝을 누름 끼움으로 |
| latch_spring | 먼지통 | 라 | 옆과 아래로 열림. 스프링 안 기둥이나 둘레 벽 필요 |
| wand_tube | 봉 | 다 | 알루미늄 관과 위아래 이음의 접착 또는 눌러 물림 (글에 없음) |
| wand_latch | 봉 | 가 | 이웃 꼴에 갇힘: wand_upper, head, wand_tube |
| wand_contact | 봉 | 가 | 이웃 꼴에 갇힘: wand_upper, head, socket_contact |
| wand_upper | 봉 | 다 | 알루미늄 관과 위아래 이음의 접착 또는 눌러 물림 (글에 없음) |
| wand_lower | 봉 | 다 | 알루미늄 관과 위아래 이음의 접착 또는 눌러 물림 (글에 없음) |
| wand_wire | 봉 | 다 | 양 끝 납땜·단자 (글에 없음) |
| fh_cover | 바닥헤드 | 라 | **바닥 헤드 몸이 목 고리 (fh_collar) 와 면만 맞닿음. 들면 떨어짐.** 고리를 덮개와 바닥 사이에 가두는 턱 필요 |
| fh_base | 바닥헤드 | 라 | **바닥 헤드 몸이 목 고리 (fh_collar) 와 면만 맞닿음. 들면 떨어짐.** 고리를 덮개와 바닥 사이에 가두는 턱 필요 |
| fh_core | 바닥헤드 | 라 | 롤과 끝마개가 옆으로 그냥 빠짐. 끝마개 돌려 잠그는 걸이 필요 |
| fh_bristle | 바닥헤드 | 라 | 롤과 끝마개가 옆으로 그냥 빠짐. 끝마개 돌려 잠그는 걸이 필요 |
| fh_motor | 바닥헤드 | 라 | 롤 쪽으로 열림 (끝마개가 잠기면 함께 막힘). 받침을 덮개에 나사나 홈으로 |
| fh_drive | 바닥헤드 | 라 | 롤과 끝마개가 옆으로 그냥 빠짐. 끝마개 돌려 잠그는 걸이 필요 |
| fh_motor_flange | 바닥헤드 | 라 | 롤 쪽으로 열림 (끝마개가 잠기면 함께 막힘). 받침을 덮개에 나사나 홈으로 |
| fh_endcap | 바닥헤드 | 라 | 롤과 끝마개가 옆으로 그냥 빠짐. 끝마개 돌려 잠그는 걸이 필요 |
| fh_bearing | 바닥헤드 | 라 | 롤과 끝마개가 옆으로 그냥 빠짐. 끝마개 돌려 잠그는 걸이 필요 |
| fh_collar | 바닥헤드 | 라 | **바닥 헤드 몸이 목 고리 (fh_collar) 와 면만 맞닿음. 들면 떨어짐.** 고리를 덮개와 바닥 사이에 가두는 턱 필요 |
| fh_pivot_L | 바닥헤드 | 라 | 안팎으로 빠짐 (바깥은 바퀴까지 2). 머리 있는 핀이나 E링 |
| fh_wheel_L | 바닥헤드 | 라 | 바깥으로 빠짐. 축 끝 걸이나 E링 |
| fh_pivot_R | 바닥헤드 | 라 | 안팎으로 빠짐 (바깥은 바퀴까지 2). 머리 있는 핀이나 E링 |
| fh_wheel_R | 바닥헤드 | 라 | 바깥으로 빠짐. 축 끝 걸이나 E링 |
| fh_yoke | 바닥헤드 | 가 | 나사는 없고 축 둘로 꼭지에 걸림 (축이 안 빠질 때) |
| fh_spigot | 바닥헤드 | 라 | **봉 아래에 꽂혀만 있음. 들면 바닥 헤드 전체가 빠짐.** 봉 아래 걸쇠 필요 |
| fh_hose | 바닥헤드 | 다 | 고리와 꼭지에 물림 또는 접착 (글에 없음) |
