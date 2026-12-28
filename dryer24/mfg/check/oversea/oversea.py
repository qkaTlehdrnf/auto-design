"""해외 반제품: 부품별 운송 부피, 운임, 절감 (생산기술 어림). 절감 = 가공+표면처리+금형 상각의 (1-1/1.6). 운임 단가와 포장 배수는 가정"""
import csv,json,sys
R=float(sys.argv[1]) if len(sys.argv)>1 else 35.   # $/m3, 40ft 컨테이너 1대 약 1,900 $ ÷ 55 m3 (바다 + 양쪽 내륙 + 통관) 가정
B={r['\ufeff부품']:r for r in csv.DictReader(open('/mnt/project-files/dryer24/purchasing/out/bom_cost.csv',encoding='utf-8'))}
P=json.load(open('/mnt/project-files/dryer24/hp10/out/parts.json')); f=lambda x:float(x or 0)
pitch=dict(side_panel_L=10,side_panel_R=10,front_panel=8,top_panel=13,rear_panel=5,rear_panel_stiffener=7,front_bulkhead=12,rear_bulkhead=12,base_pan=13)
nest=dict(tank_housing=.6,lint_housing=.7,door_inner_bowl=.35,hp_module_lower=.45,hp_module_upper=.5,drum_lifters_x3=.04,door_outer=.7)
ext=['side_panel_L','side_panel_R','front_panel','top_panel','rear_panel','rear_panel_stiffener']
G={'판금 외장':ext,'배선':['harness_drive','harness_ui'],'열교환기 (모듈 공급사로)':['condenser','evaporator','aux_condenser'],
 '사출 (모듈 하우징, 모듈 공급사로)':['hp_module_lower','hp_module_upper'],
 '사출 (문·조작부, 외관)':[n for n in('door_outer','door_inner_bowl','control_fascia','display_lens','knob') if n in B],
 '사출 (안쪽, 공장으로)':['rear_duct','tank_housing','water_tank','fan_housing_rear','fan_housing_front','plinth_filter_cassette','lint_housing','lint_filter','drum_lifters_x3','fan_impeller_FC170x80']}
T=[0]*4; out=[]
for g,ns in G.items():
    V=S=C=0
    for n in ns:
        b=B.get(n) or {}; x,y,z=sorted(P[n]['bbox']) if n in P else (50,200,300)
        v=(pitch[n]*y*z/1e9 if n in pitch else x*y*z/1e9*nest.get(n,1))*1.3
        if n.startswith('harness'): v=.0035
        pr=f(b.get('가공 $'))+f(b.get('표면처리 $'))+f(b.get('금형 상각 $/대')); s=pr*.375
        if n.startswith('harness'): s=f(b.get('재료/구매 $'))*.3
        V+=v;S+=s;C+=f(b.get('대당 원가 $ (한국 생산)')); print(f'   {n:26s} 부피 {v*1000:5.1f} L 운임 {v*R:5.2f} 절감 {s:5.2f} 순 {s-v*R:5.2f}')
    print(f'{g}: 부품값 {C:.1f} $, 부피 {V:.3f} m3, 운임 {V*R:.2f}, 절감 {S:.2f}, 순 {S-V*R:.2f}'); T=[a+b for a,b in zip(T,(C,V,V*R,S))]
print('합 부품값 %.1f 부피 %.3f 운임 %.2f 절감 %.2f'%tuple(T))
allp=sum((f(r['가공 $'])+f(r['표면처리 $'])+f(r['금형 상각 $/대'])) for r in B.values() if r['구분'] in('sheet','inject','special')); print('판금·사출·특수 전체 가공+표면+금형',round(allp,1),'x .375 =',round(allp*.375,1))
