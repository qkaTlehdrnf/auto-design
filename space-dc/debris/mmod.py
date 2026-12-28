"""운석+우주쓰레기 5년 관통 확률. 쓰레기: ORDEM 3.0 방향별 플럭스(Landsat 9, 705 km 98.2도, SDC 6058 표 1). 600 km 보다 밀집한 고도라 보수적.
한계식: Christiansen NNO Whipple, Cour-Palais 단일벽. 운석: Gruen + 중력집속 + 지구차폐"""
import sys,json,numpy as np
sys.path.insert(0,'../calc'); from params import *
S=json.load(open('../calc/sizing.json')); YR=5.
A={'ram':(.553,7.77e-4,14.7),'side':(.0134,3.23e-5,7.9),'flat':(3.02e-7,1.82e-9,.5)}   # 1 mm, 3.16 mm, km/s
def Fd(d,face):   # d mm. 1 mm 아래는 같은 기울기로 외삽(상한), 3.16 mm 위는 완만하게(기울기 2.5, 1 cm 약 4e-5)
    a,b,_=A[face]; n=np.log(a/b)/np.log(3.16); return a*d**-n if d<3.16 else b*(d/3.16)**-2.5
r=(RE+100e3)/(RE+ALT); GE=1+r; SH=.5*(1+np.cos(np.arcsin(r)))
def Fm(d): 
    m=np.pi/6*(d/10)**3*1.0
    return GE*SH*3.15576e7*((2.2e3*m**.306+15)**-4.38+1.3e-9*(m+1e11*m**2+1e27*m**4)**-.36+1.3e-16*(m+1e6*m**2)**-.85)
def single(t,V,rp,th,rt=2.7,BH=95.,C=5.1):
    return 10*((t/10)/1.8/(5.24*BH**-.25*(rp/rt)**.5*(V*np.cos(th)/C)**(2/3)))**(18/19)
def whip(tb,tw,Sg,V,rp,th,sig=70.,rb=2.7):   # mm 입력 -> mm. tb, tw 는 Al 등가
    tb,tw,Sg=tb/10,tw/10,Sg/10; Vn=V*np.cos(th)
    lo=lambda v:((tw*(sig/40)**.5+tb)/(.6*np.cos(th)**(5/3)*rp**.5*v**(2/3)))**(18/19)
    hi=lambda v:3.918*tw**(2/3)*rp**(-1/3)*rb**(-1/9)*(v*np.cos(th))**(-2/3)*Sg**(1/3)*(sig/70)**(1/3)
    if Vn<=3: d=lo(V)
    elif Vn>=7: d=hi(V)
    else: f=(Vn-3)/4; c=np.cos(th); d=lo(3/c)*(1-f)+hi(7/c)*f
    return min(10*d,50*tb)   # 앞판이 입자 지름의 1/5 이상일 때만 식이 유효 -> 상한
q=np.pi/4
def item(areas,bl):   # areas: {face: m2}; bl(V,rho,theta)
    N=0; dc={}
    for f,a in areas.items():
        V=A[f][2]; dd=bl(max(V,3.),2.8,0. if f=='ram' else q); dm=bl(20.,1.,q); N+=a*YR*(Fd(dd,f)+Fm(dm)); dc[f]=(round(dd,2),round(dm,2))
    return N,dc
Lh=RD_L+3; nhp=S['loop']['n_heatpipe']; I={}
I['히트파이프 (개수)']=item({'flat':nhp*HP_L*HP_OD*2},lambda V,r,t:single(1.3,V,r,t))
I['진행 앞 모서리 파이프 4개, 맨']=item({'ram':4*HP_L*HP_OD},lambda V,r,t:single(1.3,V,r,t))
I['진행 앞 모서리 파이프 4개, 모서리 방호대']=item({'ram':4*HP_L*HP_OD},lambda V,r,t:whip(1.0,1.3+1.0,40.,V,r,t))
I['헤더관, 루프당']=item({'flat':4*Lh*.044*2,'side':4*Lh*(.048-HC)},lambda V,r,t:single(5.5,V,r,t))
nh=NPAN*4; ho=dict(flat=nh*.3*.05*2,side=nh*.3*.05*2*.5)
I['유연관 맨 1 mm (2차 설계), 루프당']=item(ho,lambda V,r,t:single(1.0*7.9/2.7*.8,V,r,t))
# r4: 접힘 간격 78 mm 에서 가능한 틈 15 mm, 접힌 부분이 진행 방향으로 50 x 100 mm 드러난다고 봄
hr=dict(ho,ram=nh*.05*.1/2)   # 절반은 앞 헤더에 가려짐
I['유연관 + 방호 (4차), 루프당']=item(hr,lambda V,r,t:whip(.8,2.4+1.2,15.,V,r,t))
I['유연관 + 방호 (3차), 루프당']=item(ho,lambda V,r,t:whip(.8,2.4,30.,V,r,t))   # Nextel/Kevlar 외피 2.2 kg/m2, 간격 30 mm, SS 1 mm
# r5: 유연관 대신 경첩축 회전 이음 (Al 몸체 4 mm, 바깥지름 60, 길이 160 mm). 랙당이 아니라 루프당 40개
nj=44; jt=dict(flat=nj*.16*.06*2,side=nj*.16*.06*2*.5,ram=nj*.16*.06*(.1+.9*4/nj))   # 헤더가 진행 방향으로 늘어서 있어 앞의 4개만 완전히 드러남, 나머지는 10%만 드러난다고 봄
I['회전 이음 맨 것, 루프당']=item(jt,lambda V,r,t:single(4.0,V,r,t))
_a,_=item({'ram':jt['ram']},lambda V,r,t:whip(.8,4.0,80.,V,r,t)); _b,_d=item(dict(flat=jt['flat'],side=jt['side'],ram=.01*jt['ram']),lambda V,r,t:single(4.0,V,r,t))
I['회전 이음 + 앞 방호판 (5차), 루프당']=(_a+_b,_d)   # 이음 100 mm 앞, 패널에 세운 0.8 mm Al 판, 이음보다 양쪽 50 mm 넓음. 비스듬히 비켜 가는 몫 1% (가정)
I['저온 회로 헤더, 루프당']=item({'flat':20*.020*2+12*.16*.04*2,'side':20*.020+12*.16*.04},lambda V,r,t:single(3.0,V,r,t))
# 몸통: 진행 앞면
bw=dict(tb=1.5*1.6/2.7*2)
for nm,Ar,tw,Sg in (('암모니아 펌프/열교환기 (앞쪽 1대)',.20,3.,250.),('히드라진 탱크 (앞쪽 1개)',.50,1.5,300.),('제논 탱크 2개',.68,4.,350.),('랙 압력용기',5.1,10.,330.),('배터리와 변환기',.6,3.,200.)):
    I[nm+', 방호 없음']=item({'ram':Ar,'side':Ar*.5},lambda V,r,t:whip(bw['tb'],tw,Sg,V,r,t))
    I[nm+', 앞면 방호판 추가']=item({'ram':Ar,'side':Ar*.5},lambda V,r,t:whip(bw['tb'],tw+3.0,Sg,V,r,t))  # 안쪽 Kevlar/Nextel 층 Al 등가 3 mm
I['몸통 바깥 면재 관통 (개수)']=item({'ram':17.5,'side':17.5},lambda V,r,t:whip(1.5*1.6/2.7,1.5*1.6/2.7,15.,V,r,t))
out={k:dict(N=float(n),P=float(1-np.exp(-n)),d_crit_mm=dc) for k,(n,dc) in I.items()}
for k,v in out.items(): print(f"{k:32s} N={v['N']:.4g} P={v['P']*100:.3g}%  한계지름(쓰레기,운석) {v['d_crit_mm']}")
# 냉각 계통 신뢰도 (r4): 펌프 0.04/년(논문 추정). 같은 모델끼리 공통 고장 10%, 다른 모델 사이 1%, 밸브와 열교환기 0.01/년은 가정(출처 없음)
Q=lambda l:1-np.exp(-l*YR)
def grp(n,lam=.04,b=.10): return 1-(1-Q(lam*b))*(1-Q(lam*(1-b))**n)   # 같은 모델 n대 병렬이 모두 고장
def cooling(hose,npump,diverse,nw,wdiv,lv=.01,bx=.01):
    lp=out['헤더관, 루프당']['N']+out[hose]['N']; pl=1-np.exp(-lp)*(1-grp(npump))*(1-Q(lv))
    nh3=pl*pl+(Q(.04*bx) if diverse else grp(1,.04*.10,1.0)); wat=(grp(nw//2)**2+Q(.04*bx)) if wdiv else grp(nw)
    return dict(P_루프하나이상=1-(1-pl)**2,P_암모니아둘다=min(1,nh3),P_물상실=wat,P_전체냉각상실=1-(1-min(1,nh3))*(1-wat))
for nm,a in {'2차':('유연관 맨 1 mm (2차 설계), 루프당',1,False,1,False),'3차':('유연관 + 방호 (3차), 루프당',2,False,2,False),'4차':('유연관 + 방호 (4차), 루프당',2,True,4,True)}.items():
    out['냉각 '+nm]=cooling(*a); print(nm,{k:round(v*100,2) for k,v in out['냉각 '+nm].items()},'%')
# 5차: 출처 없는 고장률은 범위(로그 균등)로 두고 40만 번 뽑음. 물 누설, 물-암모니아 열교환기 누설, 이음 누설, 밸브 공통 고장, 저온 회로까지 넣음
g_=np.random.default_rng(1); n_=400000; lu=lambda a,b:np.exp(g_.uniform(np.log(a),np.log(b),n_)); fd=lu(.4,4.)
def loops(N,lp,b,bx,lv,leak,bv):
    pl=1-np.exp(-N*fd)*(1-grp(2,lp,b))*(1-Q(lv*(1-bv)+leak)); return pl,1-(1-pl**2)*(1-Q(lp*bx))*(1-Q(lv*bv))
lp,b,bx,lv,bv=lu(.02,.10),lu(.05,.2),lu(.01,.10),lu(.005,.03),lu(.01,.1); leak=lu(.001,.02)
p1,hot=loops(out['헤더관, 루프당']['N']+out['회전 이음 + 앞 방호판 (5차), 루프당']['N'],lp,b,bx,lv,leak,bv)
c1,cold=loops(out['저온 회로 헤더, 루프당']['N'],lp,b,bx,lv,lu(.001,.01),bv)
wat=1-(1-grp(2,lp,b)**2)*(1-Q(lp*bx)); w=1-(1-wat)*(1-Q(lu(.001,.01)+lu(.0003,.003))); ctl=Q(lu(.0005,.005))
cl=cold*Q(lv)   # 저온 회로를 잃으면 연결 밸브로 주회로를 24 C 로 낮춰 약 절반 출력으로 계속 (밸브가 안 열리면 상실)
tot=1-(1-hot)*(1-cl)*(1-w)*(1-ctl); pc=lambda x:[float(v) for v in np.percentile(x,[5,50,95])]
ms=1-(1-tot)*(1-lu(.003,.015))*(1-lu(.02,.10))*(1-lu(.03,.10))*(1-lu(.0015,.01))   # 발사, 전개, 버스, 중요부 관통 (가정 범위)
out['냉각 5차']=dict(P_주회로_루프하나이상=pc(1-(1-p1)**2),P_주회로=pc(hot),P_저온회로상실_저출력운용=pc(cold),P_저온회로_완전상실=pc(cl),P_물=pc(w),P_제어=pc(ctl),P_전체냉각상실=pc(tot),P_임무전체실패=pc(ms))
print('5차 (5/50/95 %)',{k:[round(x*100,1) for x in v] for k,v in out['냉각 5차'].items()})
k5=[v for k,v in out.items() if '방호판 추가' in k]; out['중요부 관통 합']=1-np.exp(-sum(v['N'] for v in k5)); print('중요부 합',out['중요부 관통 합'])
# 연산 가용도: 트레이 고장 0.12/년(논문 추정), 지상 GPU 3~6%/년(분석가). 수리 없음, 5년 평균
av=lambda l:(1-np.exp(-l*5))/(l*5); out['가용도']={str(l):av(l) for l in(.03,.06,.12)}; print(out['가용도'])
json.dump(out,open('mmod.json','w'),ensure_ascii=False,indent=1,default=float)
