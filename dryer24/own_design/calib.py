"""시판 6.5 cc (Rechi 39Q1ALK, 공개 값 1,245 W, COP 3.15) 와 내 모델 비교. 조건은 ASHRAE-T (7.2/54.4, 흡입 35, 과냉 8.3 K) 로 가정, 60 rps 가정"""
import comp_sim as c, json
o=[]
for n in(50,60):
    r=c.run(.019,.0036,n,7.2,54.4,Vd=6.5e-6,SH=27.8,SC=8.3); h,q,W=c.heat(r,.90); o.append(dict(n=n,Qe=r['Qe'],COP=q,W=W)); print(o[-1])
json.dump(o,open('out/calib.json','w'))
b=[(round(x['Qe'])) for x in json.load(open('out/sweep.json')) if x['bore']==42 and abs(x['e']-3.8)<1e-6]; print(b)
