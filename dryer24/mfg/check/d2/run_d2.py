"""D2-B 공정 시간. S = 띠·문·서랍을 공급사 묶음으로, N = 우리 작업대에서 조립. 표준 동작 추정이고 실측 아님."""
import sys,re,subprocess,os,math,json
src=open('process_base.py').read()
def rep(s,a,b): assert s.count(a)==1,(a,s.count(a)); return s.replace(a,b)
base=rep(src,'TL+16*SC+5','TL+12*SC+5')
def d2(mode,qa):
    s=base
    s=rep(s,"10+2*4+2*5+15,['M90'],'틈·단차 게이지'","10+4+5+20,['M90'],'원 틈 게이지'")           # 핀 1개, E링 1, 문 둘레 동심 맞춤
    s=rep(s,"3*SM+4,['M90']","3*SM+4+MD+2*SN+4,['M90']")                                         # 아래 여닫이 판 걸고 열림 확인
    s=rep(s,"('T30','외관 검사와 닦기','F',55,","('T30','외관 검사와 닦기','F',%d,"%(55+qa))
    old="BG+4*SM+TL+8*S5+SM+2*SC+SM+CN+MD+SM+6*SN+6*SM"
    hinge="BG+2*SM+TL+4*S5+SM+2*SC+SM+CN"                                                         # 경첩 받침 1개 M5 4, 걸쇠, 스위치
    if mode=='S': new=hinge+"+MD+4*SN+CN"                                                         # 띠 묶음 (유리·흰 판·기판·버튼·노브) 스냅 4, 커넥터 1
    else: new=hinge+"+MD+SM+6*SN+6*SM+MD+4*SN+8+BG+25+2*SM+8+MD+4*SN"                             # 기판·버튼 + 흰 판 + 띠 유리 접착(지그 25) + 노브 자리·화면창 + 서랍 앞판 스냅
    return rep(s,old,new)
bal=open('../balance.py').read()
for nm,s in dict(D1=base,D2S0=d2('S',0),D2S20=d2('S',20),D2N20=d2('N',20)).items():
    os.makedirs(nm,exist_ok=True); open(nm+'/process.py','w').write(s); open(nm+'/balance.py','w').write(bal)
    o=subprocess.run([sys.executable,'balance.py','30000','1'],cwd=nm,capture_output=True,text=True)
    if o.returncode: print(nm,o.stderr[-400:]); continue
    r=json.load(open(nm+'/bal_30000_1.json')); print(nm,'본선',r['main_sec'],r['workers'],'작업대',r['bench_sec'],r['bench_workers'],'최대',r['max_cycle'],[round(max(w['sec'] for w in q)) for q in r['stations']],round((r['main_sec']+r['bench_sec'])/60,1),r['status'])
