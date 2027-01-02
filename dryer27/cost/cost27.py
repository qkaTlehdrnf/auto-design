"""27인치 원가: 24인치 (구매 recalc10 rows.csv, 본 원가 530.31 $, 2027-01-01 17:1x 구매 값) 에서 바뀐 부품만 고쳐 더한다. 모든 값 어림, 견적 없음.
식: 차이 = (부품 차이 합 + 부속 차이) x 1.12 (구매 식의 간접비). 모듈 공급사 몫 차이는 x 1.12 한 번 더."""
import csv,json,os
H=os.path.dirname(os.path.abspath(__file__)); P=json.load(open(H+"/../cad/parts.json"))
R=[r for r in csv.DictReader(open("/mnt/project-files/dryer24/purchasing/recalc10/out10/rows.csv"))]
FIX={ # 이름: (더하는 $, 까닭)
 "compressor_R290":(7.0,"7 -> 10 cc"),"drum_motor":(8.0,"120 W 급 -> 220 W 급, 힘 1.7배"),"main_pcb":(3.0,"드럼 모터 IPM·버스 콘덴서·PFC 전류 키움"),
 "drum_belt":(1.2,"4PJ -> 7PJ"),"motor_swing_spring":(.5,"선 Ø6.5 -> 8"),"condenser":(12.686*.40+.7,"4열 x 256 -> 5열 x 286, 핀 1.81 -> 1.5 (알루미늄 +0.14 kg)"),"evaporator":(12.91*.42,"관 24 -> 34개, 핀 길이 256 -> 286, 이음 넷 더함 (법률 EP3617392B1 피함)"),
 "front_felt_seal":(4.316*.155,"둘레"),"rear_felt_seal":(3.43*.155,"둘레"),"door_lens":(4.815*.266,"Ø480 -> 540"),"ring_sleeve_x4":(.35,"강 통 넷 + M5x8 넷"),"door_gasket":(.1,"둘레"),"harness_drive":(.6,"길이"),"harness_ui":(.2,"길이"),"harness_sensor":(.1,"길이"),
 "capillary_tube":(.05,"Ø1.5"),"lint_filter":(.12,"폭 +30"),"main_pcb_fuse":(0,"")}
rows=[]; 
for r in R:
    n,c=r["name"],float(r["unit_new"] or 0)
    if n in FIX: d,w=FIX[n]
    elif n in P and r["cls"] in("sheet","inject","pipe","diecast") and P[n].get("vol24") and P[n]["how"]!="그대로 옮김":
        k=P[n]["vol_cm3"]/P[n]["vol24"]; k=min(max(k,.9),1.7); d=c*(k**.85-1); w=f"부피 {k:.2f}배"
    else: continue
    if abs(d)>=.005: rows.append(dict(name=n,module=r["module"],c24=c,d=round(d,2),why=w))
EX=[("물통 넘침 길·물받이 1.2~1.6 의 가운데 (생산기술 어림 01-02)",1.4),("문 경첩 Ø10 묶음 2.9~3.5 의 가운데 + 상자 나사 0.06 + 사발 강 통 0.25 (생산기술 어림)",3.5),("문 강판 테 2.8~4.3 의 가운데 (생산기술·구매 01-01 22:5x)",3.55),("펠트 예압 둘레",4.1*.155),("검은 유리 띠·문 (폭 +86, 문 +30)",16*.10),("포장",5.4*.35+2.2*.3),("조립·시험 (부품 수 같음, 무게 때문에 두 사람 일 +2분)",.95),("덕트 단열",1.2*.3),("냉매 +5 g",.05),("역률 보정 부품·방열판 (전장 +3.4 가운데 주 기판 3.0 을 뺀 몫)",.4),("모터 앞 베어링 6201 -> 6204",.5),("큰 상자 포장 더함 (구매 +1.5~2.5 의 가운데)",2.0),("문 유리·문 테 (구매 +1.3~2.5 의 가운데에서 이미 센 유리 0.6 뺌)",1.3),("앞 가림 띠 drawer_skin",.2),("송풍 모터 100 -> 150 W 급 (전장·구매; 하우징 재료 +0.3 은 부피 비로 이미 rows 에 있음)",1.6),("옛 어림 '10 kg 증분' 은 24인치에 이미 들어 있어 더하지 않음",0)]
BASE=530.31
TOOLS={'물통 넘침 길·물받이 27인치 몫: 앞판 말기 덧형, 실리콘 토막 틀 (0.6만~0.9만, 생산기술)':7500,'문 강판 테 금형·지그 11만~14만의 가운데 (생산기술·구매)':125000,'앞판 경첩 오목 (1만~1.5만) + 경첩 지그 3만의 셋째 몫':22500,'드럼·문·앞면·덕트·모듈 하우징·린트·발포 포장':950000,'송풍 하우징: 24인치 금형에 목·깊이 갈아 끼우기 (생산기술 2.5만~3.5만; 못 정하면 4.5만~6만)':30000,'옆판·뒤판·바닥판·칸막이 (처음 표에서 빠졌음, 생산기술 어림)':210000}   # 어림
NEWTOOL=sum(TOOLS.values())
mod=sum(r["d"] for r in rows if r["module"]=="M3"); oth=sum(r["d"] for r in rows if r["module"]!="M3"); ex=sum(v for _,v in EX)
d=(mod*1.12+oth+ex)*1.12; VOL=5*4000
out=dict(base24=BASE,parts_M3=round(mod,2),parts_other=round(oth,2),extras=round(ex,2),delta=round(d,1),tool_per_unit=round(NEWTOOL/VOL,1),tool=NEWTOOL,vol5=VOL,total27=round(BASE+d,1),total27_with_tool=round(BASE+d+NEWTOOL/VOL,1))
same=[n for n,v in P.items() if v["how"]=="그대로 옮김"]; cst={r["name"]:float(r["unit_new"] or 0) for r in R}
ch={r["name"] for r in rows}; cad=sum(v for n,v in cst.items() if n in P); out["common_parts"]=len([n for n in P if n not in ch and P[n]["how"]=="그대로 옮김"]); out["common_cost_pct"]=round(100*sum(v for n,v in cst.items() if n in P and n not in ch and P[n]["how"]=="그대로 옮김")/cad)
if __name__=="__main__":
    json.dump(dict(out=out,rows=rows,extras=EX),open(H+"/cost27.json","w"),ensure_ascii=False,indent=1); print(out)
    for r in sorted(rows,key=lambda r:-r["d"])[:25]: print(r["name"],r["c24"],"+",r["d"],r["why"])
