# 고른 자리 (안 나): x565, y73 -> y38 (앞으로), z205. 옆판이 달린 채 거리, 뗀 채 밸브·공구 길, 공급사 컵 자리
import cadquery as cq,glob,os
exec(open('proc_tube.py').read().split("ok=[]")[0].replace("R=(440,605,0,262,60,300)","R=(500,640,0,150,120,330)"))
sp=cq.importers.importStep(p+'side_panel_R.step').val()
def zc(r,a,b): return cq.Solid.makeCylinder(r,(b-a).Length,a,(b-a).normalized())
for x,z in((565,205),(560,205),(565,215),(565,195)):
    t=zc(3.175,V(x,73,z),V(x,38,z))
    d=sorted((round(s.distance(t),1),n) for n,(s,c) in S.items())[:5]
    v=box(x-13,x+21,35,61,z-17,z+17);a=box(x+21,640,26,70,z-22,z+22);cr=box(x-15,x+15,53,67,z-20,z+45);cup=zc(22,V(x,44,z),V(x,4,z))
    mod=('compressor_R290','hp_pallet','cmp_terminal_cover','comp_ntc_band','hp_module_upper','pipe_discharge','pipe_suction')
    print((x,z),'관까지',d,'옆판',round(sp.distance(t),1),'밸브',hit(v),'손길',hit(a),'누름공구(공급사)',[h for h in hit(cr) if h in mod],'컵(공급사)',[h for h in hit(cup) if h in mod],flush=True)
