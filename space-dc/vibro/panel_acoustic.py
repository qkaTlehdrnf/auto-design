"""접힌 방열판 맨 바깥 패널(6 x 2 m)의 음향 응답: CalculiX S8R 모드 + 확산음장 결합(sinc 상관) + 감쇠 Q=25"""
import sys,os,json,subprocess,re,numpy as np
sys.path.insert(0,'../fea'); from fe import frd
F=np.array([31.5,40,50,63,80,100,125,160,200,250,315,400,500,630,800]); L=np.array([119.75,120,120,120,119.8,120.5,121.5,122,121.5,120.5,119,117,115,113,111.])
Lx,Ly=6.,1.96; h=.012; tf=.0003; E=70e9; rhoA=5.81; ne=(60,20)
def model(px,py,wd):
    os.makedirs(wd,exist_ok=True); nx,ny=ne; idx={};X=[]
    for i in range(2*nx+1):
        for j in range(2*ny+1):
            if i%2 and j%2: continue
            idx[i,j]=len(X)+1; X.append((Lx*i/(2*nx),Ly*j/(2*ny)))
    t=np.sqrt(3)*h; Em=2*tf*E/t; 
    # 히트파이프(12.7/10.7 mm, 간격 90 mm)는 x 방향 굽힘 강성에 더함
    EIp=70e9*np.pi/64*(.0127**4-.0107**4)/.09; Ex=Em*(1+EIp/(E*tf*h*h/2)); G=Em/2.66; Gc=1.2*150e6/np.sqrt(3)
    l=['*NODE,NSET=NALL']+[f'{k+1},{x:.6f},{y:.6f},0.' for k,(x,y) in enumerate(X)]+['*ELEMENT,TYPE=S8R,ELSET=P']; n=0
    for i in range(nx):
        for j in range(ny):
            a,b=2*i,2*j; q=[(a,b),(a+2,b),(a+2,b+2),(a,b+2),(a+1,b),(a+2,b+1),(a+1,b+2),(a,b+1)]; n+=1; l.append(f'{n},'+','.join(str(idx[c]) for c in q))
    l+=['*MATERIAL,NAME=M','*ELASTIC,TYPE=ENGINEERING CONSTANTS',f'{Ex:.5e},{Em:.5e},{Em:.5e},.3,.3,.3,{G:.5e},{Gc:.5e}',f'{Gc:.5e},293.','*DENSITY',f'{rhoA/t:.5f}','*ORIENTATION,NAME=O','1.,0.,0.,0.,1.,0.','*SHELL SECTION,ELSET=P,MATERIAL=M,ORIENTATION=O',f'{t:.6f}']
    S=[idx[2*int(round(a/Lx*nx)),2*int(round(b/Ly*ny))] for a in px for b in ((.34,.98,1.62) if len(px)==8 and a==3.4 else py)]
    l+=['*BOUNDARY']+[f'{s},1,3' for s in S]+['*STEP','*FREQUENCY','200,0.,1000.','*NODE FILE,OUTPUT=2D','U','*END STEP']
    open(wd+'/p.inp','w').write('\n'.join(l)+'\n'); subprocess.run(['ccx','-i','p'],cwd=wd,stdout=open(wd+'/log','w'),env=dict(os.environ,OMP_NUM_THREADS='2'))
    f=[float(q.split()[3]) for q in open(wd+'/p.dat').read().split('P A R T')[0].splitlines() if re.match(r'\s+\d+\s+\S+E',q)]
    M=frd(wd+'/p.frd','DISP',3); W=np.zeros((len(f),nx+1,ny+1))
    for m in range(len(f)):
        for i in range(nx+1):
            for j in range(ny+1): W[m,i,j]=M[m][idx[2*i,2*j]][2]
    return np.array(f),W
def response(f,W,Q=25.):
    nx,ny=ne; dx,dy=Lx/nx,Ly/ny; w=np.outer(np.r_[.5,np.ones(nx-1),.5]*dx,np.r_[.5,np.ones(ny-1),.5]*dy)
    gm=(W**2*w).sum((1,2))*rhoA; W=W/np.sqrt(gm)[:,None,None]      # 모드 질량 1
    xx,yy=np.meshgrid(np.arange(nx+1)*dx,np.arange(ny+1)*dy,indexing='ij'); P=np.c_[xx.ravel(),yy.ravel()]
    R=np.sqrt(((P[:,None]-P[None])**2).sum(-1)); V=(W*w).reshape(len(f),-1)
    fr=np.geomspace(25,900,1500); df=np.gradient(fr); bw=F*(2**(1/6)-2**(-1/6)); Sp=np.interp(np.log(fr),np.log(F),np.log((2e-5*10**(L/20))**2/bw)); Sp=2*np.exp(Sp)  # 벽면 압력 2배
    J=np.array([np.einsum('mi,ij,mj->m',V,np.sinc(2*g*R/343.),V,optimize=True) for g in F]); Jf=np.array([np.interp(fr,F,J[:,m]) for m in range(len(f))])
    om=2*np.pi*fr; H2=1/(((2*np.pi*f[:,None])**2-om**2)**2+((2*np.pi*f[:,None])*om/Q)**2)
    Sq=H2*Sp*Jf; q2=(Sq*df).sum(1); a2=(Sq*om**4*df).sum(1)
    kx=np.gradient(np.gradient(W,dx,axis=1),dx,axis=1); ky=np.gradient(np.gradient(W,dy,axis=2),dy,axis=2)
    s=lambda k:3*np.sqrt((k**2*q2[:,None,None]).sum(0))*E*h/2/1e6/.91
    acc=np.sqrt((W**2*a2[:,None,None]).sum(0))/9.81; dis=3*np.sqrt((W**2*q2[:,None,None]).sum(0))*1e3
    return dict(f1=f[0],nmode=len(f),grms_max=acc.max(),grms_mean=acc.mean(),disp3s_mm=dis.max(),sig3s_x=s(kx).max(),sig3s_y=s(ky).max(),ap=float(np.sqrt((Sq*om**4).sum(0)).max()))
if __name__=='__main__':
    nm,px,py=[('8점',(.3,2.1,3.9,5.7),(.3,1.66)),('15점',(.3,1.65,3.0,4.35,5.7),(.2,.98,1.76)),('24점',(.2,1.0,1.8,2.6,3.4,4.2,5.0,5.8),(.2,.98,1.76))][int(sys.argv[1])]
    f,W=model(px,py,'/tmp/ac'+sys.argv[1]); r=response(f,W); print(nm,{k:round(float(v),2) for k,v in r.items()}); json.dump({k:float(v) for k,v in r.items()},open(f'panel_{nm}.json','w'),ensure_ascii=False)
