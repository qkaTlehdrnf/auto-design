"""10 CFR 430 부록 J (새, 2028 선) EER·WER 어림: 27인치 (4.9 cu ft) 와 24인치 (2.4 cu ft). 손 계산. python3 eer_wer.py"""
L2G=1/3.785; KG=2.2046
P={'27인치 4.9':dict(L=(6.70,15.85),free=5.6,Pw=180,line=(5.52,0.77)),
   '24인치 2.4':dict(L=(4.55,8.35),free=3.7,Pw=90,line=(5.02,0.71))}
def eer(p,rmc,hf,soak=1.7,keep=.75,nd=2,ns=1,t_w=50,P_lp=0.5,TT=70):
    lb_w=0; E=0; Q=0; R=0
    for lb in p['L']:
        m=lb/KG; vw=soak*m+p['free']; v=vw+nd*((soak-keep)*m+p['free'])+ns*(.5*m+1)
        he=vw*L2G*hf*65*0.00240; me=p['Pw']*.5*(t_w+9*(nd+ns))/60/1000+.04+.02
        E+=.5*(he+me); Q+=.5*v*L2G; lb_w+=.5*lb
    DE=lb_w*(rmc-.02)*0.5*0.91; LP=P_lp*(8760-234*TT/60)*0.001/234
    return round(lb_w/(E+DE+LP),2), round(lb_w/Q,2), round(DE/(E+DE+LP),2)
if __name__=='__main__':
    for n,p in P.items():
        print(n,'선 EER %.2f WER %.2f'%p['line'])
        for rmc in (.30,.33,.36,.40):
            for hf,hn in ((.14+.49*.5,'따뜻함 50 %'),(.14+.49*.25,'25 %')):
                print('  RMC',rmc,hn,'EER/WER/DE몫',eer(p,rmc,hf))
        print('  물 나쁜 쪽 (머금 2.0, 밖 물 +2 L)',eer(dict(p,free=p['free']+2),.33,.385,soak=2.0))
