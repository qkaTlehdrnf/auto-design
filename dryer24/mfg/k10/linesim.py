"""1년치 라인 이산 사건 시뮬레이션 (한 번, 약 3만 대). 자리마다 공정 시간 산포, 고장, 막힘/굶음, 시험 불합격 재작업.
가정: 사람 시간 산포 CV 8 % (삼각), 자리 고장 MTBF/MTTR 는 설비 종류별 추정, 시험 불합격 첫해 3 % -> 수리대 15 분 -> 시험부터 다시."""
import simpy,random,json,sys
bal=json.load(open(sys.argv[1])); BUF=int(sys.argv[2]); FAIL=float(sys.argv[3]); SPARE=int(sys.argv[4]) if len(sys.argv)>4 else 0
HARSH=len(sys.argv)>5; H=(4,2) if HARSH else (1,1)   # 최악: 고장 4배 잦고 2배 오래
random.seed(20261226); DAY=450*60; DAYS=245
st=bal['stations']; N=len(st)
cyc=[max(w['sec'] for w in q) for q in st]
els=[[e for w in q for e in w['el']] for q in st]
jig=next(i for i,e in enumerate(els) if 'M70' in e); test=next(i for i,e in enumerate(els) if 'T20' in e)
def rel(i):   # (MTBF h, MTTR min)
    if i==jig: return (40,20) if not SPARE else (40,4)      # 예비 지그가 있으면 4 분에 바꿈
    if i==test: return (60,25)
    if any(x in els[i] for x in('M31',)): return (80,15)
    return (150,8)
env=simpy.Environment(); q=[simpy.Store(env,capacity=max(1,BUF)) for _ in range(N+1)]; rep=simpy.Store(env)
done=[0]; busy=[0.]*N; down=[0.]*N; block=[0.]*N; starve=[0.]*N; rew=[0]; day=[0]*(DAYS+1); wip=[]
def src():
    k=0
    while True: yield q[0].put((k,0)); k+=1
def station(i):
    nf=random.expovariate(H[0]/(rel(i)[0]*3600)); run=0
    while True:
        t=env.now
        u=yield q[i].get(); starve[i]+=env.now-t
        s=cyc[i]*random.triangular(.88,1.25,.95)*1.0
        if 'T20' in els[i] : s=max(s,cyc[i]*.95)
        yield env.timeout(s); busy[i]+=s; run+=s
        if run>nf:
            d=random.expovariate(1/(rel(i)[1]*60*H[1])); down[i]+=d; yield env.timeout(d); run=0; nf=random.expovariate(H[0]/(rel(i)[0]*3600))
        t=env.now
        if i==test and random.random()<(FAIL if u[1]==0 else .1): rew[0]+=1; yield rep.put(u)
        elif i==N-1: done[0]+=1; day[min(DAYS,int(env.now//DAY))]+=1
        else: yield q[i+1].put(u)
        block[i]+=env.now-t
def repair():
    while True:
        u=yield rep.get(); yield env.timeout(random.triangular(8,30,12)*60); yield q[test].put((u[0],u[1]+1))
env.process(src()); [env.process(station(i)) for i in range(N)]; env.process(repair())
T=DAY*DAYS; env.run(until=T)
r=dict(vol_target=bal['vol'],buf=BUF,fail=FAIL,spare=SPARE,done=done[0],rework=rew[0],jph=round(done[0]/(T/3600),2),ideal_jph=round(3600/max(cyc),2),oee=round(done[0]*max(cyc)/T,3),
 stations=[dict(i=i+1,cyc=round(cyc[i],1),busy=round(busy[i]/T,3),down=round(down[i]/T,3),block=round(block[i]/T,3),starve=round(starve[i]/T,3)) for i in range(N)])
json.dump(r,open(f"sim_{bal['vol']}_b{BUF}_f{int(FAIL*100)}_s{SPARE}{'_harsh' if HARSH else ''}.json",'w'),indent=1); print({k:v for k,v in r.items() if k!='stations'})
