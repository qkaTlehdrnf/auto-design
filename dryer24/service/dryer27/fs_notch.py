from fs_acc import *
M=('fire_sense_holder','fire_sense_screw','fire_sense_foam','ntc_fire','ntc_air_out','thermal_fuse')
MV=[n for n in M if n!='fire_sense_screw']
skip=M+('front_panel','kick_flap','label_copy','door_gasket','door_bowl')+tuple(n for n in J if n.startswith('door'))
for w in(0,10,12,14):
    if w:C['front_bulkhead']=cq.importers.importStep('parts/front_bulkhead.step').val().cut(cq.Solid.makeBox(w+1,24,42,V(524,40,249)))
    for dx in(18,):
        bad={}
        for dy in range(0,-65,-5):
            for n in MV:
                h=hit(L(n).translate(V(dx,dy,0)),skip,.5)
                if h:bad[(dy,n)]=h
        print('홈',w,'옮김',dx,bad)
# 앞에서 조이는 나사라면: (513,y60,z279) 앞으로 Ø8 드라이버
for x in(511,513,515,520):print('앞 드라이버 x',x,hit(cq.Solid.makeCylinder(4,120,V(x,60,279),V(0,-1,0)),skip), hit(cq.Solid.makeCylinder(4,120,V(x,60,272),V(0,-1,0)),skip))
