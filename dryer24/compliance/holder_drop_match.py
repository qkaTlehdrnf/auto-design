# 전장 식 (수분 5 % 아래에서만, 빠진 머리 = 방 + 3 + D(1-exp(-t/40))) 을 성능 기록에 대어 봄. 전장·인증 모의 차이 까닭 찾기
import json,math
D0='/mnt/project-files/dryer24/perf/cmp_qa/'
print('줄 | 방 | 수분<5% 에서: 시작분-끝분, 입구 최고/50넘는 분, 정상차최고 | 잡힘(분) 캐비닛 +5,+12')
for f in 'abcdhj':
  for r in json.load(open(D0+'r0102'+f+'.json')):
    tr=r.get('trace'); 
    if not tr: continue
    room=tr[0]['Tout']; e=[x for x in tr if x['Xm']<.05]
    if not e: print(f,r['name'],room,'수분 5% 안 됨, 끝',tr[-1]['Xm']); continue
    h=[x for x in e if x['Tin']>=50]; o=[]
    for D in(5,12):
      n=0;hit=None
      for x in e:
        cab=room+3+D*(1-math.exp(-x['t']/40)); n=n+1 if x['Tin']>=50 and cab<x['Tin']-18 else 0
        if n>=4 and hit is None: hit=x['t']
      o.append(hit)
    print(f,r['name'],'|',room,'|',e[0]['t'],'-',e[-1]['t'],max(x['Tin'] for x in e),len(h),round(max((x['Tin']-x['Tout'] for x in h),default=0),1),'|',o)
