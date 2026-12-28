exec(open('fs.py').read().split("FS=[")[0])
sp=A['side_panel_L']; w=[]
for z in range(600,850,5):
    s=sp.section(plane_origin=(0,0,z+.3),plane_normal=(0,0,1)); v=s.vertices; v=v[v[:,1]<20]; w.append((z,round(float(v[:,0].max()),1)))
r=[w[0]]
for a in w[1:]:
    if a[1]!=r[-1][1]: r.append(a)
print('왼쪽 옆판 앞 테두리 폭이 바뀌는 z',r)
# 리드만 옆판 앞을 지날 때 최소 깊이: 따낼 창 z775~795, x>7
tp=A['tank_full_reed'].bounds; print('필요한 창 z',tp[0][2]-3,tp[1][2]+3,'x',tp[0][0]-1)
for n in A:
    b=A[n].bounds
    if b[0][0]<20 and b[0][1]<20 and b[0][2]<795 and b[1][2]>775: print('창 둘레 부품',n,b.round(1).tolist())
# 예비 보강판 위 2 mm 줄임
m=A['hinge_reinf_spare_2'].copy(); v=m.vertices.copy(); v[v[:,2]>659.9,2]=658; m.vertices=v
c=CM(); c.add_object('r',m); T=np.eye(4); T[1,3]=-20; print('줄인 뒤 물통과 틈',round(c.min_distance_single(A['water_tank'],T),2))
# 앞쪽으로 옮긴 커넥터: 앞에서 손과 공구 길 (앞판 달기 전)
st=mg([n for n in P if P[n]['step']<=21 and n not in('fire_sense_conn',)])
for x,z in((529,357),(529,372),(545,372)):
    print((x,z),'앞에서 Ø40',sorted(st.in_collision_single(trimesh.creation.cylinder(radius=20,segment=[[x,40,z],[x,-300,z]],sections=24),return_names=True)[1]))
