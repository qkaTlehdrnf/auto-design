"""eco.py 의 식을 시판품 공개 라벨에 맞춰 봄: 같은 짐·온도·시간을 넣고 에너지·물을 견줌.
값: EU 2019/2014 제품 정보지 (EPREL·제조사). 온도는 '옷감 안 최고 온도' (5분), 짐 = 전부/반/4분의 1."""
import eco,json,os
# 이름, 용량 kg, 온도 셋, 시간 분 셋, kWh, L, EEI, Iw, IR
P=[('Bosch WGG254',10,(35,28,23),(230,175,150),.511,50,51.7,1.035,5.0),
('Haier HWB410AMC',10,(37,30,24),(239,180,180),.513,51,51.9,1.04,4.9),
('Samsung WW90T534 (9 kg)',9,(31,27,21),(228,174,156),.494,50,51.9,1.031,5.0),
('Hisense WF5S1045 (10.5 kg)',10.5,(41,28,24),(239,180,160),.520,41,51.7,1.031,5.0),
('LG F4WR711 (11 kg)',11,(36,29,25),(240,180,159),.476,54,46.7,1.031,5.0),
('LG F4Y513 (13 kg)',13,(31,27,24),(240,180,142),.444,58,41.5,1.031,5.0),
('Hisense WF5I1045 (10.5 kg)',10.5,(27,25,22),(239,180,178),.314,41,31.2,1.031,5.0)]
def W(c): a=-0.0391*c+0.6918; b=-0.0109*c+0.3582; return a,b,1-a-b
def SCE(c): return -0.0025*c*c+0.0846*c+0.392
def pred(c,Ts,tt,s,nd=2,ns=1):
    w=W(c); T=[(c*f,t,m-70,d,50,nd,ns,11-i,m) for i,(f,t,m,d) in enumerate(zip((1,.5,.25),Ts,tt,(.6,.55,.5)))]
    R,_=eco.run(T,s); return sum(a*r['합'] for a,r in zip(w,R)),sum(a*r['물_L'] for a,r in zip(w,R))
if __name__=='__main__':
    out=[]
    for n,c,Ts,tt,E,L,eei,iw,ir in P:
        r=[pred(c,Ts,tt,s) for s in eco.S.values()]; r3=pred(c,Ts,tt,list(eco.S.values())[1],3,0)
        out.append(dict(제품=n,온도=Ts,라벨_kWh=E,라벨_L=L,EEI=eei,셈_kWh=[round(x[0],3) for x in r],셈_L=[round(x[1],1) for x in r],비=[round(x[0]/E,2) for x in r]))
        print(f'{n:28s} {Ts} 라벨 {E} kWh {L} L EEI {eei} (식으로 {100*E/SCE(c):.1f}) | 셈 좋은/안전/나쁜',*[f'{x[0]:.3f}({x[0]/E:.2f})' for x in r],'| 물',*[f'{x[1]:.0f}' for x in r],'담금3',round(r3[1]))
    json.dump(out,open(os.path.dirname(os.path.abspath(__file__))+'/eco_check.json','w'),ensure_ascii=False,indent=1)
