# 드럼 셸 (S8R): 젖은 빨래 압력, 앞 롤러 둘 (±40도, y98~108), 뒤 허브. 흡입관 자리의 바깥 이동
import numpy as np,sys,math,subprocess
name,W,th0,ya,yb=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5])
R=277.7;N=144
Y=sorted(set([95.5,98,103,108,110]+list(np.linspace(110,550,23))+[565]))
nodes=[];nid={};el={}
def nd(k,p):
    if k not in nid: nodes.append(p);nid[k]=len(nodes)
    return nid[k]
def cyl(i2,j2):   # i2: 반칸 각도, j2: 반칸 y
    i2%=2*N;a=math.pi*i2/N;y=Y[j2//2] if j2%2==0 else .5*(Y[j2//2]+Y[j2//2+1])
    return nd(('c',i2,j2),(R*math.sin(a),y,-R*math.cos(a)))
Rr=[277.7,268,250,226,205,180,150,130,109,85,60,30]
def hd(i2,j2,y,s,L):
    i2%=2*N;a=math.pi*i2/N;r=L[j2//2] if j2%2==0 else .5*(L[j2//2]+L[j2//2+1])
    if j2==0: return cyl(i2,0 if s=='f' else 2*(len(Y)-1))
    return nd((s,i2,j2),(r*math.sin(a),y,-r*math.cos(a)))
def q(f,i,j): I,J=2*i,2*j; return [f(I,J),f(I+2,J),f(I+2,J+2),f(I,J+2),f(I+1,J),f(I+2,J+1),f(I+1,J+2),f(I,J+1)]
E=[]
for j in range(len(Y)-1):
    for i in range(N): E.append(('RING' if Y[j+1]<=110 else 'REAR' if j==len(Y)-2 else 'SH',q(cyl,i,j),(i+.5)*360/N,.5*(Y[j]+Y[j+1]),2*math.pi*R/N*(Y[j+1]-Y[j])))
Lf=[277.7,270,263]
for j in range(2):
    for i in range(N): E.append(('LIP',q(lambda a,b:hd(a,b,95.5,'f',Lf),i,j),0,0,0))
for j in range(len(Rr)-1):
    for i in range(N): E.append(('SP' if Rr[j]<=109 else 'PERF' if 150<=Rr[j+1] and Rr[j]<=226 else 'HD',q(lambda a,b:hd(a,b,565,'h',Rr),i,j),0,0,0))
P=np.array(nodes)
# 압력
pr={};F=0
for k,(s,e,a,y,A) in enumerate(E):
    if A and ya<=y<=yb:
        d=(a-th0+180)%360-180
        if abs(d)<60:
            p=math.cos(math.radians(d*1.5));pr[k+1]=p;F+=p*A*math.cos(math.radians(d))
sc=W*9.81/F
rol=[nid[('c',(i)%(2*N),j)] for s in(1,-1) for i in[s*32,s*32+1,s*32-1] for j in(2,3,4,5,6) if ('c',i%(2*N),j) in nid]
hub=[nid[('h',i,2*(len(Rr)-1))] for i in range(2*N)]
hy=[nid[('h',i,2*(len(Rr)-1))] for i in(N//2,3*N//2)]
i0=round(29.2/360*2*N);probe={y:nid[('c',i0,2*Y.index(min(Y,key=lambda t:abs(t-y))))] for y in(103,145,190,250,370)}
out=[nid[('c',i,2*Y.index(min(Y,key=lambda t:abs(t-150))))] for i in range(0,2*N,4)]
with open(name+'.inp','w') as g:
    w=g.write;w('*NODE\n');[w('%d,%.5f,%.5f,%.5f\n'%(i+1,*p)) for i,p in enumerate(P)]
    for s in('RING','REAR','SH','LIP','SP','PERF','HD'):
        w(f'*ELEMENT,TYPE=S8R,ELSET={s}\n');[w('%d,%s\n'%(k+1,','.join(map(str,e[1])))) for k,e in enumerate(E) if e[0]==s]
    w('*MATERIAL,NAME=S\n*ELASTIC\n200000,0.3\n*DENSITY\n7.85e-9\n*MATERIAL,NAME=H\n*ELASTIC\n90000,0.3\n*DENSITY\n5.e-9\n')
    for s,m,t in(('RING','S',1.6),('REAR','S',2.1),('SH','S',.6),('LIP','S',1.),('SP','S',4.5),('PERF','H',1.5),('HD','S',1.5)): w(f'*SHELL SECTION,ELSET={s},MATERIAL={m}\n{t}\n')
    w('*ELSET,ELSET=ALL\nRING,REAR,SH,LIP,SP,PERF,HD\n')
    for j,n in enumerate(rol):
        x,_,z=P[n-1];r=math.hypot(x,z);w('*TRANSFORM,NSET=T%d,TYPE=R\n%.6f,0,%.6f,0,1,0\n'%(j,x/r,z/r) if 0 else '*NSET,NSET=T%d\n%d\n*TRANSFORM,NSET=T%d,TYPE=R\n%.6f,0,%.6f,0,1,0\n'%(j,n,j,x/r,z/r))
    w('*BOUNDARY\n');[w(f'{n},1\n') for n in rol];[w(f'{n},1\n{n},3\n') for n in hub];[w(f'{n},2\n') for n in hy]
    w('*NSET,NSET=OUT\n');[w(f'{n}\n') for n in sorted(set(out+list(probe.values())))]
    w('*NSET,NSET=RL\n');[w(f'{n}\n') for n in rol]
    for m in(1,2):
        w('*STEP,NLGEOM,INC=100\n*STATIC\n0.25,1.,1e-6,0.5\n*DLOAD,OP=NEW\nALL,GRAV,9810,0,0,-1\n');[w(f'{k},P,{v*sc*m*PS:.6g}\n') for k,v in pr.items()] if (PS:=float(sys.argv[6]) if len(sys.argv)>6 else 1) else 0
        w('*NODE PRINT,NSET=OUT,FREQUENCY=100,GLOBAL=YES\nU\n*NODE PRINT,NSET=RL,FREQUENCY=100,TOTALS=ONLY,GLOBAL=YES\nRF\n*EL PRINT,ELSET=SH,FREQUENCY=100\nS\n*END STEP\n')
subprocess.run(['ccx',name],stdout=open(name+'.log','w'))
blk=open(name+'.dat').read().split(' displacements')[1:]
for m,b in enumerate(blk):
    U={}
    for l in b.split('\n')[1:]:
        t=l.split()
        if len(t)==4 and t[0].isdigit(): U[int(t[0])]=np.array(list(map(float,t[1:])))
        elif 'force' in l: break
    rad=lambda n:(U[n][0]*P[n-1][0]+U[n][2]*P[n-1][2])/R
    vm=0
    for l in b.split('stresses')[1].split('\n')[1:]:
        t=l.split()
        if len(t)>=8:
            s=list(map(float,t[2:8]));vm=max(vm,math.sqrt(.5*((s[0]-s[1])**2+(s[1]-s[2])**2+(s[2]-s[0])**2)+3*(s[3]**2+s[4]**2+s[5]**2)))
    print(name,'하중 x%d'%(m+1),'관 자리 바깥 이동',{y:round(rad(n),2) for y,n in probe.items()},'y150 최대',max((round(rad(n),2),round(math.degrees(math.atan2(P[n-1][0],-P[n-1][2])))) for n in out),'응력',round(vm),flush=True)
