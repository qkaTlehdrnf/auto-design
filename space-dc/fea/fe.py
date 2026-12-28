"""수납(발사) 상태 1차 구조 r1 (원통 CFRP 샌드위치): S8R 쉘 모델 생성 -> CalculiX. 발사축=X, 태양 쪽 끝(x=0 쪽)이 어댑터(2,624 mm 링)."""
import sys,re,subprocess,os,json,numpy as np
G=9.80665
def build(nt=96,dx=.1,des=None,wd='/tmp/fe',name='bus'):
    d=dict(h=.030,tf=.0015,tf_lo=.0040,h_dk=.080,tf_dk=.0020,t_v=.010,cone=.6,h_c=.020,tf_c=.0010,tf_ad=.0040,h_ad=.040); d.update(des or {})
    H=1.2; Rv=.85; Rr=1.312
    N={};X=[]
    def nid(p):
        k=tuple(np.round(p,6)+0.0)
        if k not in N: N[k]=len(X)+1; X.append(k)
        return N[k]
    ths=np.arange(2*nt)/(2*nt)*2*np.pi+np.pi/4
    circ=lambda r:np.c_[r*np.cos(ths),r*np.sin(ths)]; sq=circ(H)
    E={}
    def add(st,P):  # P[i][j] half-step grid: i=2*ne+1, j periodic 2nt ; st(ie,je)->set name
        ne=(len(P)-1)//2
        for i in range(ne):
            for j in range(nt):
                a,b,c=2*i,2*i+1,2*i+2; p,q,r=2*j,2*j+1,(2*j+2)%(2*nt)
                ids=[nid(P[a][p]),nid(P[a][r]),nid(P[c][r]),nid(P[c][p]),nid(P[a][q]),nid(P[b][r]),nid(P[c][q]),nid(P[b][p])]
                E.setdefault(st(i,j),[]).append(ids)
    def ruled(A,xa,B,xb,ne):
        t=np.linspace(0,1,2*ne+1); return [[(xa+(xb-xa)*k,*(A[j]*(1-k)+B[j]*k)) for j in range(2*nt)] for k in t]
    decks=[-.3,-1.9,-4.9,-6.2,-7.6]
    for a,b in zip(decks[:-1],decks[1:]):
        ne=max(2,round(abs(b-a)/dx)); xs=np.linspace(a,b,ne+1)
        def st(i,j,ne=ne,a=a):
            face='Z' if (j//(nt//4))%2==0 else 'Y'
            nm='LO' if a>-4.0 else 'SD'
            hold='H' if (i==0 or i==ne-1) else ''
            return nm+face+hold
        add(st,ruled(sq,a,sq,b,ne))
    for k,x in enumerate(decks):
        rin=Rv if x in(-1.9,-4.9) else .35
        add(lambda i,j,k=k:f'DK{k}',ruled(circ(rin),x,sq,x,max(3,round((1.2-rin)/dx))))
    if d.get('cone'):   # r4: 압력용기 양 끝 고리 -> 몸통을 잇는 원뿔 지지대
        for xa,xb in((-1.9,-1.9-d['cone']),(-4.9,-4.9+d['cone'])): add(lambda i,j:'CON',ruled(circ(Rv),xa,sq,xb,6))
    add(lambda i,j:'VES',ruled(circ(Rv),-1.9,circ(Rv),-4.9,round(3/dx)))
    add(lambda i,j:'ADP',ruled(sq,-.3,circ(Rr),.25,round(.6/dx)))
    X=np.array(X); os.makedirs(wd,exist_ok=True)
    def area(els):
        e=np.array(els)[:,:4]-1; return .5*np.linalg.norm(np.cross(X[e[:,2]]-X[e[:,0]],X[e[:,3]]-X[e[:,1]]),axis=1).sum()
    # 비구조 질량 (여유 포함, sizing.json)
    S={n:m*(1+c) for n,m,c in json.load(open('/mnt/project-files/space-dc/calc/sizing.json'))['mass']['items']}
    g=lambda k:sum(v for n,v in S.items() if k in n)
    mz=json.load(open('/mnt/project-files/space-dc/calc/sizing.json'))['mass']
    add_m={'Y':g('방열 패널')+g('전개기구'),'Z':g('날개 4장')+g('날개 회전')+g('봉지'),'VES':g('연산 랙')+g('압력용기')+g('고정틀'),
     'DK0':0,'DK1':g('전력변환')+g('배터리'),'DK2':g('펌프')+mz['prop_EP']+g('전기추진'),'DK3':g('자세제어')+mz['prop_chem']+g('화학'),'DK4':g('레이저'),'ALL':g('배선')+g('1차 구조')-954}
    Al=dict(E=100e9,nu=.33,rho=1600)  # CFRP 준등방 (M55J급), 면재
    def sand(h,tf,core=50):
        t=np.sqrt(3)*h; return t,2*tf*Al['E']/t,(2*tf*Al['rho']+h*core+.6)/t
    lines=['*HEADING','stowed bus','*NODE,NSET=NALL']+[f'{i+1},{p[0]:.6f},{p[1]:.6f},{p[2]:.6f}' for i,p in enumerate(X)]
    # CalculiX 쉘은 재료축을 면에 투영하고 3 = 법선으로 잡음(시험으로 확인). 면내 G12, 심재 G13=G23. 심재 전단 200 MPa (Al 하니컴 50 kg/m3, L/W 평균보다 낮게)
    lines+=['*ORIENTATION,NAME=OD,SYSTEM=RECTANGULAR','1.,0.,0.,0.,1.,0.','*ORIENTATION,NAME=OC,SYSTEM=CYLINDRICAL','0.,0.,0.,1.,0.,0.']
    Gs=lambda k: 200e6*1.2/np.sqrt(3)
    n=0; sets={}
    for k,els in E.items():
        lines.append(f'*ELEMENT,TYPE=S8R,ELSET={k}')
        for e in els: n+=1; lines.append(f'{n},'+','.join(map(str,e)))
        sets[k]=(n-len(els)+1,n)
    AH={f:sum(area(E[k]) for k in E if k.endswith(f+'H')) for f in 'YZ'}; Atot=sum(area(v) for v in E.values()); mstr=0;mtot=0; fac={}
    for k,els in E.items():
        A=area(els)
        if k[:2]=='SD': t,Em,r=sand(d['h'],d['tf']); fac[k]=(t/(2*d['tf']),d['h']/(2*d['tf']))
        elif k[:2]=='LO': t,Em,r=sand(d['h'],d['tf_lo']); fac[k]=(t/(2*d['tf_lo']),d['h']/(2*d['tf_lo']))
        elif k[:2]=='DK': t,Em,r=sand(d['h_dk'],d['tf_dk']); fac[k]=(t/(2*d['tf_dk']),d['h_dk']/(2*d['tf_dk']))
        elif k=='CON': t,Em,r=sand(d['h_c'],d['tf_c']); fac[k]=(t/(2*d['tf_c']),d['h_c']/(2*d['tf_c']))
        elif k=='ADP': t,Em,r=sand(d['h_ad'],d['tf_ad']); fac[k]=(t/(2*d['tf_ad']),d['h_ad']/(2*d['tf_ad']))
        else: t,Em,r=d['t_v'],70e9,2700; fac[k]=(1.,1.)
        mstr+=0 if k=='VES' else r*t*A
        ns=add_m['ALL']/Atot
        if k.endswith('H'): ns+=add_m[k[2]]/AH[k[2]]
        if k in add_m: ns+=add_m[k]/A - (2700*d['t_v'] if k=='VES' else 0)
        rr=r+ns/t; mtot+=rr*t*A
        lines+=[f'*MATERIAL,NAME=M{k}','*ELASTIC' if k=='VES' else '*ELASTIC,TYPE=ENGINEERING CONSTANTS',*([f'{Em:.6e},.33'] if k=='VES' else [f'{Em:.5e},{Em:.5e},{Em:.5e},0.33,0.33,0.33,{Em/2.66:.5e},{Gs(k):.5e}',f'{Gs(k):.5e},293.']),'*DENSITY',f'{rr:.5e}',f'*SHELL SECTION,ELSET={k},MATERIAL=M{k}'+('' if k=='VES' else ',ORIENTATION='+('OD' if k[:2]=='DK' else 'OC')),f'{t:.6f}']
    base=[i+1 for i,p in enumerate(X) if abs(p[0]-.25)<1e-6]
    lines+=['*NSET,NSET=BASE']+[f'{i},' for i in base]+['*ELSET,ELSET=EALL']+[f'{k},' for k in E]
    lines+=['*BOUNDARY','BASE,1,6']
    open(f'{wd}/model.inc','w').write('\n'.join(lines)+'\n')
    out='*NODE FILE,OUTPUT=2D\nU\n'+''.join(f'*EL PRINT,ELSET={k},FREQUENCY=1\nS\n' for k in E)
    # 발사 가속: 앞쪽(-X)으로 올라감 -> 관성력 +X
    lc={'Y':(6*G,2*G,0),'Z':(6*G,0,2*G)}
    def grav(v): a=np.linalg.norm(v); return f'EALL,GRAV,{a:.5f},{v[0]/a:.6f},{v[1]/a:.6f},{v[2]/a:.6f}'
    J={'modal':'*STEP\n*FREQUENCY\n120\n*NODE FILE,OUTPUT=2D\nU\n*END STEP\n'}
    for k,v in lc.items(): J['st'+k]=f'*STEP\n*STATIC\n*DLOAD\n{grav(v)}\n{out}*END STEP\n'
    J['buck']=f'*STEP\n*BUCKLE\n3\n*DLOAD\n{grav(lc["Y"])}\n*NODE FILE,OUTPUT=2D\nU\n*END STEP\n'
    for k,v in J.items(): open(f'{wd}/{k}.inp','w').write('*INCLUDE,INPUT=model.inc\n'+v)
    return dict(nnode=len(X),nel=n,m_struct=mstr,m_total=mtot),X,E,sets,fac
def run(wd,jobs):
    env=dict(os.environ,OMP_NUM_THREADS='1'); ps=[(j,subprocess.Popen(['ccx','-i',j],cwd=wd,env=env,stdout=open(f'{wd}/{j}.log','w'))) for j in jobs]
    [p.wait() for _,p in ps]
def frd(fn,key,nv):
    """마지막 블록 -> {node:vals}"""
    blk=[];cur=None
    for l in open(fn):
        if l.startswith(' -4'): cur={} if l.split()[1]==key else None; 
        elif l.startswith(' -1') and cur is not None: cur[int(l[3:13])]=[float(l[13+12*i:25+12*i]) for i in range(nv)]
        elif l.startswith(' -3') and cur is not None: blk.append(cur); cur=None
    return blk
def freqs(wd):
    t=open(f'{wd}/modal.dat').read(); a,_,b=t.partition('P A R T I C I P A T I O N'); 
    f=[float(l.split()[3]) for l in a.splitlines() if re.match(r'\s+\d+\s+\S+E',l)]
    b=b.partition('E F F E C T I V E')[2]; rows=[list(map(float,l.split())) for l in b.splitlines() if re.match(r'\s+\d+\s+\S+E',l)]
    tot=[float(x) for x in b.split('TOTAL')[-1].split()[:6]] if 'TOTAL' in b else None
    return f,np.array(rows)
def stress(wd,j,E,sets,fac):
    """적분점 응력을 막(평균)과 굽힘(차이)으로 나눠 면재 응력 = 막*t/2tf + 굽힘*h/2tf, 두 면 중 큰 값 (von Mises, MPa)"""
    D={};cur=None
    for l in open(f'{wd}/{j}.dat'):
        if 'stresses' in l: cur=l.split('for set')[1].split()[0]; D[cur]=[]
        elif 'displ' in l: cur=None
        elif cur and l.strip(): D[cur].append([float(x) for x in l.split()[:8]])
    r={}
    for k,v in D.items():
        g=k[:2] if k[:2] in('SD','LO') else k
        v=np.array(v); n=int(v[:,1].max()); S=v[:,2:].reshape(-1,n,6); bot,top=S[:,:n//2],S[:,n//2:]
        m,b=(bot+top)/2,(top-bot)/2*np.sqrt(3); fm,fb=fac[k]; out=0
        for sg in(1,-1):
            q=m*fm+sg*b*fb; vm=np.sqrt(.5*((q[...,0]-q[...,1])**2+(q[...,1]-q[...,2])**2+(q[...,2]-q[...,0])**2)+3*(q[...,3:]**2).sum(-1)); out=max(out,vm.max()/1e6)
        r[g]=max(r.get(g,0),float(out))
    u=frd(f'{wd}/{j}.frd','DISP',3)[-1]
    return r,1e3*max(np.linalg.norm(x) for x in u.values())
if __name__=='__main__':
    nt=int(sys.argv[1]); dx=float(sys.argv[2]); des=json.loads(sys.argv[3]) if len(sys.argv)>3 else {}; wd=sys.argv[4] if len(sys.argv)>4 else '/tmp/fe'
    info,X,E,sets,fac=build(nt,dx,des,wd); print(info); run(wd,['modal','stY','stZ','buck'] if '-q' not in sys.argv else ['modal'])
    f,rows=freqs(wd); print('Hz',np.round(f[:12],2)); 
    if len(rows): print('유효질량 비 (x,y,z)\n',np.round(rows[:20,1:4]/info['m_total'],3))
    R=dict(info=info,design=des,f=f,eff=(rows[:,1:4]/info['m_total']).tolist())
    if '-q' in sys.argv: sys.exit()
    for j in('stY','stZ'): r,u=stress(wd,j,E,sets,fac); print(j,{k:round(v,1) for k,v in r.items()},'umax mm',round(u,2)); R[j]=dict(vm=r,u=u)
    b=[float(l.split()[1]) for l in open(f'{wd}/buck.dat') if re.match(r'\s+\d+\s+\S+E',l)]; print('좌굴 배수',b); R['buckling']=b
    json.dump(R,open(f'{wd}/result.json','w'),indent=1)
