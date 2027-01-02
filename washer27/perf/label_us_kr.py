"""27인치 세탁기 (r18) 미국 IMEF·IWF (10 CFR 430 J2) 와 한국 효율 R 어림. 손 계산, 시험 없음. python3 label_us_kr.py"""
import json
L2G=1/3.785; KG=2.2046
C_CAD=139.7/28.317                       # CAD 원통 4.94 cu ft (DOE 는 문 고무 면까지 물로 잼 -> 더 클 수 있음)
LOAD={'max':20.30,'avg':11.65,'min':3.00}; F={'max':.12,'avg':.74,'min':.14}    # 표 5.1 4.9~5.0 cu ft, 자동 물 맞춤
def us(C=C_CAD,rmc=.35,soak=1.7,free=5.0,keep=.75,nd=2,ns=1,hotfrac=.14+.49*.5,Pw=120,t_w=50,P_lp=0.5):
    HE=ME=QT=0; Wd=0
    for k,lb in LOAD.items():
        m=lb/KG; vw=soak*m+free; v=vw+nd*((soak-keep)*m+free)+ns*(.5*m+1)
        he=vw*L2G*hotfrac*75*0.00240                    # 더운 물 에너지 (TUF 0.14 뜨거움 + 0.49 따뜻함 반)
        me=Pw*.6*(t_w+9*(nd+ns))/60/1000+.04+.02*m/9.2+.02   # 세탁 모터 + 1300 rpm 탈수 + 제어
        HE+=F[k]*he; ME+=F[k]*me; QT+=F[k]*v*L2G; Wd+=F[k]*lb
    DE=Wd*(rmc-.04)*0.5*0.91; LP=P_lp*8465*0.001/295
    tot=HE+ME+DE+LP
    return dict(C=round(C,2),RMC=rmc,HE=round(HE,3),ME=round(ME,3),DE=round(DE,3),LP=round(LP,3),IMEF=round(C/tot,2),IWF=round(QT/C,2),gal=round(QT,1))
def kr(dT,soak=2.2,free=8.0,keep=.9,Pw=150,t_w=120,cap=25.0):
    R=[]
    for m in (cap,cap/2,cap/2):
        vw=soak*m+free; v=vw+2*((soak-keep)*m+free)+(.5*m+1)
        e=(vw*1.163+m*.39)*dT+Pw*.6*(t_w+27)/60+40+30*m/25+30     # Wh: 가열(물+천) + 모터 + 탈수 + 제어
        R.append((e/m,v/m))
    return dict(dT=dT,R=round(sum(r for r,_ in R)/3,1),L_kg_full=round(R[0][1],1),L_kg_half=round(R[1][1],1))
if __name__=='__main__':
    out={'us':[],'kr':[]}
    for C in (C_CAD,5.2):
        for rmc in (.30,.33,.36,.40):
            for hf in (.14+.49*.5,.14+.49*.25):
                r=us(C=C,rmc=rmc,hotfrac=hf); r['hotfrac']=round(hf,3); out['us'].append(r); print(r)
    print('IWF 나쁜 쪽 (머금 2.0, 밖 물 7):',us(soak=2.0,free=7.0))
    for dT in (0,3,6,8,10,20): r=kr(dT); out['kr'].append(r); print(r)
    print('KR 모터 180 W:',kr(6,Pw=180),'머금 2.5:',kr(6,soak=2.5))
    json.dump(out,open('/mnt/project-files/washer27/perf/label_us_kr.json','w'),indent=1)
