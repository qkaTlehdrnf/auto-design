"""구리 비율 0.4 판. r4 크기 비교. (A) 썰매에 제어 장치, 링 반지름을 바꿈 (B) 제어 코일을 벽에 둠. 낮음/중간/높음은 제어 장치 무게 가정."""
import numpy as np, json, math
NLEG=4.   # 주 코일 모양은 다리 4개에 같은 전류(fem.py LEGS)
V=2100.;LAM=.166;MV=5170.;M0=11130.;F0=M0*V*V/1200.;w0=V/math.sqrt(1200*LAM);a0=V*V/1200
LK2=2.83e-8          # L/kappa^2 [J/N^2] r3/force_exp, 1.88 MA
# 2D 지도(r3/force_exp): 전류가 낮으면 철이 덜 포화되어 감쇠 길이가 짧고 힘이 전류에 더 민감함
_m=json.load(open('../r3/force_exp/map2d_I.json'));_I=np.array([q['I_MA'] for q in _m if q['dx_mm']==0]);_F,_Fm,_Fp=[np.array([q['F_MN'] for q in _m if q['dx_mm']==d]) for d in(0,-20,20)]
_W=np.array([q['W_MJ'] for q in _m if q['dx_mm']==0]);_lam=.04/np.log(_Fm/_Fp);_c=np.polyfit(_I,_W,3)
def mag(F):
    """F [N] -> 전류 MA, 감쇠 길이 m, L/kappa^2"""
    f=F/1e6;I=float(np.interp(f,_F,_I)) if f>_F[0] else .6*math.sqrt(f/_F[0]);kap=float(np.interp(I+.05,_I,_F)-np.interp(I-.05,_I,_F))/.1
    return I,float(np.interp(I,_I,_lam)),float(6*_c[0]*I+2*_c[1])*1e6/(kap*1e6)**2*1e0/1e0*1e-0 if I>.6 else 3.5e-8
UF=float(__import__('os').environ.get('UF','.2'))               # 제어력 / 옆 힘. dyn_flux.py: 0.2에서 고착 채널과 미리 보상 뒤 끊기를 견딤. 더 크게 하면 정격과 끊을 때 충격이 커짐
CFX=lambda I:float(np.interp(I,(.70,.88,1.04,1.87),(8.07e-8,7.14e-8,6.46e-8,4.13e-8)))   # 자속 보존 제어 코일 계수 J/N^2, coupled.py 간격 쪽 앞면
APN=lambda I:float(np.interp(I,(.70,.88,1.04,1.87),(.504,.501,.489,.410)))          # 도선 전류 합 A/N
# 썰매(제어 장치 제외) r3 5,960 kg = 요람 1530 + 저온 상자와 링크 1461 + 도체 2063 + 나머지 906
CK=lambda I:float(np.interp(I,(.89,1.15,1.41),(1.23,1.32,1.39)))   # 운전 I/Ic 0.22(20 K, 최대 자기장)를 맞추려고 주 도체 단면을 키운 비율(bpeak.py)
FIX=dict(qa_low=500,mid=750,high=1000,qa_high=1000)   # 줄지 않는 몫: 제어기, 냉각, 배선, 받침(QA 5차)
N24=dict(qa_low=100,mid=200,high=300,qa_high=400)   # 회로 12개를 24개로 나눌 때 늘어나는 전류 단자, 감지, 스위치, 덤프, 층 사이 냉각판(어림)
def sled(F,a): f=F/F0; return .2*34*(mag(F)[0]*1e6/185e6)*(8960-1900)+1530*a/a0+1461*f+2063*(mag(F)[0]/1.88)*CK(mag(F)[0])+906
CTL=dict(qa_low=(1900,400,700),mid=(2800,1500,2500),high=(3800,2300,4500),qa_high=(8500,2700,3800))   # 인버터, 코일, 저장 (F0, w0에서)
ACREF=16e6/26.1*NLEG      # r3 제어 코일 도선 전류 합 [A]
def rating(F,R):
    I,lam,lk=mag(F);return CFX(I)*(UF*F)*(.25e9*F/F0*V/math.sqrt(R*lam)/w0)/1e6   # MVA = L/k^2 x 제어력 x 변화율
def close(R,case,k=1.):
    """k: 정격 배율. 고정점 반복, 수렴 안 하면 None"""
    a=V*V/R;M=M0
    for _ in range(500):
        F=M*a;f=F/F0;i,c,s=CTL[case];ctl=k*i*rating(F,R)/113+c*UF*F*APN(mag(F)[0])/ACREF+k*s*f*f+FIX[case]+N24[case]
        Mn=MV+sled(F,a)+ctl
        if Mn>1e5: return None
        if abs(Mn-M)<.1: break
        M=.5*M+.5*Mn
    return dict(R=R,case=case,M=M,F_MN=F/1e6,g=a/9.81,sled=sled(F,a),ctl=ctl,rating_MVA=k*rating(F,R),E_GJ=.5*M*V*V/1e9,I_MA=mag(F)[0],lam=mag(F)[1],lk=mag(F)[2],growth_ms=1e3*math.sqrt(R*mag(F)[1])/V)
def ramp(R,deg=35,Lc=100.,tube=500.):
    th=np.radians(deg);arc=(th-Lc/R)*R;s=np.linspace(0,2*Lc+arc,20001);k=np.interp(s,[0,Lc,Lc+arc,2*Lc+arc],[0,1/R,1/R,0]);a=np.cumsum(k)*s[1]
    return float(np.sum(np.sin(a))*s[1]+tube*np.sin(th)),300+2*Lc+arc+tube
def cost(R,M):
    """program/cost.py r3 식을 반지름과 힘에 맞춰 늘림. 백만 달러 (낮음, 중간, 높음)"""
    f=M*V*V/R/F0;ring=2*math.pi*R/1e3;rise,L=ramp(R);r=ring/7.54;tun=ring+L/1e3+1.;big=4.6;P=150*(114*f+36*M/M0)/150;fcc=6000*1.15/97
    rk=[b*m*1.05+p for b,m,p in zip((1.5,1.8,1.8),(1,1.7,4),(.5,1,2.5))];st=6.12e3*max(ring-big,0);rt=(st+71000,st+27.5e3*big,st+27.5e3*big)
    ds=np.array([(40*(tun+.5*big),fcc*(tun+.8*big),120*(tun+big)),[t*f*k/1e3 for t,k in zip(rt,rk)],np.array((50,140,350))*r*f,(40,100,250),np.array((25,60,150))*r,np.array((65,120,240))*r,np.array((100,251,480))*P/150,np.array((40,100,250))*L/1633,np.array((40,80,190))*f+2*np.array((50,100,250))*rating(M*V*V/R,R)/1e3,(8,20,50),(80,150,400)]).sum(0)
    cap=[float(ds[i]*(1+d)*(1+c)) for i,(d,c) in enumerate(zip((.3,.5,.8),(.2,.4,.6)))]
    return cap
def wall(R,U,M):
    """벽 코일: 썰매가 지나가는 동안 구간마다 전류를 채워야 함. 구간 정격 = 2 E' V (구간 길이와 무관)"""
    e=.5*LK2*2*(U*1e6)**2/2/8.   # J/m
    seg=2*e*V/1e6;n=2*math.pi*R/8;return dict(U_MN=U,seg_MVA=seg,n_seg=n,total_GVA=seg*n/1e3,cost_BUSD_at_20_100_perkVA=[seg*n*1e3*c/1e9 for c in(20,100)])
if __name__=='__main__':
    o=dict(onboard=[],wall=[])
    for k in(1.,):
      for case in CTL:
        for R in(1200,1400,1600,1800,2000,2200,2400,2800,3200,4000):
            d=close(R,case,k)
            if d is None: print(k,case,R,'닫히지 않음');continue
            d.update(k=k,rise=ramp(R)[0],cost=cost(R,d['M']));o['onboard'].append(d)
            print(k,case,R,'M %.1f t ctl %.1f F %.1f MN %.0f g %.0f MVA I %.2f 비용 %.2f/%.2f/%.2f B 높이 %.0f'%(d['M']/1e3,d['ctl']/1e3,d['F_MN'],d['g'],d['rating_MVA'],d['I_MA'],*[c/1e3 for c in d['cost']],d['rise']))
    print('r3 식 확인',cost(1200,11130))
    for U in(16,6,3): o['wall'].append(wall(1200,U,M0));print(o['wall'][-1])
    json.dump(o,open('size_cu40.json','w'),indent=1)
