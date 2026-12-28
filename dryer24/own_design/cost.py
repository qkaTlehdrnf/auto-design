"""직접 만들기 / 도면만 우리 것(위탁 제작) / 사 오기 대당 값. USD. 모두 어림, 견적 아님. 물량 N대/년 x 5년"""
import json
YR=5
# 재료: 질량은 cad/masses.json, motor_comp_L40.json
m=json.load(open('cad/masses.json'))['parts']; mt=json.load(open('out/motor_comp_L40.json')); kg=lambda *k:sum(m[x]['kg'] for x in k)
mat={'주철 부품 (소재 1.6배)':kg('cylinder','main_bearing','sub_bearing')*1.6*1.7,'편심축·롤러·베인 소재':kg('shaft')*1.8*2.2+kg('roller')*2.5*3.5+.9,
 '몸통·발·어큐뮬레이터 강판':kg('shell_tube','shell_top','shell_bottom','foot')*1.25*.85+1.4,'규소강판 (고철 뺌)':.096**2*.040*7650*1.15-(.096**2*.040*7650-mt['mfe']-mt['mrot'])*.3,
 '구리선':mt['mcu']*13.5+.5,'네오디뮴 자석 (kg당 75)':mt['mmag']*75,'단자·밸브·볼트·관·기름·절연 틀·포장':.9+.4+.25+.4+1.0+.8+.6+.25}
Mat=sum(mat.values()); lab=24/60*28; en=3.5
EQ={'실린더 보링·호닝·양면 연삭':.75,'베어링 선삭·호닝':.39,'편심축 선삭·연삭':.55,'롤러·베인 연삭':.50,'치수 선별 측정실':.20,'철심 금형 (타발은 외주)':.15,'권선기':.20,'자석 삽입·착자':.12,'세척·건조':.25,'용접·열박음':.30,'헬륨 누설·진공 건조·내전압·시운전':.55,'칼로리미터·수명 시험실':.50,'설치·방':.40}
NRE={'설계 인력 6명 2.5년':1.35,'시제품':.30,'수명·신뢰성 시험':.25,'안전 인정 (IEC·UL 60335-2-34)':.15}
E,Nr=sum(EQ.values())*1e6,sum(NRE.values())*1e6
fix=.04*E+3*90e3                    # 해마다: 설비 유지 4 %, 공정·품질 기술자 3명
var=(Mat+lab+en)*1.04               # 불량 4 %
own=lambda N,k=1.:var+k*((E+Nr)/YR+fix)/N
con=lambda N:(Mat*.92+9+3)*1.15+(1.2e6+.25e6+.15e6)/YR/N     # 도면만 우리 것: 압축기 회사 설비로 제작, 마진 15 %
buy=lambda N:60.
o=dict(재료=mat,재료합=Mat,노무=lab,소모=en,변동=var,설비=E,개발=Nr,해마다=fix,표={N:dict(직접=own(N),직접_투자절반=own(N,.5),도면만=con(N)) for N in(7600,9000,10000,30000,100000,200000)})
o['본전 물량 (60 $ 기준)']=((E+Nr)/YR+fix)/(60-var); o['도면만 본전 물량']=1.6e6/YR/(60-(Mat*.92+12)*1.15)
# 드럼 모터: 구리 L45 대 알루미늄 L65
def drum(f,al):
    q=json.load(open(f'out/motor_{f}.json')); g=.092**2*q['L']/1e3*7650; return dict(철심=g*1.15-(g-q['mfe']-q['mrot'])*.3,권선=q['mcu']*(5.5 if al else 13.5)+(.35 if al else .15),자석=q['mmag']*6,길이_하우징=.012*q['L'],eff=q['eff'])
a,b=drum('drum_L45',0),drum('drum_Al_L65',1); o['드럼 구리']=a; o['드럼 알루미늄']=b; o['드럼 차이']=sum(v for k,v in b.items() if k!='eff')-sum(v for k,v in a.items() if k!='eff')
MS=lambda d:sum(v for k,v in d.items() if k!='eff')+4.8     # 베어링 2, 축, 커버, 커넥터, 온도 퓨즈
o['드럼 모터 우리 도면 위탁 (금형 10만+개발 15만)']={N:(MS(b)+2.8)*1.15+25e4/YR/N for N in(9000,30000)}; o['드럼 사 오는 값']=20.5
json.dump(o,open('out/cost.json','w'),ensure_ascii=False,indent=1); print(json.dumps(o,ensure_ascii=False,indent=0))
