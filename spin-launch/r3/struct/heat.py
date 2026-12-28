"""저온-상온 링크: 열 유입, 수축, 핀, 압축 받침, 제동 띠, 진동, 요람 전체를 차게 하는 안과 비교.
열전도율 식: NIST trc.nist.gov (G-10 CR, Ti-6Al-4V). 유리섬유 고리는 G-10 warp의 1.3배로 가정(섬유 함량 차이)."""
import numpy as np,json
def k(c,T): L=np.log10(T); return 10**sum(a*L**i for i,a in enumerate(c))
C=dict(G10_warp=[-2.64827,8.80228,-24.8998,41.1625,-39.8754,23.1778,-7.95635,1.48806,-.11701],G10_norm=[-4.1236,13.788,-26.068,26.272,-14.663,4.4954,-.6905,.0397],Ti64=[-5107.8774,19240.422,-30789.064,27134.756,-14226.379,4438.2154,-763.07767,55.796592])
T=np.linspace(20,300,2801); I={n:float(np.trapezoid(k(c,T),T)) for n,c in C.items()}
Lk=.120; Ac,As=2*10*50,2*5*30; nc,ns=40+12,240+12; At=(nc*Ac+ns*As)*1e-6; F=29.75e6; o=dict(kint_20_300K_W_m=I,links=dict(centre=nc,side=ns,total=nc+ns,area_m2=At,mean_MPa=F/At/1e6))
o['heat_W']=dict(GFRP=1.3*I['G10_warp']*At/Lk,Ti_same_load=I['Ti64']*F/(585e6/1.5)/Lk,note='Ti는 허용 390 MPa로 단면을 다시 잡은 값')
def brake(m,g=500,s=400e6): f=m*g*9.807; return f,f/np.cos(np.pi/4)/s
mw=1582+63+110; f,A=brake(mw); Ab=16*2*14*75e-6; o['brake_500g']=dict(warm_kg=mw,F_MN=f/1e6,need_m2=A,have_m2=Ab,MPa=f/np.cos(np.pi/4)/Ab/1e6,note='한 방향으로 16개가 일함. 반대 방향 16개를 더해 열은 2배로 셈',heat_W=1.3*I['G10_warp']*2*Ab/.226)
Ncold=3400.; b=176*900e-6; o['bumper']=dict(area_m2=b,cold_kg=Ncold,F_450g_MN=Ncold*4410/1e6,MPa=Ncold*4410/b/1e6,MPa_dyn2=2*Ncold*4410/b/1e6,euler_MPa=float(np.pi**2*18000/(199/8.66)**2),strength_MPa=420,heat_W_if_all_touch=I['G10_norm']*b/.199)
W=o['heat_W']['GFRP']+o['brake_500g']['heat_W']; cp=lambda T:np.interp(T,[20,25,30],[7.7,16,27]); t=np.linspace(20,30,101); H=float(np.trapezoid(cp(t),t)*2063/1e3)
o['ten_min']=dict(total_W=W,kJ=W*.6,enthalpy_20_30K_kJ=H,rise_share=W*.6/H,note='정상 상태 열류라 실제 10분보다 큰 쪽. 비열은 구리값',electric_kW_at_20K_COP1pct=W/1e3*100)
P=10.; fl=P*np.sqrt(.028/(2*np.pi*8.314*300)); o['cold_cradle_option']=dict(N2_kg_m2s=fl,frost_kW=fl*.45e6*30/1e3,pad_kW=I['G10_norm']*8.3/.02/1e3,why_not='공기가 얼어붙고(10 Pa) 발사체 받침으로 약 46 kW가 샌다')
o['contraction_mm']=dict(end_Y=4000*1.71e-3,z694=694*1.71e-3,swivel_deg=float(np.degrees(np.arctan(6.84/120))),extra_len_mm=float(np.hypot(6.84,120)-120),strain=float((np.hypot(6.84,120)-120)/120),note='끝에서 6.84 mm 어긋나면 링크가 0.19 mm 늘어남 = 81 MPa. 상온 조립 때 미리 반대로 기울여 없앤다')
d=o['links']['mean_MPa']/50e3*120+.35; mu=3.4*6.9/10.3*1e3; fz=np.sqrt(F/(d/1e3)/mu)/2/np.pi; o['dyn']=dict(stretch_mm=d,f_Hz=fz)
o['stretch_diff_mm']='단면이 다른 링크 사이 늘어남 차이는 FEA에 포함'
print(json.dumps(o,indent=1,ensure_ascii=False)); json.dump(o,open('/mnt/project-files/spin-launch/r3/struct/heat.json','w'),indent=1,ensure_ascii=False)
