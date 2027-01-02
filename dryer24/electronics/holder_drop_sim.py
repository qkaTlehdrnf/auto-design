# 센서 받침 빠짐: 지금 E12 (출구-화재 10 K, 첫 10분 120초/그 뒤 60초) 와 마름 끝 확인 (입구 50 이상, 어느 하나라도 입구-18 아래 3분) 이 잡는 비율. 전장 01-02
import json,glob,os,math,sys
R='/tmp/w/rt/'; use=[]
for f in glob.glob(R+'*.trace'):
  try: d=json.load(open(f))
  except Exception: continue
  tr=[x for x in (d.get('tr') or []) if len(x)>=6 and x[1] in (1,3)]
  if len(tr)<40 or d.get('load') is None: continue
  use.append((d['room'],d['load'],round(d['time'],1),tr,os.path.basename(f)))
# 같은 방·부하·시간은 하나로
seen={}; 
for u in use: seen.setdefault((u[0],u[1],round(u[2]/10)),u)
U=sorted(seen.values(),key=lambda u:(u[0],u[1]))
def look(tr,room,D,miss,eo=0,ef=0,ei=0,lo=50,gap=18):
  e12=None; end=None; n=0; c=0; gm=-99
  for x in tr:
    m,ti,to=x[0],x[3]+ei,x[5]; cab=room+3+D*(1-math.exp(-m/40)); o=(cab if 'o' in miss else to)+eo; f=(cab if 'f' in miss else to-.5)+ef
    c=c+1 if abs(o-f)>10 else 0
    if c>=(3 if m<10 else 2) and e12 is None: e12=m
    n=n+1 if x[2]<5 and ti>=lo and min(o,f)<ti-gap else 0
    if x[2]<5 and ti>=lo: gm=max(gm,ti-min(o,f))
    if n>=4 and end is None: end=m
  return e12,end,gm
B=lambda r:'20~26' if r<=26 else '28~32' if r<=32 else '35~38' if r<=38 else '40~43'
import collections
for lo,gap in((50,18),):
  print('\n입구 %d 이상, %d K'%(lo,gap)); T=collections.OrderedDict()
  for room,load,tm,tr,f in U:
    k=(B(room),'2~5 kg' if load<=5 else '10 kg'); t=T.setdefault(k,collections.Counter()); t['n']+=1; hot=max(x[3] for x in tr[-15:])>=lo; t['판단함']+=hot
    t['헛']+=any(look(tr,room,0,'',-1.2,0,1.2,lo,gap)[:2][i] is not None for i in(0,1)); t['gm']=max(t['gm'],look(tr,room,0,'',0,0,0,lo,gap)[2])
    for D in(5,12):
      for miss in('o','f','of'):
        a,b,_=look(tr,room,D,miss,0,0,0,lo,gap); t[(D,miss,'E12')]+=a is not None; t[(D,miss,'둘')]+=(a is not None or b is not None)
  for k,t in sorted(T.items()): print(k,'운전',t['n'],'판단',t['판단함'],'헛',t['헛'],'정상 차 최대 %.1f'%t['gm'],'| 캐비닛 +5:',*['%s %d→%d'%({'o':'출구','f':'화재','of':'둘다'}[m],t[(5,m,'E12')],t[(5,m,'둘')]) for m in('o','f','of')],'| +12:',*['%s %d→%d'%({'o':'출구','f':'화재','of':'둘다'}[m],t[(12,m,'E12')],t[(12,m,'둘')]) for m in('o','f','of')])
