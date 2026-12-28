"""분리 충격: 연결면 SRS(AIAA 표) -> 거리와 이음 감쇠 -> 장비별 SRS, 서버 충격 규격의 SRS 와 의사속도 비교. Q=10"""
import json,numpy as np
from scipy.signal import lfilter
f=np.geomspace(20,10000,200); src=np.exp(np.interp(np.log(f),np.log([20,100,1000,10000]),np.log([30*20/100,30,1000,1000])))   # 100 Hz 아래는 같은 기울기로 가정
def srs(a,dt,Q=10):   # Smallwood 램프 불변 필터, 절대가속도
    o=[]
    for fn in f:
        w=2*np.pi*fn; z=1/(2*Q); wd=w*np.sqrt(1-z*z); E=np.exp(-z*w*dt); K=wd*dt; C=E*np.cos(K); Sx=E*np.sin(K); Sp=Sx/K
        y=lfilter([1-Sp,2*(Sp-C),E*E-Sp],[1,-2*C,E*E],a); o.append(np.abs(y).max())
    return np.array(o)
dt=2e-6; t=np.arange(0,.12,dt); hs=np.where(t<.01,25*np.sin(np.pi*t/.01),0); T=136*.0254/(35*9.81); tz=np.where(t<T,35.,0.)*np.minimum(1,t/.001)*np.clip((T-t)/.001,0,1)
spec={'25 g 10 ms 반파 (엣지 서버, 동작 중)':srs(hs,dt),'35 g 사다리꼴 (랙 서버, 비동작)':srs(tz,dt)}
att=lambda d,nj:min(1,(-21.87*np.log(max(d/.0254,9))+147.42)/100)*.7**nj     # 하니컴 판 시험식(거리 1.2 m 밖은 외삽), 각형 이음 1곳에 30% 감소(범위 30~60% 의 하한)
pv=lambda s:(s*9.80665/(2*np.pi*f)).max()
L={'변환기와 배터리':(1.3,1),'서버 랙 앞쪽 고리':(2.5,2),'서버 랙 뒤쪽 고리':(4.8,2),'암모니아 펌프':(5.7,2),'탱크와 휠':(6.8,2),'레이저 단말':(7.9,2)}; o={}
for n,(d,j) in L.items():
    s=src*att(d,j); r={k:float((v/s).min()) for k,v in spec.items()}; fr={k:float(f[(v/s).argmin()]) for k,v in spec.items()}; lo=f<=200
    o[n]=dict(거리_m=d,감쇠=att(d,j),최대_g=float(s.max()),의사속도_m_s=float(pv(s)),규격대비=r,취약_Hz=fr,저주파_규격대비={k:float((v[lo]/s[lo]).min()) for k,v in spec.items()}); print(n,o[n])
print('연결면 의사속도',pv(src),'규격 의사속도',{k:pv(v) for k,v in spec.items()}); R=json.load(open('../rack/rack_B_r2.json')); F=np.array(R['f']); E=np.array(R['eff']); s=src*att(2.5,2)
print('랙 고정틀 모드 합 SRSS(환산 g)',[round(float(np.sqrt(((E[:,c]*np.interp(F,f,s))**2).sum())),1) for c in range(3)]); o['랙_고정틀_SRSS_g']=[float(np.sqrt(((E[:,c]*np.interp(F,f,s))**2).sum())) for c in range(3)]; o['연결면_의사속도']=float(pv(src)); o['f']=f.tolist(); o['src']=src.tolist(); o['spec']={k:v.tolist() for k,v in spec.items()}
json.dump(o,open('shock.json','w'),ensure_ascii=False,indent=1)
