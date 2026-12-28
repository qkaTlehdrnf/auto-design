# 순무게: 최신 CAD 부피 x 재료 밀도. 산 부품은 부품표 값 또는 어림. D2 앞면은 design/step_d2_hp10, 물통은 6e
import json,re,collections,glob,os,cadquery as cq
R='/mnt/project-files/dryer24/'; d=json.load(open(R+'hp10/out/parts.json')); w=json.load(open(R+'hp10/out/weight10.json'))['parts']
RHO=[('펠트 예압',.05),('STS304 #80',.95),('STS|스테인리스',7.70),('SECC|SPCC|냉연|강판|S45C|SUS',7.85),('ADC12|AL6063|알루미늄',2.7),('PU 스펀지',.03),('EPDM',.15),('스펀지|폼|발포',.05),('펠트 예압',.05),('펠트',.30),('PP-T20|PP-T',1.05),('PP-G20',1.04),('PP',.905),('PC',1.2),('ABS',1.05),('PBT|PA66|POM|나일론',1.4),('실리콘|고무|NBR|HNBR',1.2),('인청동|황동|Cu Ø6|동관',8.9),('FR4',1.85),('강',7.85)]
FIX=dict(compressor_R290=8.0,drum_motor=2.9,evaporator=1.11,condenser=1.71,aux_condenser=.34,fan_motor_extrotor=.9,condensate_pump=.35,aux_fan_120=.18,ipm_fan=.05,pcb_components=.45,power_cord=.45,harness_ui=.25,harness_drive=.45,hose_pump_out=.05,hose_overflow=.03,hose_fill=.01,bearing_6204=.106,bearing_6204_2=.106,filter_drier=.08,water_tank=0,ipm_heatsink=.25,drain_port_P=.04,drain_port_T=.02)
OLD=('door_','hinge_','front_panel','control','button','knob','display','fire_buzzer','tank_float','water_tank','controller')      # D2·물통으로 대신
D2S={'front_panel':7.85,'glass|lens|door_glass':2.5,'hinge_(door|fixed|pin|tap|barrel)|pin':7.85,'door_magnet|flap_magnet|latch':5.}
tot=collections.OrderedDict(); un=[]
for k,v in d.items():
    if k.startswith(OLD) or k.startswith('FAST'): continue
    m=v['material'] or ''
    if k in FIX: g=FIX[k]
    else:
        r=next((q for p,q in RHO if re.search(p,m)),None)
        if r is None: g=(w.get(k,{}).get('kg') or 0); un.append((k,m[:22],round(v['volume_cm3']),g))
        else: g=v['volume_cm3']*r/1000
    tot[k]=(g,v['module'],m)
for f in sorted(glob.glob(R+'design/step_d2_hp10/*.step')):
    n=os.path.basename(f)[:-5]
    if n in('top_panel','drawer'): continue      # 서랍은 물통 6e + 띠로
    V=sum(s.Volume() for s in cq.importers.importStep(f).solids().vals())/1000; r=next((q for p,q in D2S.items() if re.search(p,n)),1.1); tot['D2 '+n]=(V*r/1000,'M6','')
tot['물통 6e']=(.65,'M5','PP'); tot['나사·클립·냉매·오일·라벨 (어림)']=(1.6,'M9','')
if __name__=='__main__':
    s=sum(q[0] for q in tot.values()); print('순무게',round(s,1),'부품표',75.8)
    for k,(g,md,m) in sorted(tot.items(),key=lambda t:-t[1][0])[:46]: print(f'{g:.2f} {k} [{md}] {m[:34]}  부품표 {w.get(k,{}).get("kg","-")}')
    c=collections.Counter()
    for k,(g,md,m) in tot.items(): c[md]+=g
    print({k:round(v,1) for k,v in c.items()}); st=sum(g for k,(g,md,m) in tot.items() if re.search('SECC|SPCC|STS|냉연',m) and k not in FIX); print('강판',round(st+tot['D2 front_panel'][0],1)); print('밀도 모름',sorted(un,key=lambda t:-t[2])[:25])
