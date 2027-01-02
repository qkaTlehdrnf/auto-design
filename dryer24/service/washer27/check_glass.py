from sv import *
D=[n for n in J if J[n]['g']=='D']+[s for s in S if S[s]['g']=='D']
fix=[n for n in ALL if n not in D and n not in('hinge_contact_x2',)]
ax=(V(597.5,0,0),None)
pb=L('hinge_pin').BoundingBox();cx=(pb.xmin+pb.xmax)/2;cy=(pb.ymin+pb.ymax)/2;print('축',cx,cy)
def rot(s,a):return s.rotate(V(cx,cy,0),V(cx,cy,1),a)
near=[n for n in fix if L(n).BoundingBox().ymin<60 and L(n).BoundingBox().xmax>500]
# 열림 방향
ring=L('door_inner')
for a in(60,-60): print(a,rot(ring,a).BoundingBox().ymin)
# 나사 드라이버 길: 머리에서 +y 로 축 Ø7 길이 80, 손잡이 Ø32 길이 100
sg=1 if rot(ring,60).BoundingBox().ymin<-200 else -1
W=[s for s in S if s.startswith('scr_bowl')]
for ang in(90,107):
  for s in W:
    p=S[s]['p'];y=p[1]+2.5
    a=cq.Solid.makeCylinder(3.5,80,V(p[0],y,p[2]),V(0,1,0));b=cq.Solid.makeCylinder(16,100,V(p[0],y+80,p[2]),V(0,1,0))
    own=hit(a,{s,'door_gasket'},D); body=[hit(rot(t,sg*ang),set(),near) for t in(a,b)]
    if own or any(body): print(ang,s,'문 안',own,'본체',body)
print('드라이버 끝')
sk=set(W)|{'door_bowl','glass_seal','door_inner','glass_rest','bowl_sleeve_x6'}
for d in(1,3,10,30,80):
    print(d,'테',hit(L('door_inner').translate(V(0,d,0)),{'door_inner'}|set(W),D))
for g in('door_bowl','glass_seal','glass_rest'):
    print(g,[hit(L(g).translate(V(0,d,0)),sk,D) for d in(1,5,20,80)])
print('유리만 (채널 남김)',[hit(L('door_bowl').translate(V(*d)),{'door_bowl','glass_seal','door_inner'}|set(W),D) for d in((0,2,0),(-5,0,0),(-5,5,0))])
# 문 90도에서 유리 묶음을 30,80 빼는 길 본체
for a in(90,107):
  for d in(10,40,80):
    h=[hit(rot(L(g).translate(V(0,d,0)),sg*a),set(),near) for g in('door_inner','door_bowl','glass_rest')]
    print(a,d,h)
