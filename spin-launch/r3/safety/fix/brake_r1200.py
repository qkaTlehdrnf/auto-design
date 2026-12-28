"""r3 비상 제동 다시 계산: R 1200 m, 10.8 t. r2 brake.py와 같은 식."""
import numpy as np,json
R=1200.;V=2100.;M=11130.;MS=5960.;G=9.80665;MU0=4e-7*np.pi
def brake(P,Fcap,strips=0.,lsm=True,rail=54e3*1.08/1.0,amax=3*G,dt=.05,vend=30):
    v=V;s=t=0.;Es=0;mx=0;vc=2*1.7e-6/(MU0*.003);hist={}
    while v>vend and t<3000:
        fr=rail*(v/V)**1.5;fs=strips*(v/V)**3.5*2/(v/vc+vc/v)
        fl=min(P/v,Fcap,max(amax*M-fr-fs,0)) if lsm else 0.
        a=(fr+fs+fl)/M;mx=max(mx,a);Es+=fs*v*dt;v-=a*dt;s+=v*dt;t+=dt
        for q in (1000,300):
            if v<q and q not in hist: hist[q]=round(t)
    return dict(t=round(t),laps=round(s/(2*np.pi*R),1),v=round(v,1),amax_g=round(mx/G,2),Es_GJ=round(Es/1e9,1),t_at=hist)
m=2*.3*.003*4430;o={'ring':{},'M_kg':M}
for n,(P,F,st,l) in {'모터 150MW':(150e6,240e3,0,True),'모터 절반':(75e6,120e3,0,True),'모터+띠':(150e6,240e3,143e3,True),'모터절반+띠':(75e6,120e3,143e3,True),'정전 띠만':(0,0,143e3,False),'띠만 1/3':(0,0,143e3/3,False),'띠만 x3':(0,0,143e3*3,False),'띠 없음':(0,0,0,False)}.items():
    o['ring'][n]=b=brake(P,F,st,l);b['dT_K']=round(b['Es_GJ']*1e9/(2*np.pi*R)/m/560);print(n,b)
L=2*np.pi*R;print('띠 질량 t',2*L*.3*.003*4.43, 'E GJ',.5*M*V*V/1e9,.5*MS*V*V/1e9,'강철 200K t',.5*M*V*V/(500*200)/1e3)
for a in (500,250):
    print(a,'g 정지',round(V*V/2/a/G),'m 힘',round(MS*a*G/1e6,1),'MN; 450 m 끝',round(np.sqrt(max(V*V-2*a*G*450,0))),'1000 m 끝',round(np.sqrt(max(V*V-2*a*G*1000,0))),'선에서 벗어남', [round(x*x/2/R,1) for x in (50,100,150)],'발사체 8 m 앞섬',round(V*np.sqrt(16/(a*G))),'m')
MV=5170;print('3g hold kN',MV*3*G/1e3,'motor accel max',240e3/M/G)
