"""27인치 세탁기 W27 세탁 때 모터 전기 (전장, 2027-01-02). 손 계산, 측정 없음. python3 wash_power.py
빨래를 들어 올리는 일 + 마찰 -> 벨트 -> 모터 (동손·철손) -> 구동 칩 -> 교류 쪽. 가정은 모두 아래 한 곳."""
import math, json
g=9.81; R=.287; VOL=139.7; RATIO=11.30; RPM=45; W=RPM*2*math.pi/60
def centroid(phi):              # 원통에 phi 만큼 찬 빨래의 무게 중심이 축에서 떨어진 거리 (원의 활꼴)
    lo,hi=0,math.pi
    for _ in range(60):
        t=(lo+hi)/2; lo,hi=(t,hi) if (t-math.sin(t)*math.cos(t))/math.pi<phi else (lo,t)
    return 2/3*R*math.sin(t)**3/(t-math.sin(t)*math.cos(t))
def torque(m,dens=.25,wet=2.2,share=.55,ang=40,fr=3.0):   # dens 젖어 눌린 빨래 kg마른/L, share 물에 안 뜨고 드럼이 지는 몫, ang 끌려 올라간 각, fr 실·베어링 N.m
    phi=min(m/dens/VOL,.95); return m*(1+wet)*share*g*centroid(phi)*math.sin(math.radians(ang))+fr
def elec(T,stack=80,mag='페라이트',copper=1.0,ratio=RATIO,sw_khz=16,pfc=True,vce=(.9,.055),aux=4.0):
    Tm=T/ratio/.95; wm=W*ratio
    Ke=420/(1300*ratio*2*math.pi/60)                     # 선간 꼭지 420 V 상한에서 정해짐 -> 토크 상수는 자석을 바꿔도 못 올림
    Ipk=Tm/(math.sqrt(3)/2*Ke); Irms=Ipk/math.sqrt(2)
    B={'페라이트':.42,'네오디뮴':.75}[mag]; r=.033; L=stack/1000
    Arms=Tm/(2*math.pi*r*r*L)/(B/math.sqrt(2)*.95)        # 전기 장하 A/m
    Acu=2*math.pi*r*.020*.5*.4*1.3*copper; J=Arms*2*math.pi*r/Acu
    Pcu=2.2e-8*J**2*Acu*(L+.04)                            # 감은 선 80 °C 안팎, 코일 끝 40 mm
    Pfe=3*stack/80*(B/.42)**1.5
    a=2/math.pi*Ipk; Pcon=3*(a*vce[0]+Ipk**2/2*vce[1]); Psw=3*sw_khz*1e3*.35e-3*(Ipk/10)/math.pi*1.0   # 켜고 끄는 손실 0.35 mJ/10 A (310 V)
    Pm=T*W/.95; Pdc=Pm+Pcu+Pfe+Pcon+Psw+aux
    Pac=Pdc*1.015+(5 if pfc else 0)
    return dict(T=round(T,1),Tm=round(Tm,2),Irms=round(Irms,1),기계=round(Pm),동손=round(Pcu),철손=round(Pfe),구동=round(Pcon+Psw),교류=round(Pac))
if __name__=='__main__':
    out={}
    print('들어 올리는 토크 (드럼 N.m): 가운데 / 나쁜 쪽 / 좋은 쪽')
    for m in (5,8,12.5,25): print(m,[round(torque(m,**k),1) for k in ({},dict(share=.7,wet=2.5),dict(share=.45,ang=35))])
    C={'지금':{},'세탁 때 스위칭 16 -> 6 kHz':dict(sw_khz=6),'세탁 때 PFC 쉼':dict(pfc=False),'둘 다 (펌웨어만)':dict(sw_khz=6,pfc=False),
       '+ 적층 80 -> 100':dict(sw_khz=6,pfc=False,stack=100),'+ 적층 100, 구리 +20 %':dict(sw_khz=6,pfc=False,stack=100,copper=1.2),'+ 네오디뮴 (적층 80)':dict(sw_khz=6,pfc=False,mag='네오디뮴'),
       '+ MOSFET 구동 (0.1 ohm)':dict(sw_khz=6,pfc=False,vce=(0,.1)),'+ 적층 100·구리 +20 %·MOSFET':dict(sw_khz=6,pfc=False,stack=100,copper=1.2,vce=(0,.1))}
    for nm,tk in (('가운데',{}),('나쁜 쪽',dict(share=.7,wet=2.5)),('좋은 쪽',dict(share=.45,ang=35))):
        print('==',nm)
        for c,k in C.items():
            h=elec(torque(12.5,**tk),**k); f=elec(torque(25,**tk),**k); rot=.6*147/60
            r=(f['교류']*rot/25+2*h['교류']*rot/12.5)/3; eq=r*3/(rot*(1/25+2/12.5))
            out[nm+'|'+c]=dict(반짐=h,가득=f,R몫=round(r,1)); print(f"{c:30s} 반 짐 {h['교류']} W (기계 {h['기계']} 동 {h['동손']} 철 {h['철손']} 구동 {h['구동']}, {h['Irms']} A) 가득 {f['교류']} W | R 몫 {r:.1f} = 고른 {eq:.0f} W")
    json.dump(out,open('wash_power.json','w'),ensure_ascii=False,indent=1)
