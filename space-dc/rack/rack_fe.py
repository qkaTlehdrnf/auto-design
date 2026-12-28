"""서버 랙 발사 해석 (CalculiX S8R). A: 지상 랙(강재 기둥 4개, 한쪽 끝 고정)  B: 발사 고정틀(양 옆 샌드위치 전단벽 + 뒤판 + 양 끝 격벽을 압력용기 고리에 고정)
좌표 m: X 랙 높이 방향 = 발사축, Y 폭, Z 깊이. 실제 랙의 내부 CAD 는 공개되지 않아 트레이는 상자 단면을 평판으로 환산함(가정)."""
import sys,os,re,json,subprocess,numpy as np
sys.path.insert(0,'/mnt/project-files/space-dc/fea'); from fe import frd,freqs
BOTH='both' in sys.argv; G=9.80665; H=2.25; W=.6; D=1.068; RV=.84
M_CT,M_SW,M_FR,M_TOT=29.,17.,185.,1580.      # Lenovo LP2527 트레이, LP2357 빈 틀, 설정 안내서 만재 1,580 kg
M_REST=M_TOT-18*M_CT-9*M_SW-M_FR              # 전원 선반, 매니폴드, NVLink 카트리지, 모선
def build(kind,wd,r=1,tw=.0008,hw=.020,hb=.03,tb=.0015,cone=.25):
    os.makedirs(wd,exist_ok=True); N={};X=[];E={}
    nx,ny,nz=60*r//2*1,8*r,12*r   # X 75 mm/r 간격
    nx=30*r
    def nid(p):
        k=tuple(np.round(p,5)+0.); 
        if k not in N: N[k]=len(X)+1; X.append(k)
        return N[k]
    def patch(st,fn,na,nb,keep=lambda i,j:True):
        P=lambda i,j:nid(fn(i/(2*na),j/(2*nb)))
        for i in range(na):
            for j in range(nb):
                if keep(i,j): a,b=2*i,2*j; E.setdefault(st if isinstance(st,str) else st(i,j),[]).append([P(a,b),P(a+2,b),P(a+2,b+2),P(a,b+2),P(a+1,b),P(a+2,b+1),P(a+1,b+2),P(a,b+1)])
    zz=lambda t:(t-.5)*D; yy=lambda t:(t-.5)*W
    post=lambda i,j:kind=='B' or j in range(r) or j>=nz-r
    for s in(-1,1): patch('WALL',lambda u,v,s=s:(u*H,s*W/2,zz(v)),nx,nz,post)
    if kind=='B': patch('BACK',lambda u,v:(u*H,yy(v),-D/2),nx,ny)
    else:
        for s in(-1,1): patch('WALL',lambda u,v,s=s:(u*H,yy(v),s*D/2),nx,ny,lambda i,j:j<r or j>=ny-r)
    for k in range(27): patch('TC' if not 9<=k<18 else 'TS',lambda u,v,k=k:((k+2)*.075,yy(u),zz(v)),ny,nz)
    for x in(0.,H): patch('END',lambda u,v,x=x:(x,yy(u),zz(v)),ny,nz)
    if kind=='B':  # 격벽: 사각 둘레 -> 원
        per=[(yy(i/(2*ny)),-D/2) for i in range(2*ny)]+[(W/2,zz(i/(2*nz))) for i in range(2*nz)]+[(-yy(i/(2*ny)),D/2) for i in range(2*ny)]+[(-W/2,-zz(i/(2*nz))) for i in range(2*nz)]; np_=len(per)
        def ring(u,v,x):
            j=int(round(v*np_))%np_; y,z=per[j]; q=np.hypot(y,z); return (x+(cone if x>1 else -cone)*u,y+(y/q*RV-y)*u,z+(z/q*RV-z)*u)
        for x in(0.,H): patch('BHD',lambda u,v,x=x:ring(u,v,x),4*r,np_//2)
    X=np.array(X)
    def area(e): e=np.array(e)[:,:4]-1; return .5*np.linalg.norm(np.cross(X[e[:,2]]-X[e[:,0]],X[e[:,3]]-X[e[:,1]]),axis=1).sum()
    sand=lambda h,t,Ei,ri:(np.sqrt(3)*h,2*t*Ei/(np.sqrt(3)*h),(2*t*ri+h*60)/(np.sqrt(3)*h),np.sqrt(3)*h/(2*t),h/(2*t))
    AL=(71e9,2800); ST=(200e9,7850)
    tray=sand(.044,.0012,60e9,0)      # 강재 상자 1.2 mm, 윗덮개 구멍과 이음을 고려해 강성 0.3배
    if kind=='B': sec=dict(WALL=sand(hw,tw,*AL),BACK=sand(hw,tw,*AL),END=sand(.03,.0015,*AL),BHD=sand(hb,tb,*AL),TC=tray,TS=tray)
    else: sec=dict(WALL=(.002,200e9,7850,1.,1.),END=(.004,200e9,7850,1.,1.),TC=tray,TS=tray)
    A={k:area(e) for k,e in E.items()}; own={k:sec[k][2]*sec[k][0]*A[k] for k in E}
    add={k:0. for k in E}; add['TC']=18*M_CT-own['TC']; add['TS']=9*M_SW-own['TS']
    rest=M_REST+(M_FR-sum(own[k] for k in('WALL','END')) if kind=='A' else .5*M_FR)   # B: 지상 틀의 절반(레일, 걸쇠)만 남김
    add['WALL']+=rest
    l=['*NODE,NSET=NALL']+[f'{i+1},{p[0]:.6f},{p[1]:.6f},{p[2]:.6f}' for i,p in enumerate(X)]; n=0
    for k,e in E.items():
        l.append(f'*ELEMENT,TYPE=S8R,ELSET={k}')
        for q in e: n+=1; l.append(f'{n},'+','.join(map(str,q)))
    m=0
    for k in E:
        t,Em,ro,_,_=sec[k]; ro=ro+add[k]/A[k]/t; m+=ro*t*A[k]
        l+=[f'*MATERIAL,NAME=M{k}','*ELASTIC',f'{Em:.5e},.33','*DENSITY',f'{ro:.5e}',f'*SHELL SECTION,ELSET={k},MATERIAL=M{k}',f'{t:.6f}']
    base=[i+1 for i,p in enumerate(X) if (abs(np.hypot(p[1],p[2])-RV)<1e-4 if kind=='B' else ((p[0]<1e-6 or (BOTH and p[0]>H-1e-6)) and abs(p[1])>W/2-W/ny-1e-6 and abs(p[2])>D/2-D/nz-1e-6))]
    l+=['*NSET,NSET=BASE']+[f'{b},' for b in base]+['*BOUNDARY','BASE,1,3','*ELSET,ELSET=EALL']+[f'{k},' for k in E]
    open(wd+'/m.inc','w').write('\n'.join(l)+'\n'); return dict(nel=n,nnode=len(X),mass=float(m),own={k:float(v) for k,v in own.items()}),E,sec
def solve(kind,g,wd,**kw):
    info,E,sec=build(kind,wd,**kw)
    J={'modal':'*STEP\n*FREQUENCY\n30\n*NODE FILE,OUTPUT=2D\nU\n*END STEP\n'}
    pr=''.join(f'*EL PRINT,ELSET={k},FREQUENCY=1\nS\n' for k in E)
    for nm,v in g.items():
        a=np.linalg.norm(v); J[nm]=f'*STEP\n*STATIC\n*DLOAD\nEALL,GRAV,{a*G:.5f},{v[0]/a:.6f},{v[1]/a:.6f},{v[2]/a:.6f}\n*NODE FILE,OUTPUT=2D\nU\n{pr}*END STEP\n'
    for k,v in J.items(): open(f'{wd}/{k}.inp','w').write('*INCLUDE,INPUT=m.inc\n'+v)
    [subprocess.run(['ccx','-i',k],cwd=wd,stdout=open(f'{wd}/{k}.log','w'),env=dict(os.environ,OMP_NUM_THREADS='4')) for k in J]
    f,rows=freqs(wd); R=dict(info=info,f=f,eff=(rows[:,1:4]/info['mass']).tolist())
    for nm in g:
        S={};cur=None
        for q in open(f'{wd}/{nm}.dat'):
            if 'stresses' in q: cur=q.split('for set')[1].split()[0]; S[cur]=[]
            elif cur and q.strip(): S[cur].append([float(x) for x in q.split()[:8]])
        o={}
        for k,v in S.items():
            v=np.array(v); c=int(v[:,1].max()); s=v[:,2:].reshape(-1,c,6); b,t=s[:,:c//2],s[:,c//2:]; mm,bb=(b+t)/2,(t-b)/2*np.sqrt(3); q=0
            for sg in(1,-1): z=mm*sec[k][3]+sg*bb*sec[k][4]; q=max(q,np.sqrt(.5*((z[...,0]-z[...,1])**2+(z[...,1]-z[...,2])**2+(z[...,2]-z[...,0])**2)+3*(z[...,3:]**2).sum(-1)).max()/1e6)
            o[k]=float(q)
        u=frd(f'{wd}/{nm}.frd','DISP',3)[-1]; R[nm]=dict(vm_MPa=o,umax_mm=1e3*max(np.linalg.norm(x) for x in u.values()))
    return R
if __name__=='__main__':
    kind=sys.argv[1]; r=int(sys.argv[2]); kw=json.loads(sys.argv[3]) if len(sys.argv)>3 and sys.argv[3][0]=='{' else {}
    g=dict(axial=(1.,0,0),latY=(0,1.,0),latZ=(0,0,1.))   # 단위 하중 1 g, 나중에 배수
    R=solve(kind,g,f'/tmp/rk{kind}{r}',r=r,**kw); print(kind,r,kw,R['info']['nel'],round(R['info']['mass']),np.round(R['f'][:8],1)); e=np.array(R['eff']); print(np.round(e[(e>.05).any(1)],2)); [print(k,{a:round(b,1) for a,b in R[k]['vm_MPa'].items()},round(R[k]['umax_mm'],3)) for k in g]
    json.dump(R,open(f'/mnt/project-files/space-dc/rack/rack_{kind}{"both" if BOTH else ""}_r{r}.json','w'),indent=1)
