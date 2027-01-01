# 12-31 19:1x 판 순무게: 27일 net.py 의 밀도 규칙 그대로, D2 앞면은 parts.json 에 이미 들어 있음
import json,re
src=open('/mnt/project-files/dryer24/mfg/check/weight/net.py').read().split("tot=collections")[0]
exec(src); FIX.pop('water_tank',None); FIX.pop('harness_ui',None); FIX['harness_ui']=.25
GL=[('유리',2.5),('PMMA|아크릴',1.19)]
N={};un=[]
for k,v in d.items():
    if k.startswith('FAST'): continue
    m=v['material'] or ''; V=v['volume_cm3']/1000
    if k in FIX: g=FIX[k]
    else:
        r=next((q for p,q in GL+RHO if re.search(p,m)),None)
        if r is None: un.append((k,m[:30],round(V*1000,1),v.get('mass_kg'))); g=v.get('mass_kg') or V*1.1
        else: g=V*r
    N[k]=(g,V,m)
s=sum(x[0] for x in N.values())
if __name__=='__main__':
    print('합',round(s,2),'+ 나사·냉매·오일 1.6 =',round(s+1.6,2),len(N))
    for k,(g,V,m) in sorted(N.items(),key=lambda t:-t[1][0])[:75]: print(f'{g:.2f} {V*1000:.0f}cc {k} | {m[:40]}')
    print('밀도 모름',sorted(un,key=lambda t:-t[2])[:20])
    print('폼·펠트류 (강이나 수지로 세면 부푸는 것)',[(k,round(V*1000),round(g,2),m[:26]) for k,(g,V,m) in N.items() if re.search('폼|스펀지|펠트|EPDM',m) and V*1000>25])
