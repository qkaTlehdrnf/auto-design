# 정상품의 (출구 오름 / 입구 오름): 입구가 15 K 넘게 오른 점들. 빠진 센서는 캐비닛 오름 3·6·10 K (가정) / 입구 오름
import json
D='/mnt/project-files/dryer24/perf/cmp_qa/'
for f in 'abcdghij':
    for r in json.load(open(D+'r0102'+f+'.json')):
        tr=r.get('trace')
        if not tr: continue
        a=tr[0]['Tout']; p=[(x['t'],x['Tin']-a,x['Tout']-a) for x in tr if x['Tin']-a>15]
        if len(p)<5: print(f,r.get('name'),'| 입구 15 K 넘는 점',len(p),'최고 오름',round(max(x['Tin'] for x in tr)-a,1)); continue
        q=[o/i for _,i,o in p]; n=max(1,len(p)//10)
        print(f,r.get('name'),'| 분',p[0][0],'-',p[-1][0],'정상 비 처음/최저/끝10%%평균 %.2f %.2f %.2f'%(q[0],min(q),sum(q[-n:])/n),'| 빠짐 비(끝) 3,6,10K:',[round(c/p[-1][1],2) for c in(3,6,10)])
