"""r5 질량 고리. r4/ 폴더(size_cu40.py)에서 실행: python3 close_r5.py 출력.json. 더한 무게 = 안감 100 + 앞 덧판과 덧살 55 + 가운데 덧판 99 kg(중간), 무거운 쪽은 어림 320"""
import sys,json;sys.path.insert(0,'.');import size_cu40 as s
old=s.sled;S={'mid':987+446+297+33+1211*42.1/64.4+347*107.6/158.5,'qa_high':1430+700+272+33+1211*56.8/64.4+347*163/158.5}
q={}
for c,adds in(('mid',(0,155,254)),('qa_high',(0,220,320))):
    for a5 in adds:
        s.sled=lambda F,a:old(F,a)-1530*a/s.a0-1461*F/s.F0+S[c]+a5
        d=s.close(3200,c);d['cost']=s.cost(3200,d['M']);q[f'{c}+{a5}']=d;print(c,a5,round(d['M']),round(d['F_MN'],2),round(d['I_MA'],4),round(d['ctl']),round(d['rating_MVA'],2),[round(x/1e3,2) for x in d['cost']])
json.dump(q,open(sys.argv[1],'w'),indent=1)
