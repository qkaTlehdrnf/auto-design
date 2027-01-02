# 받침이 한쪽만 빠졌을 때 E12 (두 센서 차이 10 K, 60초) 가 뜨는가. 빠진 센서 = 방 + 캐비닛 오름 (가정) 으로 둠
import json,glob,os
D='/mnt/project-files/dryer24/perf/cmp_qa/'
for f in ['r0102g','r0102i','r0102j','r0102a','r0102b','r0102c','r0102d','r0102h']:
    try: d=json.load(open(D+f+'.json'))
    except Exception as e: print(f,e); continue
    if not isinstance(d,list): print(f,type(d),list(d)[:6]); continue
    for r in d:
        tr=r.get('trace')
        if not tr: continue
        amb=r.get('Ta',r.get('T_amb',r.get('amb')))
        a=amb if isinstance(amb,(int,float)) else tr[0]['Tout']
        to=[x['Tout'] for x in tr]; ti=[x['Tin'] for x in tr]
        row=[]
        for c in (3,6,10,15):
            hit=[x['t'] for x in tr if abs(x['Tout']-(a+c))>10]
            row.append(hit[0] if len(hit)>2 else None)
        print(f,{k:v for k,v in r.items() if not isinstance(v,(list,dict))} if f=='r0102g' and r is d[0] else '', r.get('name',r.get('case',r.get('label'))),'방',a,'출구최고',max(to),'끝',to[-1],'시간',tr[-1]['t'],'첫E12분 (캐비닛+3,6,10,15):',row)
