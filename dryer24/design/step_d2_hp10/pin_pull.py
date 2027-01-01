"""경첩 핀과 마개 2차 (01-01, 인증 148~152절, 생산기술). python pin_pull.py
핀: 위 끝에 머리 Ø7.6 x 2.0 (STS304, 몸과 한 몸). 머리가 강판 경첩 눈 (안 Ø6, 윗면 z595) 에 걸려, 마개가 녹아도 아래로 못 빠짐. 위로만 뽑음.
마개 (POM, 위·아래 같은 것): Ø7.8 두 갈래, 솟음 0.35, 빠지는 면 45도, 구멍 바깥 Ø2.7 / 갈래 쪽 Ø2.5 (나사산 없이). M3x12 무두나사 (육각 1.5, 풀림 막이 패치) 로 갈래를 막음.
원통: 구멍 Ø7.9, 솟음 홈은 안쪽 끝까지 틈 (안쪽 코어로 빠짐). 뽑는 나사: 마개 M3x16 (더 넣으면 갈래에 닿음), 핀 M3x50."""
import cadquery as cq,os,math
D=os.path.dirname(os.path.abspath(__file__))+'/'; P=D+'../../hp10/out/parts/'; V=cq.Vector
I=lambda n:cq.importers.importStep(P+n+'.step').val(); C=lambda r,a,b:cq.Solid.makeCylinder(r,b-a,V(525,-22,a),V(0,0,1)); B=lambda x,y,a,b:cq.Workplane().box(x,y,b-a,centered=(True,True,False)).translate((525,-22,a)).val()
LEG,SLOT,H,ZB,R,GAP=16.,1.6,.35,4.6,3.9,.05; HD=2.      # 다리 길이, 갈래 틈, 솟음, 안쪽 끝에서 솟음까지
def ring(z,out):      # 솟음: out = 빠지는 방향 (+1 위, -1 아래). 들어가는 면 30도, 빠지는 면 45도
    t=H/math.tan(math.radians(30))+.6; pr=[(2.9,z-out*t),(R,z-out*t),(R+H,z-out*.6),(R+H,z),(R,z+out*H),(2.9,z+out*H)]
    return cq.Workplane('XZ').polyline(pr).close().revolve(360,(0,0,0),(0,1,0)).val().translate(V(525,-22,0)).intersect(B(20,4.4,z-5,z+5))
def make():
    o={}
    for n,inn,end,out in(('2',595.5+HD+.3,632.,1),('1',464.5-HD-.3,428.,-1)):
        z=inn+out*ZB; b=I('hinge_barrel_'+n); face=595.5 if out>0 else 464.5
        b=b.cut(C(R+GAP,*sorted((face-out*.2,end+out*.1))))                                                   # 구멍 Ø7.9
        g=sorted((face-out*.2,z+out*.15)); b=b.cut(C(R+H+.2,*g).intersect(B(20,5.2,*g)))                       # 홈: 안쪽 끝까지
        g=sorted((z+out*.14,z+out*(H+.17))); b=b.cut(cq.Solid.makeCone(R+H+.2,R+GAP,H+.15,V(525,-22,z+out*.15),V(0,0,out)).intersect(B(20,5.2,g[0],g[1]+.2)))
        p=C(R,*sorted((inn,end))).fuse(ring(z,out))
        p=p.cut(B(SLOT,12,*sorted((inn-out,inn+out*LEG)))).cut(cq.Solid.makeCylinder(SLOT/2,12,V(525,-28,inn+out*LEG),V(0,1,0)))
        p=p.cut(C(1.25,*sorted((inn-out,inn+out*(LEG+2)))),C(1.35,*sorted((inn+out*(LEG+1.9),end+out))))
        o['pin_plug_'+n+'_snap'],o['hinge_barrel_'+n+'_snap']=p.clean(),max(b.Solids(),key=lambda q:q.Volume()).clean()
    pin=I('hinge_pin').fuse(C(3.8,595.,595.+HD)).fuse(cq.Workplane('XZ').moveTo(2.9,595).lineTo(3.25,595).threePointArc((3+.25*(1-.7071),595-.25*(1-.7071)),(3,594.75)).lineTo(2.9,594.75).close().revolve(360,(0,0,0),(0,1,0)).val().translate(V(525,-22,0))).cut(C(1.4,585,598)).cut(cq.Solid.makeCone(1.4,1.7,.3,V(525,-22,594.7+HD),V(0,0,1))).clean()
    o['hinge_pin_m3']=pin; o['plug_lock_screw_m3x12']=C(1.5,595.5+HD+.3+1.5,595.5+HD+.3+13.5).fuse(C(1.5,464.5-HD-.3-13.5,464.5-HD-.3-1.5)) if 0 else C(1.5,599.3,611.3); return o
if __name__=='__main__':
    o=make()
    for n,s in o.items(): print(n,s.isValid(),len(s.Solids()),round(s.Volume())); cq.exporters.export(cq.Workplane().add(s),D+n+'.step')
    for k,out in(('1',-1),('2',1)):
        p,b=o[f'pin_plug_{k}_snap'],o[f'hinge_barrel_{k}_snap']; print(k,'제자리 겹침',round(p.intersect(b).Volume(),3),'1 빼면',round(p.translate(V(0,0,out)).intersect(b).Volume(),2),'원래 원통과의 차',round(I('hinge_barrel_'+k).Volume()-b.Volume(),1),'핀과',round(p.intersect(o['hinge_pin_m3']).Volume(),2))
    # 위 마개 빠지는 힘 (외팔보 두 갈래, POM 2,600 MPa)
    import numpy as np
    q=[(x,y) for x in np.arange(-3.9,3.9,.02) for y in np.arange(-3.9,3.9,.02) if x*x+y*y<3.9**2 and x>SLOT/2 and x*x+y*y>1.25**2]; X=np.array([a for a,_ in q]); A=len(q)*4e-4; c=X.mean(); I2=((X-c)**2).sum()*4e-4; L=LEG-ZB+SLOT/2
    for h in(.3,.35,.4):
        for E in(2600,1800): k=3*E*I2/L**3; print('솟음',h,'E',E,'다리 힘',round(k*h,1),'변형률 %',round(3*(3.9-c)*h/L**2*100,2),'빠지는 힘',[round(2*k*h*(1+m)/(1-m)) for m in(.15,.25,.35)])
    p=o['pin_plug_2_snap']; leg=max(p.intersect(B(20,20,601,604)).Solids(),key=lambda a:a.Center().x); sc=C(1.25,601,604)
    print('무두나사: 다리를 .1/.35 오므리면 나사와 겹침',[round(leg.translate(V(-d,0,0)).intersect(sc).Volume(),2) for d in(.1,.35)])
    D_=I('hinge_door'); pin=o['hinge_pin_m3']; print('핀~경첩 눈 겹침',round(pin.intersect(D_).Volume(),2),'아래로 0.5 밀면 (마개 없음)',round(pin.translate(V(0,0,-.5)).intersect(D_).Volume(),2),'위로 30',round(pin.translate(V(0,0,30)).intersect(D_).Volume()+pin.translate(V(0,0,30)).intersect(o['hinge_barrel_2_snap']).Volume(),2))
    import glob
    for n in(os.path.basename(x)[:-5] for x in glob.glob(P+'*.step')):
        if not n.startswith(('door_','hinge_','finger','front_panel','control_skin','band_')) or n in('hinge_barrel_1','hinge_barrel_2','hinge_pin'): continue
        q=I(n); w=[round(a.intersect(q).Volume(),2) for a in(o['hinge_barrel_1_snap'],o['hinge_barrel_2_snap'],o['pin_plug_1_snap'],o['pin_plug_2_snap'],pin,C(3.85,597,776))]
        q0=[round(I('hinge_barrel_'+k).intersect(q).Volume(),2) for k in '12']
        if max(w)>.05 : print('겹침',n,w,'(옛 원통',q0,')')
    for k,z,out in(('1',445,-1),('2',615,1)):
        b=o[f'hinge_barrel_{k}_snap']; b0=I('hinge_barrel_'+k); f=lambda r,t,zz=z:V(525+r*math.cos(t),-22+r*math.sin(t),zz); op=[round(math.degrees(t)) for t in np.arange(0,6.28,.1) if not b.isInside(f(4.4,t))]; op0=[round(math.degrees(t)) for t in np.arange(0,6.28,.1) if not b0.isInside(f(4.4,t))]
        x=o[f'pin_plug_{k}_snap'].translate(V(0,0,out)).intersect(b); print('원통',k,'트인 각도 (도)',op[:1],op[-1:],len(op)*6,'옛',len(op0)*6,'잡는 쪽별 겹침',[(round(q.Center().x-525,1),round(q.Volume(),2)) for q in x.Solids()])
