"""윗판에 사람이 기댈 때 50 kg, 가운데 Ø100 (r19; top.py 를 바탕으로). 옛 글: 윗판 1.2 mm + 보강 3줄: 쌓은 건조기 (118 kg x 하중 계수 2) 네 발 Ø44. 쉘 (1차 사각 격자 S4R 아닌 S8R), 가장자리 네 변은 옆판·가로대 위에 얹힘."""
import numpy as np,subprocess,sys,json
sys.path.insert(0,'..'); sys.path.insert(0,'.')
from fe import solve,frd,wr
W,D=343.,397.; xs=np.linspace(0,W,2*44+1); ys=np.linspace(0,D,2*50+1); nx,ny=len(xs),len(ys)
def run(name,t,tr,hw,kg):
    br=0
    """br: 발 밑 받침 (모서리 ㄴ 받침) 유무"""
    idn=lambda i,j:j*nx+i+1; X,Y=np.meshgrid(xs,ys); use=np.ones((ny,nx),bool); use[1::2,1::2]=0
    N=[(idn(i,j),xs[i],ys[j],0) for j in range(ny) for i in range(nx) if use[j,i]]; E=[];R=[];k=0
    for j in range(0,ny-1,2):
        for i in range(0,nx-1,2):
            k+=1; E.append((k,idn(i,j),idn(i+2,j),idn(i+2,j+2),idn(i,j+2),idn(i+1,j),idn(i+2,j+1),idn(i+1,j+2),idn(i,j+1)))
            yc=ys[j+1]; xc=xs[i+1]
            if any(abs(yc-q)<hw for q in (200,397)) and xc>103: R.append(k)
    F=kg*9.81/4; feet=[(W,D)]; P=np.array(N)
    with open(name+'.inp','w') as f:
        f.write('*NODE,NSET=NALL\n'+'\n'.join('%d,%.5g,%.5g,%g'%q for q in N)+'\n*ELEMENT,TYPE=S8R,ELSET=EA\n'+'\n'.join(','.join(map(str,e)) for e in E)+'\n*ELSET,ELSET=ER\n'); wr(f,R)
        f.write('*ELSET,ELSET=EP\n'); wr(f,sorted(set(range(1,k+1))-set(R)))
        f.write('*MATERIAL,NAME=S\n*ELASTIC\n206000,.3\n*PLASTIC\n200,0\n300,.15\n*SHELL SECTION,ELSET=EP,MATERIAL=S\n%g\n*SHELL SECTION,ELSET=ER,MATERIAL=S\n%g\n'%(t,tr))
        ed=P[(P[:,1]<14)|(P[:,2]<14)][:,0].astype(int)
        f.write('*NSET,NSET=ED\n'); wr(f,ed)
        f.write('*NSET,NSET=SX\n'); wr(f,P[P[:,1]>W-.1][:,0].astype(int)); f.write('*NSET,NSET=SY\n'); wr(f,P[P[:,2]>D-.1][:,0].astype(int))
        sup=[]
        if br: sup=P[np.array([((abs(P[:,1]-x)<31)&(abs(P[:,2]-y)<31)) for x,y in feet]).any(0)][:,0].astype(int); f.write('*NSET,NSET=BR\n'); wr(f,sup)
        f.write('*BOUNDARY\nED,3,3\nSX,1,1\nSX,5,6\nSY,2,2\nSY,4,4\nSY,6,6\n')
        if br: f.write('BR,3,3\n')
        f.write('*STEP,NLGEOM\n*STATIC\n.25,1.\n*CLOAD\n')
        for x,y in feet:
            s=P[np.hypot(P[:,1]-x,P[:,2]-y)<50][:,0].astype(int); f.write('\n'.join(f'{q},3,{-F/len(s):.5g}' for q in s)+'\n')
        f.write('*NODE FILE\nU\n*EL FILE\nS,PEEQ\n*END STEP\n*STEP,NLGEOM\n*STATIC\n.5,1.\n*CLOAD,OP=NEW\n%d,3,0.\n*NODE FILE\nU\n*END STEP\n'%idn(nx//2//2*2,ny//2//2*2))
    ok=solve(name,1); r=frd(name); U=[x for x in r if x[0]=='DISP']; S=[x for x in r if x[0].startswith('STRESS')]; PE=[x for x in r if x[0]=='PE']
    from fe import vm
    full=[i for i in range(len(U))]; mx=[abs(u[2][:,2]).max() for u in U]
    return dict(ok=ok,load_per_foot=F,defl=float(max(mx)),left=float(mx[-1]),vm=float(max(vm(s[2]).max() for s in S)),peeq=float(max(p[2].max() for p in PE)) if PE else None)

if __name__=='__main__':
    from multiprocessing import Pool
    A=[('tl0',1.2,3.0,10,50),('tl1',.8,2.6,10,50),('tl2',.8,9.2,15,50),('tl3',.7,9.0,15,50)]
    with Pool(4) as p:
        for a,r in zip(A,p.starmap(run,A)): print(a,{k:(round(v,2) if isinstance(v,float) else v) for k,v in r.items()},flush=True)
