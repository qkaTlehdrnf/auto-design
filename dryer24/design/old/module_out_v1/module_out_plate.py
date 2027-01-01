"""냉매 모듈을 뗀 건조기의 앞 아래 막이 판 (인증 160절, 서비스 부품). python module_out_plate.py
필터 2 는 모듈 테에 얹혀 있어 모듈과 함께 자리가 없어짐 → 덮개 잠금 대신 판. 앞판의 필터 구멍 (x157.2~442.8, z38.2~249) 테에 혀로 걸고 T20 셋으로 잠금.
끼우기: 왼쪽 혀를 넣고 왼쪽으로 4.7 밀어 오른쪽 혀를 넣은 뒤 오른쪽으로 당김 → 왼쪽 쐐기 (T20 M4x12, 못 움직이게 함) → 좌우 M4x10 T20 (앞판의 M4 구멍 x12·588, z100; 본디 나사 대신)."""
import cadquery as cq,os,glob
D=os.path.dirname(os.path.abspath(__file__))+'/';P=D+'../../hp10/out/parts/';V=cq.Vector
bx=lambda a,b,c,d,e,f:cq.Workplane().box(b-a,d-c,f-e,centered=False).translate((a,c,e)).val()
cy=lambda x,z,r,a,b:cq.Solid.makeCylinder(r,b-a,V(x,a,z),V(0,1,0))
T=2.0; X0,X1,Z0,Z1=146.,512.,36.,252.
def plate():
    s=bx(X0,X1,-T,0,Z0,Z1).fuse(bx(4,596,-T,0,84,116))
    rim=bx(X0,X1,-12,0,Z0,Z1).cut(bx(X0+2,X1-2,-13,1,Z0+2,Z1-2)).fuse(bx(4,X0+1,-8,0,84,86),bx(4,X0+1,-8,0,114,116),bx(X1-1,596,-8,0,84,86),bx(X1-1,596,-8,0,114,116),bx(4,6,-8,0,84,116),bx(594,596,-8,0,84,116),bx(443,445,-12,0,Z0,Z1))
    s=s.fuse(rim,bx(400,X1,-18,0,Z0,Z1).cut(bx(402,X1-2,-19,1,Z0+2,Z1-2)).cut(*[bx(399,403,-19,-T,Z0+2,Z1-2)]),*[bx(400,X1-1,-18,0,z,z+2) for z in(62,90,117,144,171,198,225)])      # 오른쪽은 살 18 깊이: 가장자리 휨 3 이하
    N0,N1=162.0,442.6      # 구멍 속 목: 오른쪽 테에 붙고 왼쪽은 4.8 비움 (쐐기 자리)
    Zs=(74,118,172,218)
    rb=lambda a,b_,c,d,e,f_,r:cq.Workplane().add(bx(a,b_,c,d,e,f_)).edges('|Y').fillet(r).val()
    s=s.fuse(rb(N0,N1,-.1,8,46.5,246.5,15).cut(cq.Workplane('XY',origin=(0,0,40)).polyline([(N0-.1,3.5),(N0+2.,8.1),(N0-.1,8.1)]).close().extrude(210).val()).cut(rb(N0+2,N1-2,-1,9,48.5,244.5,13)))
    s=s.fuse(*[bx(N0,N0+2,-.1,3.15,z-11,z+11).fuse(cq.Workplane('XY',origin=(0,0,z-11)).polyline([(152.2,2.0),(157.5,1.3),(N0+2,1.3),(N0+2,3.6),(152.2,3.4)]).close().extrude(22).val()) for z in Zs],*[bx(N1-2,447.1 if z>166 else 444.7,1.2,3.2,z-11,z+11) for z in (74,118,180,218)])
    s=s.fuse(*[bx(x-.75,x+.75,-.1,8,47.5,245.5) for x in(202,242,282,322,362,402)],*[bx(163,441,-.1,8,z-.75,z+.75) for z in(91,144,197)])
    s=s.fuse(cy(176,144,4.5,-.1,10)).cut(cy(176,144,1.65,-3,9),*[cy(x,100,2.25,-5,1) for x in(12,588)],bx(157.2,161.9,-3,1.,131.8,156.2))
    return s.clean()
def wedge(): return bx(155,182,-T-2,-T,132,156).fuse(bx(157.5,161.7,-T-.1,1.0,132,156)).cut(cy(176,144,2.25,-6,2)).clean()
if __name__=='__main__':
    s,w=plate(),wedge(); print('판',len(s.Solids()),s.isValid(),round(s.Volume()*1.2e-3),'g','쐐기',len(w.Solids()),round(w.Volume()*1.2e-3,1),'겹침',round(s.intersect(w).Volume(),2))
    parts={}
    for p in glob.glob(P+'*.step'):
        n=os.path.basename(p)[:-5]
        if n.startswith(('hp_','filter2','plinth','evap','kick','flap_','module_','pipe','cond','comp','label_manual','e50')): continue
        q=cq.importers.importStep(p).val()
        if n=='front_panel': q=max(q.Solids(),key=lambda o:o.Volume())      # 옛 구멍 테 조각 넷 (떠 있음) 은 뺌
        b=q.BoundingBox()
        if b.ymin<12 and b.ymax>-13 and b.zmin<256 and b.zmax>34: parts[n]=q
    for n in('front_panel','base_pan'):
        for o in s.intersect(parts[n]).Solids():
            b=o.BoundingBox(); print('  ',n,round(o.Volume(),1),[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
    hit={n:round(s.intersect(q).Volume(),2) for n,q in parts.items()}; print('겹침',{k:v for k,v in hit.items() if v>.01},'본 것',sorted(parts)); print('쐐기 겹침',{k:round(w.intersect(q).Volume(),2) for k,q in parts.items() if k=='front_panel'})
    f=parts['front_panel']; L=lambda dx,dy,dz:round(s.translate(V(dx,dy,dz)).intersect(f).Volume(),1)
    print('왼쪽으로 4.7 민 채 기울여 (왼쪽 먼저):',[(a,round(s.rotate(V(157,0,0),V(157,0,1),-a).translate(V(-4.7,0,0)).intersect(f).Volume(),1)) for a in(0,1,2,4,8)],'왼쪽으로 민 채 앞뒤로',[(d,L(-4.7,-d,0)) for d in(0,1,2,3,4,9)],'내린 (오른쪽으로 민) 자리에서 앞으로 1, 2:',L(0,-1.5,0),L(0,-2.5,0),'쐐기가 막는 왼쪽 여유',round(161.9-157.2,1))
    for n,o in(('module_out_plate',s),('module_out_wedge',w)): cq.exporters.export(cq.Workplane().add(o),D+n+'.step')
