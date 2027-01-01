import sys; exec(open('/root/mfg/check/d2_1228/stop.py').read().split("print([ (n")[0])
for n in('hp_module_lower','rear_duct','hp_module_upper','drum_shell','rear_bulkhead','top_panel','roller_bracket_1','hp_pallet','drum_spider','base_doubler_cmp','bearing_doubler','bearing_doubler_rear'):
    s=L(n); print(n,'평균 두께 (2V/A)',round(2*s.Volume()/s.Area(),2),bb(s))
