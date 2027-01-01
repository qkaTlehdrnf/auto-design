"""필터 2 뒤 증발기 앞 막이 (인증 103절). 앞에서 T20 나사 넷으로 뗌. 세로 살, 앞면은 매끈하고 가로 살은 뒤로 2 물림"""
import cadquery as cq,os
D=os.path.dirname(os.path.abspath(__file__))+'/'; V=cq.Vector
X0,X1,Y0,Y1,Z0,Z1,W0,W1=175.0,429.2,140.5,145.5,59.,234.5,71.,219.
SLOT,BAR,NC,CT,REC=4.5,1.6,6,1.2,1.; SCR=[(203.,65.),(401.,65.),(203.,229.5),(401.,229.5)]
box=lambda a,b,c,d,e,f:cq.Solid.makeBox(b-a,d-c,f-e,V(a,c,e)); cy=lambda x,z,r,a,b:cq.Solid.makeCylinder(r,b-a,V(x,a,z),V(0,1,0))
n=int((X1-X0-4+BAR)//(SLOT+BAR)); win=n*SLOT+(n-1)*BAR; s0=X0+(X1-X0-win)/2
def guard():
    fr=cq.Workplane().add(box(X0,X1,Y0,Y1,Z0,Z1)).edges('|Y').fillet(2).val().cut(box(s0,s0+win,Y0-1,Y1+1,W0,W1))
    fr=cq.Workplane().add(fr).faces('<Y').edges().fillet(.6).val()
    bars=[]
    for k in range(n-1):
        x=s0+SLOT+k*(SLOT+BAR); bars.append(cq.Workplane().add(box(x,x+BAR,Y0,Y1,W0-1,W1+1)).edges('|Z and <Y').fillet(.55).val())
    cr=[box(s0-1,s0+win+1,Y0+REC,Y1,W0+(W1-W0)*(k+1)/(NC+1)-CT/2,W0+(W1-W0)*(k+1)/(NC+1)+CT/2) for k in range(NC)]
    g=fr.fuse(*bars,*cr)
    for x in(269.,335.): g=g.fuse(cy(x,65.,3,Y1-.5,149.8),cy(x,229.5,3,Y1-.5,146.4))      # 미는 힘을 뒤 벽이 받는 발
    g=g.fuse(box(168.5,177.,138.9,140.4,131,159),box(175.,177.,138.9,142.5,131,159),box(427.2,432.6,138.9,140.4,131,159),box(427.2,429.2,138.9,142.5,131,159))      # 옆 테 가운데 받침: 하우징 앞 턱 (y140.5) 에 얹힘, 핀 쪽으로는 안 나옴
    for x,z in SCR: g=g.cut(cy(x,z,4.6,Y0-1,Y0+2.4),cy(x,z,2.25,Y0-1,Y1+1))
    return g.clean()
def bosses():      # 모듈 아래·위 하우징에 더할 네모 너트 주머니 (M4 DIN 562, 7 x 7 x 2.2, 스테인리스). 위아래로 열려 슬라이드 없음, 나사 끝은 막힘
    q=[]
    for x,z in SCR:
        up=z>150; z0,z1=(224.3,235.) if up else (59.5,70.)
        k=box(x-5.6,x+5.6,Y1,152.4,z0,z1).cut(cy(x,z,2.25,Y1-1,151.6),box(x-3.6,x+3.6,147.9,150.3,z0-1 if up else z-3.6,z+3.6 if up else z1+1))
        zb=z-3.9 if up else z+3.9      # 너트가 빠지지 않게 문턱 0.5
        q.append(k.fuse(box(x-3.7,x+3.7,147.8,148.4,zb-.4,zb+.4)))
    return q
if __name__=='__main__':
    g=guard(); b=bosses(); print('덩어리',len(g.Solids()),'유효',g.isValid(),'구멍',n,'부피 cm3',round(g.Volume()/1000,1),'열린 % (창 기준)',round(100*n*SLOT*(W1-W0-NC*CT)/(win*(W1-W0)),1),'핀 면 x174.5~430.5 z70~220 기준 %',round(100*n*SLOT*(W1-W0-NC*CT)/(256*150),1))
    cq.exporters.export(cq.Workplane().add(g),D+'evap_guard.step'); cq.exporters.export(cq.Workplane().add(cq.Compound.makeCompound(b)),D+'evap_guard_bosses.step')
    cq.exporters.export(cq.Workplane().add(g),os.path.expanduser('~/work/f3.stl'),tolerance=.03,angularTolerance=.15)
