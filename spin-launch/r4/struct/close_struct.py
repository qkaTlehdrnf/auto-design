"""FEA로 나온 구조 무게를 크기 계산에 되먹임. size_cu40.py의 요람(1530 a/a0)과 저온 상자+링크(1461 f)를 FEA 두 점의 직선으로 바꿈.
실행: cd r4 && python3 struct/close_struct.py"""
import sys,math,json; sys.path.insert(0,'.')
import size_cu40 as s
# r4.6: 안쪽 받침, 리브, 날개 보강 중간 +446 kg(CAD 차이), 무거운 쪽 +700 kg(어림, 해석 안 함). F[MN]: 요람 Ti(끝 리브 33 포함), 저온 상자, 링크/핀/클레비스  [kg]. 저온 상자 = r3 1,211 kg x (끝 모델 금속 무게비)
P={19.5:(987+446+297+33,1211*42.1/64.4,347*107.6/158.5),33.8:(1430+700+272+33,1211*56.8/64.4,347*163/158.5)}
S={k:sum(v) for k,v in P.items()};k0,k1=sorted(S);st=lambda F:S[k0]+(S[k1]-S[k0])*(F/1e6-k0)/(k1-k0)
old=s.sled;new=lambda F,a:old(F,a)-1530*a/s.a0-1461*F/s.F0+st(F)
o={}
print('구조 무게',{k:[round(x) for x in v]+[round(S[k])] for k,v in P.items()})
for R in(2800,3000,3200):
  for c in('qa_low','mid','high','qa_high'):
    r=[]
    for f in(old,new):
        s.sled=f;d=s.close(R,c);r.append(d)
    if None in r: print(R,c,'닫히지 않음'); continue
    d=r[1]; d['cost']=s.cost(R,d['M']); o[f'{R}_{c}']=dict(old=r[0],new=d)
    print(R,c,'M %.2f -> %.2f t ctl %.1f F %.1f -> %.1f MN I %.2f -> %.2f rating %.0f -> %.0f MVA 비용'%(r[0]['M']/1e3,d['M']/1e3,d['ctl']/1e3,r[0]['F_MN'],d['F_MN'],r[0]['I_MA'],d['I_MA'],r[0]['rating_MVA'],d['rating_MVA']),[round(x/1e3,1) for x in d['cost']],'구조',round(st(d['F_MN']*1e6)))
json.dump(o,open('struct/close_struct.json','w'),indent=1)
print('--- 풀어 본 부품을 그대로 쓰는 닫힘 (힘이 FEA 하중보다 작아야 함)')
q={}
for R in(2800,3000,3200,3400):
  for c,k in(('qa_low',19.5),('mid',19.5),('high',33.8),('qa_high',33.8)):
    s.sled=lambda F,a,k=k:old(F,a)-1530*a/s.a0-1461*F/s.F0+S[k]
    d=s.close(R,c)
    if d is None: print(R,c,'닫히지 않음'); continue
    d['cost']=s.cost(R,d['M']);d['rise']=s.ramp(R)[0];d['S']=S[k];q[f'{R}_{c}']=d;I=d['I_MA'];need=4497*I/1.04*s.CK(I)/s.CK(1.04)
    print(R,c,'M %.2f t ctl %.2f F %.1f MN (FEA %.1f) %.0f g I %.2f 필요 금속 %.0f mm2 %.0f MVA E %.1f GJ 자라는 시간 %.1f ms 경사로 %.0f m 비용'%(d['M']/1e3,d['ctl']/1e3,d['F_MN'],k,d['g'],I,need,d['rating_MVA'],d['E_GJ'],d['growth_ms'],d['rise']),[round(x/1e3,1) for x in d['cost']])
json.dump(q,open('struct/close_parts.json','w'),indent=1)
