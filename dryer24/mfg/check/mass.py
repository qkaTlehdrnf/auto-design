"""단계별 누적 질량·무게중심 (STL 부피 x 재질 밀도, 구매품은 지정 질량)."""
import json,trimesh,numpy as np,re,sys
O='/tmp/hp2/hp2/out/'
P=json.load(open(O+'parts.json'))
RHO=[('ADC12',2.7),('Cu',8.9),('SECC',7.85),('SPCC',7.85),('STS',7.8),('S45C',7.85),('강',7.85),('스프링',7.85),('SUS',7.8),('Al',2.7),('AL',2.7),('EPDM 독립',.15),('PE 폼',.03),('XPE',.03),('EPDM',1.15),('아라미드',.35),('PP-T20',1.05),('PP-G20',1.04),('PP',.91),('ABS',1.05),('PC',1.2),('PMMA',1.19),('PA66',1.14),('PBT',1.4),('실리콘',1.15),('폴리',.03),('스펀지',.05),('FR-4',1.9)]
FIX={'compressor_R290':8.0,'drum_motor':2.1,'fan_motor_extrotor':.9,'evaporator':1.25,'condenser':1.1,'aux_condenser':.75,'main_pcb':.35,'pcb_components':.45,'controller_pcb':.12,'ipm_heatsink':.25,'emi_filter':.2,'condensate_pump':.25,'aux_fan_120':.2,'ipm_fan':.03,'power_cord':.35,'harness_ui':.25,'harness_drive':.35,'bearing_6204':.106,'filter_drier':.08,'hp_switch':.04,'door_switch':.02,'display_lens':.02,'drum_roller_1':.03,'drum_roller_2':.03,'idler_pulley':.04,'plinth_sponge':.03}
out={}
for n,p in P.items():
  try: m=trimesh.load(O+f'parts/{n}.stl'); c=m.bounds.mean(0) if not m.is_volume else m.center_mass
  except Exception as e: print('no',n,e); continue
  rho=next((r for k,r in RHO if k in p['material']),None)
  mass=FIX.get(n) or p.get('mass_kg') or (p['volume_cm3']*rho/1000 if rho else None)
  if mass is None: print('? ',n,p['material'],p['volume_cm3']); mass=p['volume_cm3']*1.0/1000
  out[n]=dict(kg=round(mass,4),cg=[round(float(x),1) for x in c],step=p['step'],lo=[round(float(x),1) for x in m.bounds[0]],hi=[round(float(x),1) for x in m.bounds[1]])
json.dump(out,open('mass.json','w'),ensure_ascii=False,indent=0)
def grp(steps,ex=()):
  s=[v for n,v in out.items() if v['step'] in steps and n not in ex]; M=sum(v['kg'] for v in s); return round(M,2),[round(sum(v['kg']*v['cg'][i] for v in s)/M,1) for i in range(3)]
MOD={1.7,1.8,2,3,4,4.5,5,10}
print('module',grp(MOD));print('drum',grp({16}));print('rear bulk',grp({14}));print('front bulk',grp({19,19.1}));print('fan',grp({8}));print('ebox',grp({11.5}));print('front panel',grp({22}));print('door',grp({26}))
print('side',grp({12}),'top',grp({29}),'rear',grp({28}),'duct',grp({15}))
print('total',grp({v['step'] for v in out.values()}))
for n in ['drum_front_ring','front_lip_ring','hp_module_upper','hp_module_lower','compressor_R290','idler_arm','idler_pulley','drum_belt','ebox','fan_housing_rear','hp_pallet','drum_hub','bearing_6204','bearing_housing','leveling_foot_1','leveling_foot_4','base_pan','tank_housing','lint_housing','aux_condenser','pipe_discharge','pipe_suction','pipe_liquid','pipe_aux_out','filter_drier','drive_bracket','drum_lifters_x3']: print(n,out[n]['lo'],out[n]['hi'],out[n]['kg'])
