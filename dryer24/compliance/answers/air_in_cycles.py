# 공기 들숨 어림: 저압 쪽 구멍, 운전 중 흡입 1.013 bar 될 때까지 공기 유입(최악=끝까지), 멈추면 1.013 bar 까지 섞인 기체 배출.
import math,sys
src=open('/mnt/project-files/dryer24/perf/cmp_qa/leak1231/gas_only.py').read().split('def solve')[0]
exec(src)
P0=1.013e5; Ru=8.314; Tr=296.0; Mp=.0441
def oilw(p,T): return oil_g(max(p,1.0),T)/Mp    # mol, 단위 kg
def run(hz,c,cyc=8,Thot=80.0,Tcold=23.0):
    n_air=0.0; np=P0*(V_tot)/(Ru*Tr)+oilw(P0,Tcold)      # 다 샌 뒤 1기압
    out=[]
    for k in range(cyc):
        # 운전 평형: Pl=1.013, Ph 는 모세관=압축기 로
        lo,hi=P0*1.0001,40e5
        for _ in range(60):
            Ph=.5*(lo+hi)
            if m_comp(Ph,P0,Tr,hz,c)>m_cap(Ph,P0,Tr+15): lo=Ph
            else: hi=Ph
        # Pl 이 1기압이 되려면 필요한 총 기체 mol
        Ng=Ph*V_hi/(Ru*(Tr+15))+P0*V_lo/(Ru*Tr)
        # 프로판 기체 y: np = y*Ng + oil(y*Ph)
        a,b=0.0,1.0
        for _ in range(60):
            y=.5*(a+b); s=y*Ng+oilw(y*Ph,Thot)
            if s<np: a=y
            else: b=y
        add=max(Ng*(1-y)-n_air,0); n_air=max(n_air,Ng*(1-y)); 
        yrun=(y if add>0 or k==0 else np/(np+n_air))
        # 멈춤: 섞인 기체 배출해 1기압. 작은 걸음으로
        for _ in range(4000):
            a,b=0.0,1.0
            Vg=V_tot
            pa=n_air*Ru*Tr/Vg
            a,b=0.0,20e5
            for _ in range(40):
                pp=.5*(a+b)
                if pp*Vg/(Ru*Tr)+oilw(pp,Tcold)<np: a=pp
                else: b=pp
            if pa+pp<=P0*1.001: break
            d=min(.02,(pa+pp-P0)/P0)*P0*Vg/(Ru*Tr)
            f=pp/(pa+pp); np-=d*f; n_air-=d*(1-f)
        out.append((k+1,round(100*yrun,1),round(Ph/1e5,1),round(add*28.97,2)))
    return out
for hz in(55.7,28.2):
    print(hz); [print('  운전',r[0],'운전 중 프로판 %',r[1],'Ph',r[2],'들어온 공기 g',r[3]) for r in run(hz,.04)]
# 구멍별 공기 유입 g/h (흡입 0.5 bar, 막힌 흐름, Cd 0.7)
for d in(.02,.05,.1,.2): print('구멍 mm',d,'g/h',round(.7*.0404*101325*math.pi*(d*1e-3)**2/4/math.sqrt(293)*3.6e6,3))
