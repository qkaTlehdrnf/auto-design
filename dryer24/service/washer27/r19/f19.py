from sv import *
k={'kick_flap','kick_latch_1','kick_latch_2','pump_hatch','scr_hatch_1','scr_hatch_2'}
N=['pump','kick_shield','side_panel_R','side_panel_L','base_pan','front_panel','hose_emergency','hose_sump','hose_drain','damper_3','tub_front','tub_rear']
# 조임쇠 자리 앞까지 곧은 공구가 들어가는 가장 굵은 지름
for nm,pts in(('수조 호스',[(506,110,90),(506,110,104),(506,97,90)]),('배수 호스',[(663,118,83),(663,118,93),(663,110,83)])):
  for p in pts:
    best=(0,)
    for x in(509,513,518,524,560,600,640,650,656,660):
      for z in(50,60,80,90,100,108):
        a=V(x,16,z);d=V(*p)-a;u=d.normalized();st=a-u*100
        for r in(2,4,6):
            if r<=best[0]:continue
            if not hit(cq.Solid.makeCylinder(r,d.Length+100-r-9,st,d),k,N,2):best=(r,x,z)
            else:break
    print(nm,p,'지름',best[0]*2,best[1:])
def drv(s,off,l,r=4):
    q=S[s];p,a=q['p'],q['ax'];c=cq.Solid.makeCylinder(r,l,V(*[p[i]-a[i]*4 for i in range(3)]),V(*[-t for t in a]))
    return hit(c,set(off)|{s},ALL,3)
fp={n for n in J if n.startswith(('door','gasket','glass','bowl','hinge','front_','button_','knob','drawer','band','ui_','kick','finger','latch','cw_front'))}|{n for n in J if J[n]['g']=='D'}|{s for s in S if not s.startswith('scr_tub')}|{'top_panel'}
t=[s for s in S if s.startswith('scr_tub')];print('수조 나사',len(t),{s:h for s in t if (h:=drv(s,fp,400))})
m=json.load(open('cad/parts.json'));print({n:{k:v for k,v in m[n].items() if k!='proc'} for n in('tub_front','drum_shell','spider','cw_front_L')})
