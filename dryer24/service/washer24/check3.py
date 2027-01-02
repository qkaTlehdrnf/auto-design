import sys; sys.argv=['x','/mnt/project-files/washer']; exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'svc_access.py')).read()); from collections import deque
def esc(mv,out,goal,st=6,lim=(-90,90,-420,240,-60,90),start=(0,0,0)):
    """평행 이동만으로 빠지는 길을 6 mm 격자에서 찾음 (회전은 안 봄)"""
    S=mgr([n for n in J if n not in out and n not in mv]); o=trimesh.collision.CollisionManager(); [o.add_object(n,M[n]) for n in mv]
    def ok(c):
        T=np.eye(4); T[:3,3]=c
        for n in mv: o.set_transform(n,T)
        r,data=S.in_collision_other(o,return_data=True); return not any(d.depth>.4 for d in data)
    Q=deque([start]); P={start:None}; best=start
    while Q:
        c=Q.popleft()
        if goal(c):
            path=[c]
            while P[path[-1]] is not None: path.append(P[path[-1]])
            path=path[::-1]; k=[path[0]]+[b for a,b,c2 in zip(path,path[1:],path[2:]) if tuple(np.subtract(b,a))!=tuple(np.subtract(c2,b))]+[path[-1]]; return 'OK',len(P),k
        for d in ((st,0,0),(-st,0,0),(0,st,0),(0,-st,0),(0,0,st),(0,0,-st)):
            n=tuple(a+b for a,b in zip(c,d))
            if n in P or not all(lim[2*i]<=n[i]<=lim[2*i+1] for i in range(3)) or not ok(n): continue
            P[n]=c; Q.append(n)
    return '길 없음',len(P),[min(p[i] for p in P) for i in range(3)]+[max(p[i] for p in P) for i in range(3)]
R0=TB+['rear_panel']; mot=['motor','motor_pulley']
for d in ((0,1,0),(0,-1,0)):
    print('닿는 자리',d,end=' '); st=mgr(['tub_rear']); o=trimesh.collision.CollisionManager(); o.add_object('motor',M['motor']); T=np.eye(4);T[:3,3]=np.array(d)*4; o.set_transform('motor',T); _,data=st.in_collision_other(o,return_data=True); print([np.round(c.point).tolist() for c in data[:6]],max(c.depth for c in data))
print('모터 뒤로, 벨트만 뺌',esc(mot,R0+['belt'],lambda c:c[1]>=150))
print('모터 뒤로, 벨트·풀리 뺌',esc(mot,R0+['belt','pulley'],lambda c:c[1]>=150))
print('모터 뒤로, 벨트·풀리·댐퍼4 뺌',esc(mot,R0+['belt','pulley','damper_4'],lambda c:c[1]>=150))
# 오른 옆판까지
print('모터 옆으로, 오른 옆판 뗌',esc(mot,R0+['belt','damper_4','side_panel_R'],lambda c:c[0]>=150,lim=(-60,160,-200,240,-60,90)))
F=TB+['kick_plate','filter_door']
print('펌프, 아래 덮개만',esc(['pump'],F+['hose_sump','hose_drain'],lambda c:c[1]<=-140,lim=(-60,60,-150,30,-20,20),st=4))
