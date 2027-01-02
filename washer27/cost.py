"""27인치 세탁기 W27 원가와 시장별 손익 (2027-01-01, 모두 어림, 견적 없음). 재료 단가·가공 배수·시장 조건은 24인치 세탁기 cost.py 와 market_terms.json (건조기 구매 모델) 그대로.
손익은 24인치 세탁기·건조기를 이미 만든다는 전제에서 더 드는 돈만 (27인치 건조기 손익과 같은 셈법)."""
import json
J=json.load(open('cad/parts.json')); M=json.load(open('market_terms.json')); m=lambda *n:sum(J[k]['m'] for k in n); B=[]
def part(n,mass,rate,proc,tool,memo='',scrap=1.25): B.append((n,mass*rate*scrap,proc*1.6,tool*1.6,memo))
def buy(n,usd,memo='어림'): B.append((n,usd*1.07,0,0,memo))
part('드럼 통·앞뒤 판 (STS430)',m('drum_shell','drum_front','drum_back'),1.55,2.9,38,scrap=1.35)
part('스파이더 (ADC12, 도장)',m('spider'),2.9,1.8,8); part('축 (SCM440)',m('shaft'),1.3,2.3,1.5,scrap=1.5); part('풀리',m('pulley'),2.9,.8,0,'24인치와 공통')
part('수조 앞·뒤 (PP-GF30)',m('tub_front','tub_rear'),1.65,3.6,38,'인서트 성형, 금형은 생산기술 24인치 어림 45~55만 x 1.15',1.03); part('베어링통 (ADC12)',m('bearing_housing'),2.9,1.8,6)
part('콘크리트 추 3',m('cw_front_L','cw_front_R','cw_top'),.16,1.5,3,scrap=1.03)
part('옆판 2 (PCM)',m('side_panel_L','side_panel_R'),1.12,1.3,10); part('앞판',m('front_panel'),1.12,1.5,13,scrap=1.5); part('윗판',m('top_panel'),1.12,.8,7)
part('바닥판·뒤판·가로대·옆대·받침',m('front_strip','base_pan','rear_panel','rail_front','rail_front_end','rail_rear','pcb_shelf','pump_hatch','spring_rail_L','spring_rail_R','hinge_tap'),.85,3.2,29)
part('문 (ABS 테 2, 걸쇠)',m('door_ring','door_trim','door_hook'),1.55,1.6,13); B.append(('문 강판 테 1.6 + 레이저 용접·전착',1.9,2.0,5,'생산기술 2.8~4.3 $ 의 가운데; 금형은 27인치 건조기와 나눔 (어림 절반)')); B.append(('유리 누름 테 강판 1.5 + 유리 받침 + ㄷ 채널 + 강 통 6',2.6,2.9,3.7,'생산기술: 레이저 + 접는 금형 하나 4.2 $, 강 통 0.25; 채널 0.9 는 제 어림'));  part('문 유리 그릇',m('door_bowl'),1.8,2.0,2.5,scrap=1.1); part('문 앞 유리',m('door_lens'),1.4,2.1,1.5,scrap=1.1); part('앞 유리 띠 2',m('band_control','drawer_front'),1.4,2.2,1,'27인치 건조기와 공통',1.1)
part('세제함·서랍·덮개',m('kick_latch_1','kick_latch_2','heater_cover','finger_guard','drawer','dispenser_box','dispenser_lid','overflow_trough','hose_overflow','kick_flap','knob','knob_seat','ui_carrier','pcb_lid','door_lock_roof'),1.2,1.7,12,'서랍통은 24인치와 공통 꼴',1.03)
buy('경첩 묶음 Ø10 (형강 팔·핀·부시·접점·강 통)',3.35,'구매: 건조기와 같은 묶음 3.0~3.7, 지그는 건조기와 나눔')
buy('펌프 고무 꽂이 둘·띠 집게 넷',.3)
buy('문 고무 고리 둘·물 빠짐 호스·죔쇠',1.3); part('벨로즈·이음 고무 (EPDM)',m('door_gasket','tub_gasket'),3.0,2.0,7,scrap=1.1)
for a in [('모터 BLDC (적층 80)',26),('주 기판 (인버터·PFC·안전, 히터 릴레이 확인)',19.55),('조작 기판·LCD',6.5,'통신 없음'),('배수 펌프 + 거름망 (강화 절연)',6.0),('문 유리 고무 띠',.45),('급수 밸브 온·냉 (강화 절연)',3.95),('히터 + 온도 퓨즈',4.4),('물 온도 센서 (히터와 따로)',.3),('문 잠금 (550 N, 강화 절연)',3.1),('수위 센서',1.1),('베어링 6308·6307',5.6),('축 실 48x95',1.4),('벨트 6PJE 1350',1.8),('스프링 4',2.0),('댐퍼 4 (헐거운 구간)',4.6),('호스',5.2),('배선·전원선',7.4),('발·운송 볼트·나사 139·너트',4.5),('물 샘 감지 + 수조 진동 센서',1.9),('포장',8.0)]: buy(*a)
ASM=38.75+2.75;      # r18: 그린 나사 마흔하나 몫 (생산기술 2.5~3분; 일부는 앞 값에 이미 들었을 수 있어 나쁜 쪽)
mat=sum(b[1] for b in B); pr=sum(b[2] for b in B); tool=sum(b[3] for b in B)*1e4; lab=ASM/60*28
VAR=(mat+pr+lab)*(1+.03*.5)*1.12; FIX=tool/5+5e4   # 금형 5년 + 인증·시험 연 5만
PR=dict(US=899,CA=949,KR=740000,AU=1299); Q=dict(US=1500,CA=200,KR=800,AU=250); BOX=1.45; NM=dict(US='미국',CA='캐나다',KR='한국',AU='호주'); SP=dict(US='120 V, 히터 1,100 W',CA='미국과 같음',KR='220 V, 히터 2,000 W',AU='230 V, 히터 2,000 W')
# 금형 줄이기 (만 $): 판금 다섯은 레이저+절곡으로 시작 (생산기술 24인치 셈: 대당 +4.4 -> 큰 판이라 +6), 치구 12만; 세제함 통은 24인치 것 그대로 (아래 덮개 금형 6만만); 드럼 통은 편 판 타공 레이저, 앞뒤 판만 프레스 (61 -> 45)
LESS=(10+15+7+26)*1.6-12+(12*1.6-6)+(38*1.6-45)
WARX=dict(US=33.8,CA=30.6,KR=28.6,AU=43.7)
def row(k,P=None,cut=0):
    d=M['M'][k]; pu=(P or PR[k])*M['FX'][d['cur']]; net=pu/(1+d['vat']); na=6 if k in('US','CA') else 0; fr=d['fr']*BOX; V=VAR-cut
    r=dict(소매가=pu,부가세=-(pu-net),유통몫=-net*d['mg'],판촉=-net*d['mkt'],배송설치=-d['log'],보증=-WARX[k],해상운임=-fr,관세=-d['duty']*(V+na+fr)*1.1)
    r['우리 손에']=sum(r.values()); r['부품·조립']=-(V+na); r['한 대 남는 돈']=r['우리 손에']+r['부품·조립']; return r
if __name__=='__main__':
    R={k:row(k) for k in PR}; md=['| 항목 ($/대) | '+' | '.join(NM[k] for k in PR)+' |','|---'*5+'|','| 사양 차이 | '+' | '.join(SP[k] for k in PR)+' |','| 현지 소매가 | '+' | '.join(f"{PR[k]:,} {M['M'][k]['cur']}" for k in PR)+' |']
    md+=[f'| {x} | '+' | '.join(f'{R[k][x]:,.0f}' for k in PR)+' |' for x in R['US']]; md.append('| 연 대수 (가정) | '+' | '.join(f'{Q[k]:,}' for k in PR)+' |')
    def tot(P={},q=Q,cut=0): return sum(row(k,P.get(k),cut)['한 대 남는 돈']*q[k] for k in q)-FIX
    L27={**M}
    def tot2(P={},q=Q,more=6.0,less=LESS): return sum((row(k,P.get(k))['한 대 남는 돈']-more*1.14)*q[k] for k in q)-(FIX-less*1e4/5)
    SC=[('네 시장',{},Q),('미국 뺌',{},{k:Q[k] for k in('CA','KR','AU')}),('네 시장, 미국 949 $·캐나다 1,299 CAD (옛 값)',dict(US=949,CA=1299),Q),('네 시장, 대수 3배',{},{k:3*v for k,v in Q.items()})]; t=['| 가정 | 대수 | 연 손익 (만 $) | 본전까지 대당 $ |','|---|---|---|---|']
    for n,P,q in SC:
        v=tot(P,q); N=sum(q.values()); t.append(f'| {n} | {N:,} | {v/1e4:.0f} | {max(0,-v/N):.0f} |')
    for n,P,q in SC: v=tot2(P,q); N=sum(q.values()); t.append(f'| {n}, 금형 줄임 | {N:,} | {v/1e4:.0f} | {max(0,-v/N):.0f} |')
    bom=['| 부품 | 재료·구매 $ | 가공 $ | 금형 만 $ | 메모 |','|---|---|---|---|---|']+[f'| {b[0]} | {b[1]:.1f} | {b[2]:.1f} | {b[3]:.0f} | {b[4]} |' for b in sorted(B,key=lambda b:-b[1]-b[2])]
    s=f'변동 원가 {VAR:.0f} $ (재료·구매 {mat:.0f}, 가공 {pr:.0f}, 조립 {lab:.0f}, 간접비 12 %), 새 금형 {tool/1e4:.0f}만 $, 더 드는 고정비 연 {FIX/1e4:.0f}만 $'
    print(s); print('\n'.join(md+['']+t)); open('cost.md','w').write('# 27인치 세탁기 원가와 손익 (모두 어림, 견적 없음)\n\n'+s+'\n\n'+'\n'.join(md)+'\n\n'+'\n'.join(t)+'\n\n값은 마케팅 판정 (marketing_review_2027-01-02.md) 의 겨룰 값, 대수는 설계 가정. 24인치를 이미 만든다는 전제에서 더해지는 몫만.\n\n## 부품표\n'+'\n'.join(bom)+'\n')
    json.dump(dict(VAR=VAR,tool=tool,FIX=FIX,rows=R,price=PR,Q=Q),open('cost.json','w'),ensure_ascii=False,indent=1)
