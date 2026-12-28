"""견적서 (rfq_compressor_10kg.md, 12-27 고침) 의 49 rps 두 조건과 7 cc 설계 비교. 모터 효율 0.927 은 45 rps 1.0 N·m 해석값.
보정 = 시판 6.5 cc 와의 차이 (calib.json, 공개 1,245 W, COP 3.15; 시험 조건은 가정) 로 나눈 값"""
import comp_sim as c, json
k=[x for x in json.load(open('out/calib.json')) if x['n']==60][0]; fq,fc=k['Qe']/1245,k['COP']/3.15; o=[]
print('보정 계수 Qe %.3f COP %.3f'%(fq,fc))
for te,tc in((15,62),(25,60)):
    r=c.run(.021,.0038,49,te,tc); h,q,W=c.heat(r,.927)
    d=dict(Te=te,Tc=tc,Qe=r['Qe'],W=W,COP=q,Tq=r['Tq'],Qe_cal=r['Qe']/fq,COP_cal=q/fc,W_cal_cop=r['Qe']/(q/fc)); o.append(d); print({a:round(b,3) for a,b in d.items()})
json.dump(o,open('out/rfq_check.json','w'),indent=0)
