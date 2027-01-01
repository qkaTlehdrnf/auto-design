"""냉매 모듈을 뗀 건조기의 앞 아래 막이 판 2차 (인증 160·164절, 서비스·구매). python module_out_plate.py
V-0 PC 판재 3 mm 한 장을 깎고 네 변을 앞으로 접음 (접착 없음). 앞판의 필터 구멍 (x157.2~442.8, z38.2~249) 가장자리를 판과 뒤쪽 강철 돌림쇠 아홉으로 물고 T20 M4 x 14 로 조임.
x12·588, z100 의 앞판 나사 (접지) 는 안 건드림. 돌림쇠: 나사를 조이면 함께 돌아 가장자리 뒤로 들어가고, 앞으로 접은 귀가 구멍 변에 닿아 멈춤."""
import cadquery as cq,os,glob,math
D=os.path.dirname(os.path.abspath(__file__))+'/';P=D+'../../hp10/out/parts/';V=cq.Vector
bx=lambda a,b,c,d,e,f:cq.Workplane().box(b-a,d-c,f-e,centered=False).translate((a,c,e)).val()
cy=lambda x,z,r,a,b:cq.Solid.makeCylinder(r,b-a,V(x,a,z),V(0,1,0))
T=3.0; X0,X1,Z0,Z1=146.,507.,27.,262.; DEP=24.; RI=4.; REL=10.
EL,ER,ET=157.2,442.8,249.          # 구멍 가장자리
TG=[(EL+7,78,180,.8),(EL+7,108,180,.8),(EL+7,205,180,.8),(ER-7,66,0,2.9),(ER-7,96,0,2.9),(ER-7,140,0,2.9),(ER-7,214,0,.8),(235,ET-7,90,.8),(365,ET-7,90,.8)]      # x, z, 바깥 방향 (도), 무는 두께 (오른 아래는 바닥판 이름판 혀까지 함께)
def chan(a0,a1,b0,b1,ax):      # 접은 단면 ㄷ 을 b 방향으로 뽑음
    q=cq.Workplane('YZ' if ax=='x' else 'XY').polyline([(0,a0),(-DEP,a0),(-DEP,a0+T),(-T,a0+T),(-T,a1-T),(-DEP,a1-T),(-DEP,a1),(0,a1)] if ax=='x' else [(a0,0),(a0,-DEP),(a0+T,-DEP),(a0+T,-T),(a1-T,-T),(a1-T,-DEP),(a1,-DEP),(a1,0)]).close().extrude(b1-b0)
    s=q.translate((b0,0,0) if ax=='x' else (0,0,b0)).val(); m='|X' if ax=='x' else '|Z'; c=lambda e:(e.Center().y,(e.Center().z if ax=='x' else e.Center().x))
    o=[e for e in s.Edges() if abs(c(e)[0])<.01 and e.Length()>50 ] ; o=[e for e in o if min(abs(c(e)[1]-a0),abs(c(e)[1]-a1))<.01]; i_=[e for e in s.Edges() if abs(c(e)[0]+T)<.01 and e.Length()>50 and min(abs(c(e)[1]-a0-T),abs(c(e)[1]-a1+T))<.01]
    return s.fillet(RI,i_).fillet(RI+T,o) if 0 else cq.Workplane().add(s).newObject(i_).fillet(RI).val() if 0 else s.fillet(RI,i_)
def plate():
    s=chan(Z0,Z1,X0+REL,X1-REL,'x').fuse(chan(X0,X1,Z0+REL,Z1-REL,'z'))
    return s.cut(*[cy(x,z,2.25,-5,1) for x,z,_,_ in TG]).clean()
def toggle(x,z,a,g):      # 강판 3.0 (스테인리스나 항복 300 MPa 이상), M4 탭 (나사산 4), 귀는 앞으로 접음
    b=bx(-6,18,g,g+3.0,-6,6).fuse(bx(3.2,6.4,-.0 if g<1 else 0.,g+3.0,6,8.5)).fuse(bx(-6,-3.2,0,g+.1,-3,3)).cut(cy(0,0,1.65,-1,9))      # 안쪽 끝의 발 (무는 두께) = 조여도 안 기욺
    return b.rotate(V(0,0,0),V(0,1,0),-a).translate(V(x,0,z))
if __name__=='__main__':
    s=plate();t=[toggle(*q) for q in TG]; print('판',len(s.Solids()),s.isValid(),round(s.Volume()*1.2e-3),'g','돌림쇠',[len(q.Solids()) for q in t],round(t[0].Volume()*7.85e-3,1),'g')
    print('펼친 크기 약',round(X1-X0+2*(DEP-4.1)),'x',round(Z1-Z0+2*(DEP-4.1)))
    parts={}
    for p in glob.glob(P+'*.step'):
        n=os.path.basename(p)[:-5]
        if n.startswith(('hp_','filter2','plinth','evap','kick','flap_','module_','pipe','cond','comp','label_manual','e50')): continue
        q=cq.importers.importStep(p).val()
        if n=='front_panel': q=max(q.Solids(),key=lambda o:o.Volume())
        b=q.BoundingBox()
        if b.ymin<12 and b.ymax>-21 and b.zmin<275 and b.zmax>24: parts[n]=q
    print('판 겹침',{n:round(s.intersect(q).Volume(),2) for n,q in parts.items() if s.intersect(q).Volume()>.01},'본 것',sorted(parts))
    for k,(q,g) in enumerate(zip(t,TG)):
        h=lambda d:{n:round(o.Volume(),1) for n,p in parts.items() for o in [q.rotate(V(g[0],0,g[1]),V(g[0],1,g[1]),d).intersect(p)] if o.Volume()>.01}
        print('돌림쇠',k,g[:3],'제자리',h(0),'돌리는 길',{d:h(d) for d in(-90,-60,-30,-10,10,15,30,60,90) if h(d)})
    K=cq.Compound.makeCompound
    for n,o in(('module_out_plate',s),('module_out_toggles',K(t))): cq.exporters.export(cq.Workplane().add(o),D+n+'.step')
