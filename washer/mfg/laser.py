import cadquery as cq
def run(D,L):
    tot=0
    for n,t in L:
        s=cq.importers.importStep(D+n+'.step').val();s=max(s.Solids(),key=lambda q:q.Volume());A=s.Area();Vv=s.Volume()
        # 자름 길이 = 두께 면 넓이 / 두께
        ed=sum(f.Area() for f in s.Faces() if f.geomType()!='PLANE' and min(f.BoundingBox().xlen,f.BoundingBox().ylen,f.BoundingBox().zlen)<t*1.05 or f.geomType()=='PLANE' and f.Area()>0 and f.Area()/ (f.outerWire().Length()/2)<=t*1.02)/t
        big=max((f for f in s.Faces()),key=lambda f:f.Area());h=len(big.innerWires())
        kg=Vv*7.85e-6;sec=ed/1000/10*60+h*.6+25      # 10 m/분 실효, 구멍마다 0.6, 싣고 내림 25
        bends=6 if n.startswith(('side','rear_p','top')) else 8
        lc=sec/3600*70;bc=bends*14/3600*40*(1.5 if kg>3 else 1)
        pc=.35 if kg<2 else .55                    # 프레스 3~4타
        tot+=lc+bc-pc
        print(n,'kg',round(kg,1),'자름 m',round(ed/1000,1),'구멍',h,'레이저 $',round(lc,2),'절곡 $',round(bc,2),'프레스 $',pc,'차이',round(lc+bc-pc,2),flush=True)
    print('합 차이',round(tot,2))
run('/mnt/project-files/dryer27/cad/parts/',[('side_panel_L',.8),('side_panel_R',.8),('rear_panel',.8),('rear_panel_stiffener',1.6),('top_panel',.8),('base_pan',1.2),('front_bulkhead',1.2),('rear_bulkhead',1.2)])
print('세탁기');run('/mnt/project-files/washer/cad/parts/',[('side_panel_L',.8),('side_panel_R',.8),('rear_panel',.8),('top_panel',1.2),('base_pan',1.2)])
def bb(p): b=cq.importers.importStep(p).val().BoundingBox();return [round(v,1) for v in(b.xlen,b.ylen,b.zlen)]
for n in('side_panel_L','top_panel','base_pan','rear_panel','front_panel'): print(n,'건조기24',bb('/mnt/project-files/dryer24/hp10/out/parts/'+n+'.step'),'세탁기',bb('/mnt/project-files/washer/cad/parts/'+n+'.step'))
