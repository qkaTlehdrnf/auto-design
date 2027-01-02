"""세탁기 W10 원가·여섯 시장 손익 5차 (2027-01-02, 마케팅·구매·생산기술 판정 반영). 재료·노무·간접비 단가는 건조기 구매 모델 (dryer24/purchasing/cost_model.py) 값, 구매품은 어림 (견적 없음).
시장 조건 (부가세·유통 몫·판촉·배송·보증·운임) 은 건조기 sales_model 값을 그대로 씀. 관세는 미국 25 % (HTS 8450, 백악관 2026-06 부속서 I-B)."""
import json,os
H=os.path.dirname(os.path.abspath(__file__)); J=json.load(open(H+'/cad/parts.json'))
RATE=dict(sheet=.85,pcm=1.12,sts=1.55,al=2.9,ppgf=1.65,pp=1.05,abs=1.55,epdm=3.0,conc=.16,glass=1.8)
def m(*n): return sum(J[k]['m'] for k in n)
LAB,PROC,OH,SCR=28.0,1.6,.12,.03
B=[] # 이름, 재료 $, 가공 $ (한국 배수 전), 금형 만$, 메모
def part(nm,mass,rate,proc,tool,memo='',scrap=1.25): B.append((nm,mass*rate*scrap,proc*PROC,tool*PROC,memo,'만듦'))
def buy(nm,usd,memo='어림'): B.append((nm,usd*1.07,0,0,memo,'삼'))
part('드럼 통·앞뒤 판 (STS430)',m('drum_shell','drum_front','drum_back'),1.55,2.6,32,'타공·말기·심',1.35)
part('스파이더 (ADC12, 도장)',m('spider'),2.9,1.6,7); part('축 (SCM440)',m('shaft'),1.3,2.2,1.5,scrap=1.5); part('풀리',m('pulley'),2.9,.8,4)
part('수조 앞·뒤 (PP-GF30)',m('tub_front','tub_rear'),1.65,3.8,31,'인서트 성형, 베어링 자리 뒤 가공, 금형은 생산기술 45만~55만',1.03); part('베어링통',m('bearing_housing'),2.9,1.2,4)
part('콘크리트 추 3',m('cw_front_L','cw_front_R','cw_top'),.16,1.5,3,scrap=1.03)
part('옆판 2 (PCM)',m('side_panel_L','side_panel_R'),1.12,1.2,7.8,'금형은 생산기술 10만~15만'); part('앞판',m('front_panel'),1.12,1.5,14,scrap=1.5); part('윗판',m('top_panel'),1.12,.7,6)
part('바닥판·뒤판·가로대·옆대',m('base_pan','rear_panel','rail_front','rail_strap','rail_rear','front_rib_bottom','front_rib_top','spring_rail_L','spring_rail_R'),.85,2.8,26)
part('문 강판 테·유리 누름 테 (340 급, 전착, 레이저 용접)',m('door_frame','door_inner'),.85,1.5,6,'4차; 테는 건조기와 같은 금형, 값은 어림',1.8); part('문 (고리 2, 경첩 덮개, 막이)',m('door_ring','door_trim','hinge_barrel_1','hinge_barrel_2','pin_plug_1','pin_plug_2','finger_guard'),1.55,2.1,4,'고리·경첩 덮개는 건조기와 같은 금형'); part('숨은 경첩·걸쇠',m('hinge_door','hinge_fixed','hinge_pin','hinge_tap_1','door_hook'),.85,2.1,1,'건조기와 같음'); part('문 유리 그릇',m('door_bowl'),1.8,1.8,2,scrap=1.1); part('문 앞 유리',m('door_lens'),1.4,2.0,1.5,scrap=1.1); part('앞 유리 띠 2',m('band_control','drawer_front'),1.4,2.2,1.5,'건조기와 공통',1.1)
part('세제함·서랍·아래 덮개·넘침 길·기판 상자',m('drawer','guard_plate_L','guard_plate_R','heater_cover','dispenser_box','dispenser_lid','overflow_trough','hose_overflow','kick_plate','filter_cap','pcb_box','pcb_lid','pump_cover','air_trap','ui_carrier'),1.3,2.3,20,scrap=1.03)
part('벨로즈 (EPDM)',m('door_gasket'),3.0,1.8,6,scrap=1.1)
for a in [('모터 BLDC 700 W',21),('주 기판 (인버터·PFC·안전)',18.5),('조작 기판·LCD',8),('배수 펌프 BLDC + 필터',5.5),('급수 밸브 3구',3.6),('히터 + 온도 퓨즈 + NTC',4.2),('옆판 덧판·상자 빗살 (생산기술 +0.5~0.8, 간접비 포함)',.53),('문 잠금',2.4),('강화 절연 펌프·밸브·잠금, 잠금 550 N 급 (구매 01-02)',1.1),('문 고무 조임 테 2 + 끼우기 (생산기술 01-02, +1.2~1.7 간접비 포함)',1.3),('수위 센서',1.1),('물 온도 센서 + 고무, 보강대 접착 (4차 어림)',.8),('청동 부시 2, 접점 고리, 문 고무 띠 (4차 어림)',.9),('베어링 6306 x2',3.2),('축 실',1.2),('벨트',1.6),('스프링 2',1.0),('댐퍼 4 (헐거운 구간)',4.4),('급·배수 호스·내부 호스',4.8),('배선·전원선',7.0),('발 4·운송 볼트·나사 90',3.6),('물 샘 감지 0.3·가속도 센서 1.1',1.4),('다이얼·단추·고무판',1.6),('수조 고무·강 통·클립·베어링 사이 통',1.5),('포장',6.0)]: buy(*a)   # 통신 모듈은 건조기처럼 뺌
B.append(('보강 상자 590 급 강판, 덧판·빗살 금형 고침 (구매 5차: +0.1~0.25 $, 0.5만~1.0만 $)',.155,0,.75,'어림','삼'))
ASM=39 # 분 (조립 33 + 시험 6), 어림. 1차 36 에 빠졌던 나사·넘침 길 3분
mat=sum(b[1] for b in B); pr=sum(b[2] for b in B); tool=sum(b[3] for b in B)*1e4; lab=ASM/60*LAB
direct=(mat+pr+lab)*(1+SCR*.5)
VAR=direct*(1+OH)
# 해마다 나가는 돈: 금형 5년, 인증·개발 (건조기 고정비 155 $ x 14,800 대 = 229만 가운데 세탁기 몫은 새 제품이라 어림)
FIX=tool/5+40e4+25e4    # 금형 5년, 인증·개발 (마케팅 35~45), 늘어나는 간접비 (마케팅 20~30)
M=json.load(open(H+'/market_terms.json'))
PR=dict(US=949,CA=949,KR=490000,AU=699,EU=399,UK=319); Q=dict(US=2500,CA=600,KR=1000,AU=500,EU=800,UK=800)
FX=M['FX']; out={}; tot=0
for k,P in PR.items():
    d=M['M'][k]; pu=P*FX[d['cur']]; net=pu/(1+d['vat']); war=0 if k in('EU','UK','AU') else M['WAR'][k]; log=d['log']-war
    na=4.5 if k in('US','CA') else 0; fr=d['fr']*1.05   # 세탁기 상자 부피 같음, 조금 무거움
    duty=d['duty']*(VAR+fr+na)*1.1
    r=dict(소매가=pu,부가세=-(pu-net),유통몫=-net*d['mg'],판촉=-net*d['mkt'],배송설치=-log,보증=-war,해상운임=-fr,관세=-duty); r['우리 손에']=sum(r.values()); r['부품·조립']=-(VAR+na); r['고정비 전']=r['우리 손에']+r['부품·조립']; out[k]=r; tot+=r['고정비 전']*Q[k]
print('재료·구매 %.0f 가공 %.0f 조립 %.0f -> 변동 원가 %.0f $, 금형 %.0f만 $'%(mat,pr,lab,VAR,tool/1e4))
nm=dict(US='미국',CA='캐나다',KR='한국',AU='호주',EU='유럽',UK='영국'); L=['| 항목 ($/대) | '+' | '.join(nm[k] for k in PR)+' |','|---'*7+'|','| 현지 소매가 | '+' | '.join(f"{PR[k]:,} {M['M'][k]['cur']}" for k in PR)+' |']
for r in out['US']: L.append(f'| {r} | '+' | '.join(f'{out[k][r]:,.0f}' for k in PR)+' |')
L.append('| 연 대수 (가정) | '+' | '.join(f'{Q[k]:,}' for k in PR)+' |'); N=sum(Q.values()); md='\n'.join(L)
s=f'고정비 전 합 연 {tot/1e4:,.0f}만 $, 고정비 어림 연 {FIX/1e4:,.0f}만 $ -> 연 손익 {(tot-FIX)/1e4:,.0f}만 $ ({N:,}대). 본전까지 대당 {(FIX-tot)/N:,.0f} $.'
na_t=sum(out[k]['고정비 전']*Q[k] for k in('US','CA')); nq=Q['US']+Q['CA']; FNA=FIX-2e4; war=sum(M['WAR'][k]*Q[k] for k in('AU','EU','UK'))
s+=f' 북미 두 곳만 내면 {(na_t-FNA)/1e4:,.0f}만 $ ({nq:,}대, 인증비 2만 $ 빠짐). 호주·유럽·영국 보증을 우리가 내면 {-war/1e4:,.0f}만 $ 더.'
print(md);print(s)
bom='| 부품 | 재료·구매 $ | 가공 $ | 금형 만$ |\n|---|---|---|---|\n'+'\n'.join(f'| {b[0]} | {b[1]:.1f} | {b[2]:.1f} | {b[3]:.0f} |' for b in sorted(B,key=lambda b:-b[1]-b[2]))
be={k:round((-out[k]['부품·조립']-out[k]['고정비 전'] if 0 else out[k]['우리 손에']- (out[k]['관세']*-1 if 0 else 0))) for k in PR}
open(H+'/cost.md','w').write(f'# 원가·손익 5차 (모두 어림, 견적 없음)\n\n변동 원가 {VAR:.0f} $ (재료·구매 {mat:.0f}, 가공 {pr:.0f}, 조립 {lab:.0f}, 조립 불량·폐기 {SCR*50:.1f} %, 간접비 12 %), 금형 {tool/1e4:.0f}만 $. 북미는 +4.5 $ (120 V 인버터·PFC, UL·CSA 부품, 히터, 전원선, 라벨, 포장; 구매 어림 2.9~6.2 의 가운데)\n\n{md}\n\n{s}\n\n## 부품표\n{bom}\n')
json.dump(dict(VAR=VAR,tool=tool,FIX=FIX,tot=tot,N=N,out=out,price=PR,Q=Q),open(H+'/cost.json','w'),ensure_ascii=False,indent=1)
