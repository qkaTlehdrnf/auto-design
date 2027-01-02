"""뒤 롤러 5판 받침: 비드 있는 진짜 뒤벽 + 좌우 받침. 조각마다 따로 메시, 점용접·나사 자리의 절점만 한 강체로 묶음 (다른 닿는 면은 안 이음). gmsh 2차 사면체 + ccx 선형.
사용 : python fea_branch.py <R_roller5/parts> <이름> <요소 크기> <선반나사 고정 축, 예 23>"""
import cadquery as cq,gmsh,numpy as np,subprocess,sys,math,time
from cadquery import Vector as V
B,name,ms,ax=sys.argv[1]+'/',sys.argv[2],float(sys.argv[3]),tuple(int(c) for c in sys.argv[4]); opt=sys.argv[5] if len(sys.argv)>5 else ''
L=lambda p:max(cq.importers.importStep(p).vals()[0].Solids(),key=lambda q:q.Volume())
A0=-52.5
glo=lambda q:q.rotate(V(0,0,0),V(0,1,0),A0).translate(V(300,0,538))
mir=lambda q:q.mirror('YZ',V(300,0,0))
cyl=lambda p,d,r,h:cq.Solid.makeCylinder(r,h,V(*p)-V(*d)*(h/2),V(*d))
ex=glo(cq.Solid.makeBox(1,1,1)).Center()
def dirg(d):  # 국부 방향 -> 전역
    a=glo(cq.Vertex.makeVertex(0,0,0)).Center();b=glo(cq.Vertex.makeVertex(*d)).Center();return b-a
zx,zz=dirg((1,0,0)),dirg((0,0,1)); g=.1
W=L(B+'rear_bulkhead.step'); P=[W]; N=[]
SCR={'R':[(523.14,349.13),(540.18,371.35),(557.27,360.76)],'L':[(59.82,371.35),(76.86,349.13),(42.73,360.76)]}
for t in 'RL':
    m=(lambda q:q) if t=='R' else mir
    A=m(L(B+f'rear_roller_bracket_a_{t}.step'));C=m(L(B+f'rear_roller_bracket_c_{t}.step'));F=m(L(B+f'rear_roller_bracket_{t}.step'));S=m(L(B+f'rear_roller_shelf_{t}.step'));Dd=L(B+f'rear_wall_doubler_{t}.step')
    n=[]   # 점용접·나사: (중심, 반지름) -> 그 안 절점을 한 강체로
    for s in(1,-1):
        for z in(-321,-309): n+=[((30*s,525,z),3,1),((28*s,555,z),3,1)]
        for z in(-324,-306): n.append(((22*s,581.8,z),3,1))
    n+=[((23,y,-333),3,1) for y in(530,541,552,563)]
    G=lambda p:(glo(cq.Vertex.makeVertex(*p)).Center()).toTuple()
    fx=lambda p:p if t=='R' else (600-p[0],p[1],p[2])
    N+=[(fx(G(p)),r) for p,r,_ in n]+[(fx((596.2,575,z)),3) for z in(351,370)]+[((x,585.4,z),5.2) for x,z in SCR[t]]
    P+=[m(A),m(C),m(F),m(S),Dd]
# 조각마다 따로 격자
def mesh(q,k):
    cq.exporters.export(cq.Workplane(obj=q),f'{name}_{k}.step')
    gmsh.initialize();gmsh.option.setNumber("General.Terminal",0);gmsh.model.occ.importShapes(f'{name}_{k}.step');gmsh.model.occ.synchronize()
    for a,v in(("Mesh.MeshSizeMax",ms if k==0 else min(ms,4)),("Mesh.ElementOrder",2),("Mesh.SecondOrderLinear",1),("Mesh.Algorithm3D",1)): gmsh.option.setNumber(a,v)
    gmsh.model.mesh.generate(3);nt,X,_=gmsh.model.mesh.getNodes();ix=np.zeros(int(nt.max())+1,int);ix[nt.astype(int)]=np.arange(len(nt))
    et,_,en=gmsh.model.mesh.getElements(3);E=ix[en[list(et).index(11)].reshape(-1,10).astype(int)];gmsh.finalize();return X.reshape(-1,3),E
t0=time.time();Xs=[];Es=[];PID=[];o=0
for k,q in enumerate(P):
    a,e=mesh(q,k);Xs.append(a);Es.append(e+o);PID+=[k]*len(a);o+=len(a)
X=np.vstack(Xs);E=np.vstack(Es);PID=np.array(PID);use=np.unique(E);U=X[use]
print('조각',len(P),'요소',len(E),'절점',len(use),'격자 초',round(time.time()-t0),flush=True)
near=lambda c,r:np.linalg.norm(U-np.array(c),axis=1)<r
def loc(Q,t):
    Q=Q.copy()
    if t=='L': Q[:,0]=600-Q[:,0]
    d=Q-np.array([300,0,538]);R=np.array([[zx.x,0,zx.z],[0,1,0],[zz.x,0,zz.z]]);return d@R.T
fix=[]
for x in(3.8,596.2):
    for z in(380,600,820): fix.append(('옆나사',near((x,572,z),7),(1,2,3)))
fix+=[('다리',near((13,586,z),6),(2,3)) for z in(275,292)]+([] if opt=='NC' else [('가운데',near((300,586,538),8),(2,))])+[('사이통',near((x,586,z),8),(2,)) for x,z in((40,300),(140,270),(560,345))]
fix+=[('선반나사',near((x,y,366),6),ax) for x in(.8,599.2) for y in(530,556)]
ld=[]
for t,F0 in(('R',459.),('L',253.)):
    q=loc(U,t);rr=np.hypot(q[:,0],q[:,2]+303)
    d=-zz*(F0/2); 
    d=(d.x if t=='R' else -d.x,d.y,d.z)
    for nm,a,b,r in(('앞',518.9,521.1,4.15),('뒤',548.9,551.1,3.3)): ld.append((t,nm,(rr<r)&(q[:,1]>a)&(q[:,1]<b)&(PID[use]>0),d))
with open(name+'.inp','w') as h:
    w=h.write;w('*NODE,NSET=ALL\n');np.savetxt(h,np.c_[use+1,U],fmt='%d,%.5f,%.5f,%.5f');w('*ELEMENT,TYPE=C3D10,ELSET=E\n')
    np.savetxt(h,np.c_[np.arange(len(E))+1,E[:,[0,1,2,3,4,5,6,7,9,8]]+1],fmt='%d',delimiter=',')
    nn=len(X);seen=set(int(i) for _,q,_a in fix for i in use[q]);RB=''
    extra=[];bad=[]
    for c,r in N:
        q=near(c,r);ids=[int(i) for i in use[q] if int(i) not in seen];seen|=set(ids);pp=sorted(set(PID[ids]))
        if len(pp)<2: bad.append((np.round(c),pp,len(ids)))
        nn+=2;extra+=[(nn-1,c),(nn,c)];RB+=f"*NSET,NSET=R{nn}\n"+''.join(f'{i+1},\n' for i in ids)+f"*RIGID BODY,NSET=R{nn},REF NODE={nn-1},ROT NODE={nn}\n"
    print('붙임',len(N),'한 조각만 잡힌 것',bad)
    if opt=='B':   # 단단한 쪽 한계: 발과 뒤벽이 맞닿은 면 전체를 붙임
        pass
    w('*NODE\n'+''.join('%d,%.4f,%.4f,%.4f\n'%(i,*c) for i,c in extra)+RB)
    w('*MATERIAL,NAME=S\n*ELASTIC\n206000,.3\n*SOLID SECTION,ELSET=E,MATERIAL=S\n*BOUNDARY\n')
    for nm,q,a in fix:
        n=use[q];print(nm,len(n),end=' ')
        for i in n:
            for k in a: w(f'{i+1},{k}\n')
    w('*STEP\n*STATIC\n*CLOAD\n')
    for t,nm,q,d in ld:
        n=use[q];print('힘',t,nm,len(n),[round(v) for v in d],end=' ')
        for i in n:
            for k in(0,1,2):
                if d[k]: w(f'{i+1},{k+1},{d[k]/len(n):.5f}\n')
    w('*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n')
print(flush=True);t0=time.time()
subprocess.run(['ccx',name],stdout=open(name+'.log','w'),env={**__import__('os').environ,'OMP_NUM_THREADS':'4'});print('풀기 초',round(time.time()-t0),flush=True)
u={};st={};m=None
for l in open(name+'.frd'):
    if l.startswith(' -4'): m=l.split()[1]
    elif l.startswith(' -1'):
        if m=='DISP': u[int(l[3:13])]=[float(l[13+12*i:25+12*i]) for i in range(3)]
        elif m=='STRESS': st[int(l[3:13])]=[float(l[13+12*i:25+12*i]) for i in range(6)]
D=np.zeros((len(X)+200,3));D[list(u)]=list(u.values());res={}
for t,nm,q,d in ld:
    v=D[use[q]+1].mean(0);n=np.array(d)/np.linalg.norm(d);res[t+nm]=float(v@n);print(t,nm,'힘 방향 밀림 %.3f'%(v@n),'앞뒤(y) %.3f'%v[1],'높이 %.3f'%v[2])
print('뺨 차 R %.3f L %.3f'%(res['R앞']-res['R뒤'],res['L앞']-res['L뒤']))
w=use[PID[use]==0];print('뒤벽 앞뒤 최대 %.3f'%np.abs(D[w+1][:,1]).max())
I=np.array(list(st));T=np.array(list(st.values()));vm=np.sqrt(.5*((T[:,0]-T[:,1])**2+(T[:,1]-T[:,2])**2+(T[:,2]-T[:,0])**2)+3*(T[:,3]**2+T[:,4]**2+T[:,5]**2));k=I<=len(X);I=I[k];vm=vm[k];Q=X[I-1];pk=[]
for i in np.argsort(-vm):
    if all(np.linalg.norm(Q[i]-Q[j])>12 for j in pk): pk.append(i)
    if len(pk)==10:break
print('응력',[(round(float(vm[i])),[round(float(v)) for v in Q[i]],int(PID[I[i]-1])) for i in pk])
