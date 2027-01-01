"""서비스 묶음: 현장에서 한 덩어리로 떼는 부품들."""
FLEX = {"harness_ui", "harness_drive", "power_cord", "hose_fill", "hose_overflow", "hose_pump_out", "drain_loop_hose", "siphon_vent", "siphon_return", "hose_clip_1", "hose_clip_2", "hose_clip_3", "hose_clip_4", "hose_clip_5", "hose_clip_6", "hose_overflow_clip_1", "hose_overflow_clip_2", "hose_overflow_clip_3", "harness_drive_clip_1", "harness_drive_clip_2", "drum_belt", "ntc_air_out", "ntc_fire", "ntc_air_in", "ntc_grommet", "idler_torsion_spring", "dis_pclip",   # dis_pclip: 토출관 클립, 나사 1개 풀고 벌림 (7 kg CAD)
        "lint_bridge_spring", "rear_felt_foam", "front_felt_foam", "fire_sense_conn", "bulkhead_grommet_fs"}   # 눌리는 예압 부재
G = {
 "바닥": ["base_pan", "base_doubler_cmp", "base_doubler_drv"] + [f"{a}_{i}" for i in range(1, 5) for a in ("leveling_foot", "weldnut_M10")],
 "윗판": ["top_panel", "top_slide_hook", "top_corner_foam_L", "top_corner_foam_R", "top_hook_felt"],
 "뒤판": ["rear_panel", "rear_panel_stiffener", "rb_standoff_1", "rb_standoff_2", "rb_standoff_3", "label_w021_rear", "drain_port_P", "drain_port_T", "cord_drip_hood"],
 "왼옆판": ["side_panel_L", "top_lock_bracket", "top_lock_clipnut"], "오른옆판": ["side_panel_R", "gap_check_cover", "gap_cover_weldnut"],
 "앞판+문": ["front_panel", "ntc_amb", "ntc_amb_cup", "ntc_amb_pocket", "hinge_reinf_1", "hinge_reinf_2", "hinge_frame_leaf_1", "hinge_frame_leaf_2", "door_catch", "door_switch", "control_fascia",
          "controller_pcb", "knob", "button_cap_1", "button_cap_2", "button_cap_3", "button_cap_4", "display_lens",
          "door_outer", "door_inner_bowl", "door_gasket", "hinge_door_leaf_1", "hinge_door_leaf_2", "hinge_pin_1", "hinge_pin_2",
          "label_rating", "label_manual", "door_hall", "door_magnet", "fire_buzzer", "service_cap", "hinge_reinf_spare_1", "hinge_reinf_spare_2", "spare_side_plugs",
          # 12-28 D2 앞면
          "blank_cover", "hinge_fixed", "hinge_tap_1", "hinge_tap_2", "finger_guard", "door_seal_soft", "latch_plug", "sensor_plug", "flap_magnet_1", "flap_magnet_2", "control_skin", "skin_tape", "band_control_homelip", "home_lip",
          "ui_carrier_fr", "key_mat", "knob_seat", "button_power", "button_start", "button_opt_1", "button_opt_2", "button_opt_3", "label_copy", "door_ring", "door_trim", "door_lens", "glass_foam", "glass_pads", "glass_tape", "door_bowl", "latch_hook",
          "hinge_door", "hinge_barrel_1", "hinge_barrel_2", "hinge_bush_1", "hinge_bush_2", "pin_plug_1", "pin_plug_2", "hinge_pin"],
 "아래덮개": ["kick_flap"],   # 자석, 도구 없이 엶
 "물통": ["water_tank", "band_drawer", "tank_float_cage", "tank_float"], "카세트": ["plinth_filter_cassette", "plinth_sponge"],
 "앞칸막이": ["front_bulkhead", "front_lip_ring", "front_felt_seal", "roller_bracket_1", "roller_bracket_2", "tank_housing", "lint_housing", "moisture_bars", "lint_filter", "lint_felt_bridge", "lint_reed_switch", "lint_hall_sensor", "lint_filter_magnet", "tank_full_reed", "tank_full_hall", "fill_channel_cover", "thermal_fuse",   # 한 묶음으로 뗌 (조립 19단계와 같음)
          "drum_roller_1", "roller_spacer_f_1", "roller_spacer_r_1", "drum_roller_2", "roller_spacer_f_2", "roller_spacer_r_2"],
 "드럼": ["drum_shell", "drum_front_ring", "drum_rear_head", "drum_spider", "drum_hub", "drum_lifters_x3", "drum_hall_mag_holder_1", "drum_hall_magnet_1", "drum_hall_mag_holder_2", "drum_hall_magnet_2"],
 "스냅링": ["circlip_DIN471_20"], "베어링": ["bearing_6204"],
 "뒤칸막이": ["rb_grommet_T", "rear_bulkhead", "rear_bulkhead_leg", "rb_corner_doubler", "bearing_doubler_rear", "bearing_doubler", "bearing_housing", "rear_felt_seal"],
 "홀센서": ["drum_hall_carrier", "drum_hall_sensor", "drum_hall_conn"],   # 뒤에서 꽂아 1/8 돌림
 "뒤덕트": ["rear_duct", "rear_duct_foam"],
 "송풍기": ["fan_housing_rear", "fan_housing_front", "fan_impeller_FC170x80", "fan_motor_extrotor", "fan_motor_inner", "fan_inlet_gasket"],
 "드럼모터": ["drum_motor", "drum_motor_pulley", "motor_earth_spring", "motor_earth_bracket"], "모터받침": ["drive_bracket", "drum_motor_cradle"], "아이들러": ["idler_arm", "idler_pulley", "idler_stop_pin"],
 "펌프": ["condensate_pump"],
 "전기함덮개": ["ebox_lid", "ipm_fan", "ipm_fan_duct", "ipm_duct_foam"], "주기판": ["main_pcb", "pcb_components", "ipm_heatsink", "pcb_standoffs", "bus_test_points"], "전기함": ["ebox", "emi_filter", "ebox_hood", "ebox_drip_lip", "serial_port", "serial_sleeve", "e50_button", "e50_plunger", "e50_guide", "e50_spring", "e50_hall_cup", "ebox_grommet_hv", "ebox_grommet_lv", "ebox_strain_clamp"],
 "보조팬": ["aux_fan_120", "aux_fan_shroud"],
 "모듈덮개": ["hp_module_upper", "pipe_grommet_1", "pipe_grommet_2", "pipe_grommet_3", "pipe_grommet_4"],
 "HP모듈": ["harness_drive_cover", "cond_rear_divider", "sump_cover", "overflow_probe", "hp_pallet", "hp_module_lower", "module_seal_gasket", "plinth_cassette_seal", "compressor_R290", "cmp_terminal_cover", "evaporator", "condenser",
          "evap_side_foam_1", "evap_side_foam_2", "ts_wall_R", "ts_R_gasket", "evap_drain_wick", "evap_top_foam", "cond_top_foam", "aux_bracket", "aux_condenser",
          "pipe_discharge", "pipe_suction", "pipe_aux_out", "pipe_liquid", "filter_drier", "capillary_tube", "capillary_spool", "capillary_cap", "hp_switch", "service_port",
          "ntc_discharge", "ntc_cond_out", "ntc_evap_in", "ntc_suction", "dis_pclip_1", "dis_pclip_2", "comp_shell_ntc", "comp_ntc_band", "comp_ntc_clip", "comp_ntc_cap"] + [f"cmp_{a}_{i}" for i in (1, 2, 3) for a in ("grommet", "sleeve")],
}
