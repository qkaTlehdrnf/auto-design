exec(open('/root/mfg/check/d2_1228/probe.py').read().split("print(len(BD)")[0])
print([ (n,bb(L(n))) for n in BD if 'box' in n or 'clip' in n or 'tap' in n and 'hinge' in n or n in('side_panel_R','top_panel')])
b=[n for n in BD if n in('hinge_box','hinge_tap_1')]
for n in b:
    s=L(n)
    print(n,len(s.Solids()),round(s.Volume()*7.85e-6,3),'kg')
    for y in(1.6,2.0,2.4,2.9,4.0,4.5,5.0,6.5,12,16): print(' y',y,'x588.5:',[bb(q)[4:] for q in s.intersect(B(588,589,y,y+.02,420,640)).Solids()],'x582.5',[bb(q)[4:] for q in s.intersect(B(582.2,582.6,y,y+.02,420,640)).Solids()])
    for z in(444,450,460,470,530): print(' z',z,[bb(q)[:4] for q in s.intersect(B(500,600,0,25,z,z+.05)).Solids()])
s=L('side_panel_R')
for x in(585,588.5,592): print('턱 x',x,[bb(q)[2:] for q in s.intersect(B(x,x+.1,0,12,420,640)).Solids()])
