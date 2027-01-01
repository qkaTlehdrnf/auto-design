# 디자인 살창 (둥글림 뺌) C3D8I/C3D6 대신 C3D20R 육면체 격자: x 살, y 5, z
import numpy as np,subprocess,sys,math
E=float(sys.argv[1]);name=sys.argv[2];X0,X1,Y0,Y1,Z0,Z1,W0,W1=175.,429.2,141.,146.,59.,232.,71.,219.
SL,B,NC,CT=(float(v) for v in sys.argv[3].split(','));NC=int(NC);cy0=Y0+float(sys.argv[4]);side=sys.argv[5]=='side'
n=int((X1-X0-4+B)//(SL+B));win=n*SL+(n-1)*B;s0=X0+(X1-X0-win)/2
gx=[X0,s0]
for k in range(n-1): gx+=[s0+SL+k*(SL+B),s0+SL+k*(SL+B)+B]
gx+=[s0+win,X1]
gz=[Z0,65.,W0];cz=[W0+(W1-W0)*(k+1)/(NC+1) for k in range(NC)];p=W0
for c in cz: gz+=[(p+c-CT/2)/2,c-CT/2,c+CT/2];p=c+CT/2
gz+=[(p+W1)/2,W1,227.7,Z1];gy=[Y0,cy0,Y1]
gx,gz=np.array(gx),np.array(gz);N={};P=[];El=[]
def nd(a,b,c):
    if (a,b,c) not in N:
        f=lambda g,i:g[i//2] if i%2==0 else .5*(g[i//2]+g[i//2+1]);P.append((f(gx,a),f(gy,b),f(gz,c)));N[a,b,c]=len(P)
    return N[a,b,c]
for i in range(len(gx)-1):
    bar=i%2==0
    for k in range(len(gz)-1):
        zc=(gz[k]+gz[k+1])/2;fr=zc<W0 or zc>W1 or i in(0,len(gx)-2);cr=any(abs(zc-c)<CT/2 for c in cz)
        for j in(0,1):
            if bar or fr or(cr and j==1):
                a,b,c=2*i,2*j,2*k
                El.append([nd(*q) for q in[(a,b,c),(a+2,b,c),(a+2,b+2,c),(a,b+2,c),(a,b,c+2),(a+2,b,c+2),(a+2,b+2,c+2),(a,b+2,c+2),(a+1,b,c),(a+2,b+1,c),(a+1,b+2,c),(a,b+1,c),(a+1,b,c+2),(a+2,b+1,c+2),(a+1,b+2,c+2),(a,b+1,c+2),(a,b,c+1),(a+2,b,c+1),(a+2,b+2,c+1),(a,b+2,c+1)]])
P=np.array(P);fix=[]
for x in(203,269,335,401):
    for z in(65.,227.7):
        q=np.where((abs(P[:,1]-Y1)<1e-6)&(abs(P[:,2]-z)<.01))[0];fix+=list(q[np.argsort(abs(P[q,0]-x))[:3]]+1)
if len(sys.argv)>6:
    for x in(X0,X1): fix+=list(np.where((abs(P[:,0]-x)<1e-6)&(abs(P[:,1]-Y1)<1e-6)&(abs(P[:,2]-145)<14))[0]+1)
fix=sorted(set(fix))
c=(X0+30 if side else 302.1,145.);L=[i+1 for i,q in enumerate(P) if abs(q[1]-Y0)<1e-6 and (q[0]-c[0])**2+(q[2]-c[1])**2<=225]
with open(name+'.inp','w') as g:
    w=g.write;w('*NODE\n');[w('%d,%.4f,%.4f,%.4f\n'%(i+1,*q)) for i,q in enumerate(P)]
    w('*ELEMENT,TYPE=C3D20R,ELSET=E\n');[w('%d,%s,\n%s\n'%(i+1,','.join(map(str,e[:12])),','.join(map(str,e[12:])))) for i,e in enumerate(El)]
    w(f'*MATERIAL,NAME=M\n*ELASTIC\n{E},.36\n*SOLID SECTION,ELSET=E,MATERIAL=M\n*BOUNDARY\n');[w(f'{i},2\n') for i in fix];w(f'{fix[0]},1\n{fix[0]},3\n{fix[-1]},1\n')
    w('*NSET,NSET=L\n');[w(f'{i}\n') for i in L];w('*STEP\n*STATIC\n*CLOAD\n');[w(f'{i},2,{50/len(L):.6g}\n') for i in L];w('*NODE PRINT,NSET=L\nU\n*EL PRINT,ELSET=E\nS\n*END STEP\n')
subprocess.run(['ccx',name],stdout=open(name+'.log','w'));t=open(name+'.dat').read().split('stresses');u=[float(l.split()[2]) for l in t[0].split('\n') if len(l.split())==4 and l.split()[0].isdigit()]
v=[]
for l in t[1].split('\n')[1:]:
    c=l.split()
    if len(c)>=8: s=list(map(float,c[2:8]));v.append(math.sqrt(.5*((s[0]-s[1])**2+(s[1]-s[2])**2+(s[2]-s[0])**2)+3*sum(q*q for q in s[3:])))
print(sys.argv[1:],'절점',len(P),'휨 최대',round(max(u),2),'가운데값',round(float(np.median(u)),2),'응력',round(np.percentile(v,99.9)),'열린 %',round(100*n*SL*(W1-W0-NC*CT)/(win*(W1-W0))),flush=True)
