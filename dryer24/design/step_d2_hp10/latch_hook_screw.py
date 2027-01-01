"""문 갈고리: 문 안쪽에서 T20 나사 둘로 다는 받침 (인증 162-3절)과, 갈고리를 뗀 자리를 덮는 빈 받침. python latch_hook_screw.py"""
import cadquery as cq,os,math,glob
D=os.path.dirname(os.path.abspath(__file__))+'/';P=D+'../../hp10/out/parts/';V=cq.Vector
bx=lambda a,b,c,d,e,f:cq.Workplane().box(b-a,d-c,f-e,centered=False).translate((a,c,e)).val()
cy=lambda x,z,r,a,b:cq.Solid.makeCylinder(r,b-a,V(x,a,z),V(0,1,0)); I=lambda n:cq.importers.importStep(P+n+'.step').val()
TOP=-8.6; SC=((83.,521.),(83.,539.))
def foot():
    y=lambda r:-18.75+.794*(222.73-r)+.1; R_=(207.2,221.8)
    f=cq.Workplane('XY').polyline([(R_[0],y(R_[0])),(R_[1],y(R_[1])),(R_[1],y(R_[1])+2.8),(R_[0],y(R_[0])+2.8)]).close().revolve(360,(0,0,0),(0,1,0)).val().translate(V(300,0,530))
    f=f.intersect(cq.Workplane().add(bx(70,92.4,-30,0,513,547)).edges('|Y').fillet(3).val())      # 테 비탈을 따라가는 2.2 두께 판
    f=max(f.Solids(),key=lambda q:q.Volume()).fuse(*[cy(x,z,5.75,-19,-10.2) for x,z in SC],bx(87,92.3,-14,-10,525.3,534.7))      # 나사 자리 둘 (평평한 단추), 창에 들어가는 턱
    f=f.cut(ring)
    return max(f.cut(*[cy(x,z,2.2,-30,0) for x,z in SC],*[cy(x,z,4.5,-12.8,0) for x,z in SC]).Solids(),key=lambda q:q.Volume())
ring=I('door_ring')
hook=foot().fuse(bx(88,91.5,-14,17,526,534)).clean(); blank=foot().clean()
ring=I('door_ring'); CUT=[cy(x,z,1.65,-23,-8) for x,z in SC]+[bx(88.8,98.5,-28,-13.,z-2.2,z+2.2) for z in(521.,539.)]; ring2=ring.cut(*CUT)      # 나사 구멍은 y-23 까지, 기둥의 두꺼운 뒤쪽은 앞 (렌즈 뒤) 에서 파냄
print('갈고리',len(hook.Solids()),hook.isValid(),'빈 받침',len(blank.Solids()),'무게 g',round(hook.Volume()*1.4e-3,1),round(blank.Volume()*1.4e-3,1))
for n in('door_ring','door_bowl','door_gasket','door_trim','door_lens','door_seal_soft','front_panel','door_catch','door_switch','blank_cover'):
    q=ring2 if n=='door_ring' else I(n); print(n,'갈고리 겹침',round(hook.intersect(q).Volume(),2),'틈',round(hook.distance(q),2),'빈 받침',round(blank.intersect(q).Volume(),2))
a=V(525,-22,0);fp=I('front_panel')
print('문 열 때 앞판과 겹침',{t:round(hook.rotate(a,a+V(0,0,1),s*t).intersect(fp).Volume(),2) for s in(1,-1) for t in(.5,1,2,4,8)} if 0 else [(s*t,round(hook.rotate(a,a+V(0,0,1),s*t).intersect(fp).Volume(),2),round(I('latch_hook').rotate(a,a+V(0,0,1),s*t).intersect(fp).Volume(),2)) for s in(1,-1) for t in(1,3,8)])
for x,z in SC: print('나사',x,z,'기둥 살',[round(y,2) for y in(-22,-20,-16) if ring2.isInside(V(x+2.2,y,z)) and ring2.isInside(V(x-2.2,y,z)) and ring2.isInside(V(x,y,z+2.2)) and ring2.isInside(V(x,y,z-2.2))])
for n,o in(('latch_hook_screw',hook),('latch_hook_blank',blank),('door_ring_hook_holes',cq.Compound.makeCompound(CUT))): cq.exporters.export(cq.Workplane().add(o),D+n+'.step')
