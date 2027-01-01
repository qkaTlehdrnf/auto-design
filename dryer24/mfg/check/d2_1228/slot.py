exec(open('/root/mfg/check/d2_1228/probe.py').read().split("print(len(BD)")[0])
fp=L('front_panel'); k=cq.importers.importStep('side_clip.step').val()
for x,z in((91,443),(91,617),(509,443),(509,617)):
    b=B(x-6,x+6,5.1,5.7,z-14,z+14); print((x,z),'구멍',[bb(s) for s in b.cut(fp).Solids()],'혀 조각과',round(k.intersect(B(x-3,x+3,5,12,z-8,z+8)).Volume(),1))
for n in('hinge_tap_1','hinge_tap_2','hinge_box','side_clip'):
    if n in BD: print(n,bb(L(n)))
