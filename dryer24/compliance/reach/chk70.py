exec(open('/tmp/vox6.py').read())
def near2(a,k=8): print(a,B(a),sorted((round(S[a].distance(S[n]),2),n) for n in S if n!=a)[:k])
for n in('harness_drive_cover','top_lock_bracket','top_panel','hinge_tap_1','hinge_tap_2','blank_cover','finger_guard','hinge_fixed'): near2(n)
print('물통류',[ (n,B(n),round(S['top_lock_bracket'].distance(S[n]),2)) for n in S if 'tank' in n or 'drawer' in n or n=='ebox' or 'ebox' in n])
print([n for n in S if 'scr' in n][:10])
bx2=bx
# 나사 머리 자리: 머리 Ø8 높이 2.5 + 와셔 0.5, x17.6~20.6
hd=cq.Workplane('YZ').center(30,843.5).circle(4).extrude(3.0).translate((17.6,0,0)).val()
print('머리와',sorted((round(hd.distance(S[n]),2),n) for n in S)[:8])
ax=cq.Workplane('YZ').center(30,843.5).circle(4).extrude(200).translate((21,0,0)).val()
print('공구 길 Ø8x200',[(n,round(ax.intersect(S[n]).Volume(),1)) for n in S if ax.distance(S[n])==0])
tp=cq.Workplane('YZ').center(30,843.5).circle(2).extrude(8.0).translate((9.6,0,0)).val(); print('나사 끝',sorted((round(tp.distance(S[n]),2),n) for n in S)[:8])
# 경첩 쪽 나사 길
C=lambda x,z,r,a,b:cq.Workplane('XZ').center(x,z).circle(r).extrude(-(b-a)).translate((0,a,0)).val()
for (x,z) in((523,454),(523,606),(528,485),(528,575),(77,454),(77,606),(72,485),(72,575)):
  ring=C(x,z,6.5,-12,20).cut(C(x,z,3.6,-13,21)); out=[]
  for n in S:
    if S[n].distance(ring)==0:
      q2=S[n].intersect(ring)
      if q2.Volume()>.5: b=q2.BoundingBox(); out.append((round(b.ymin,2),round(b.ymax,2),n,round(q2.Volume())))
  print((x,z),sorted(out))
for a,b in(('hinge_tap_1','front_panel'),('hinge_fixed','front_panel'),('hinge_tap_2','front_panel'),('blank_cover','front_panel'),('blank_cover','hinge_tap_2')):
  print(a,b,round(S[a].distance(S[b]),3),round(S[a].intersect(S[b]).Volume(),2))
