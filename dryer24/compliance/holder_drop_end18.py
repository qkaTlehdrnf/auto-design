# QA 안: 입구 50 °C 이상에서 출구·화재 둘 다 입구보다 18 K 넘게 낮음 3분. 정상품의 헛걸림과, 둘 다 빠졌을 때 (시작 온도+캐비닛 오름) 잡히는 첫 분
import json
D='/mnt/project-files/dryer24/perf/cmp_qa/'
def first(tr,low,part=0.0):
    n=0;T=tr[-1]['t']
    for x in tr:
        n=n+1 if x['t']>=T*part and x['Tin']>=50 and x['Tin']-low(x)>18 else 0
        if n>=4: return x['t']
for f in 'abcdhj':
    for r in json.load(open(D+'r0102'+f+'.json')):
        tr=r.get('trace')
        if not tr: continue
        a=tr[0]['Tout'];T=tr[-1]['t']
        g=[x['Tin']-x['Tout'] for x in tr if x['Tin']>=50]; e=[x['Tin']-x['Tout'] for x in tr if x['Tin']>=50 and x['t']>=.8*T]
        print(f,r['name'],'| 입구최고',max(x['Tin'] for x in tr),'| 정상 차 최고 전체/끝20%',round(max(g),1) if g else None,round(max(e),1) if e else None,'헛걸림(분) 전체/끝20%',first(tr,lambda x:x['Tout']),first(tr,lambda x:x['Tout'],.8),'| 빠짐 잡힘 끝20% +3,6,10,15:',[first(tr,lambda x:a+c,.8) for c in(3,6,10,15)])
