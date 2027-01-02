"""외장 고유 진동: 세탁기 혼자, 위에 건조기(약 62 kg 어림)를 쌓은 상태. CalculiX S6 셸 + 질량. 현가 위 묶음은 2.7 Hz 로 끊겨 있어 뺌(스프링 걸이에 질량 없음)."""
import gmsh,numpy as np,sys,os,subprocess,re,json
HH=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HH+'/..']; from spec import *
def go(tag,stack,t_side=.8,bead=True,kf=4e2,gus=True,hat=2,rb=8,sb=6):
    gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); o=gmsh.model.occ
    x0,x1,y0,y1,z0,z1=.4,599.6,1.5,598.6,21,849
    def rect(a,b,c,d): p=[o.addPoint(*q) for q in(a,b,c,d)]; l=[o.addLine(p[i],p[(i+1)%4]) for i in range(4)]; return o.addPlaneSurface([o.addCurveLoop(l)])
    G={}
    G['side']=[rect((x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)) for x in(x0,x1)]
    f=rect((x0,y0,162.6),(x1,y0,162.6),(x1,y0,776.9),(x0,y0,776.9)); d=o.addDisk(CX,y0,CZ,196,196); o.rotate([(2,d)],CX,y0,CZ,1,0,0,np.pi/2); G['front']=[o.cut([(2,f)],[(2,d)])[0][0][1]]
    G['rear']=[rect((x0,y1,48),(x1,y1,48),(x1,y1,845),(x0,y1,845))]; G['base']=[rect((x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0))]; G['top']=[rect((x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1))]
    G['rail']=[rect((x0,16,792),(x1,16,792),(x1,16,838),(x0,16,838)),rect((x0,576,780),(x1,576,780),(x1,576,838),(x0,576,838)),rect((x0,16,838),(x1,16,838),(x1,44,838),(x0,44,838)),rect((x0,548,838),(x1,548,838),(x1,576,838),(x0,576,838))]
    fl=[]
    for x,s in((x0,1),(x1,-1)): fl+=[rect((x,y0,z0),(x+14*s,y0,z0),(x+14*s,y0,770),(x,y0,770)),rect((x,y1,z0),(x+14*s,y1,z0),(x+14*s,y1,845),(x,y1,845)),rect((x,45,812),(x+30*s,45,812),(x+30*s,574,812),(x,574,812))]
    if bead:   # 눌림을 높이 h 의 선 리브로
        for x,s in((x0,1),(x1,-1)):
            for y in(150,300,450): fl.append(rect((x,y,80),(x+sb*s,y,80),(x+sb*s,y,780),(x,y,780)))
        for x in(150,300,450): fl.append(rect((x,y1,80),(x,y1-rb,80),(x,y1-rb,760),(x,y1,760)))
    fl+=[rect((x0,y0,z0),(x1,y0,z0),(x1,y0,46),(x0,y0,46)),rect((x0,y1,z0),(x1,y1,z0),(x1,y1,48),(x0,y1,48))]
    if hat: fl+=[rect((x0,576,838),(x1,576,838),(x1,y1,838),(x0,y1,838)),*[rect((a,y0,46),(a+17,y0,46),(a+17,y0,162.6),(a,y0,162.6)) for a in (66,403)]]   # 뒤 가로대의 뒷판 닿는 턱, 앞판 다리 둘
    if gus:
        for fx in(45,555):
            for fy in(45,555):
                xs=(x0,88) if fx<300 else (512,x1); ys=(y0,88) if fy<300 else (512,y1); yr=fy+(18 if fy<300 else -18); xr=fx+(18 if fx<300 else -18)
                fl+=[rect((xs[0],yr,z0),(xs[1],yr,z0),(xs[1],yr,45),(xs[0],yr,45)),rect((xr,ys[0],z0),(xr,ys[1],z0),(xr,ys[1],45),(xr,ys[0],45))]
        def tube(r,ya,yb): c=o.addCircle(CX,0,CZ,r); o.rotate([(1,c)],CX,0,CZ,1,0,0,np.pi/2); o.translate([(1,c)],0,ya,0); return [t for d,t in o.extrude([(1,c)],0,yb-ya,0) if d==2]
    if hat:   # 4차: 문 구멍 골 벽 (깊이 15), 접착 모자 보강대 둘 (높이 10), 경첩 보강 상자
        fl+=tube(196,y0,y0+15)
        for za,zb,xa in ((180,210,20),(736,766,146)):
            fl+=[rect((xa,y0,z),(584,y0,z),(584,y0+10,z),(xa,y0+10,z)) for z in (za,zb)]+[rect((xa,y0+10,za),(584,y0+10,za),(584,y0+10,zb),(xa,y0+10,zb))]
    if hat>1: fl+=[rect((x0+16,y0,776.9),(584,y0,776.9),(584,y0+4,776.9),(x0+16,y0+4,776.9))]+[rect((x+d,110,z0),(x+d,490,z0),(x+d,490,z0+6),(x+d,110,z0+6)) for x in (180,300,420) for d in (-10,10)]+[rect((x-10,110,z0+6),(x+10,110,z0+6),(x+10,490,z0+6),(x-10,490,z0+6)) for x in (180,300,420)]
    G['fl']=fl; allt=[(2,t) for v in G.values() for t in v]; names=[k for k,v in G.items() for t in v]
    _,mp=o.fragment(allt,[]); o.synchronize()
    gmsh.option.setNumber('Mesh.MeshSizeMax',float(os.environ.get('MS','14'))); gmsh.option.setNumber('Mesh.ElementOrder',2); gmsh.option.setNumber('Mesh.SecondOrderLinear',1); gmsh.model.mesh.generate(2); gmsh.model.mesh.removeDuplicateNodes()
    nt,nc,_=gmsh.model.mesh.getNodes(); X=dict(zip(nt.astype(int),nc.reshape(-1,3))); T=dict(side=t_side,front=.8,rear=.8,base=1.2,top=1.0,rail=1.2,fl=.8+.0)
    L=[];eid=1;used=set();done=set(); sec={}
    for nm,ps in zip(names,mp):
        for _,t in ps:
            if t in done: continue
            done.add(t); ty,_,n=gmsh.model.mesh.getElements(2,t)
            for i,k in enumerate(ty):
                if k!=9: continue
                e=n[i].reshape(-1,6).astype(int); L.append(f'*ELEMENT,TYPE=S6,ELSET=E{nm}'); sec[nm]=1
                for q in e: L.append('%d,'%eid+','.join(map(str,q))); eid+=1
                used|=set(e.ravel())
    gmsh.finalize(); ids=np.array(sorted(used)); P=np.array([X[i] for i in ids]); near=lambda p:int(ids[np.linalg.norm(P-p,axis=1).argmin()])
    N=['*NODE']+['%d,%.6g,%.6g,%.6g'%(i,*X[i]) for i in ids]; nn=int(ids.max())+1; post=[]
    ft=[near((x,y,z0)) for x in(45,555) for y in(45,555)]
    for i,n in enumerate(ft):
        for dof,k in((1,kf*.5),(2,kf*.5),(3,kf*2)): post+=[f'*ELEMENT,TYPE=SPRING1,ELSET=SF{dof}',f'{eid},{n}']; eid+=1
    for dof,k in((1,kf*.5),(2,kf*.5),(3,kf*2)): post+=[f'*SPRING,ELSET=SF{dof}',str(dof),f'{k}']
    if stack:   # 건조기 = 강체 질량 62 kg (중심 높이 850+380), 키트 네 점에 강체 묶음
        N+=['%d,300,310,1230'%nn,'%d,300,310,1230'%(nn+1)]; cn=[]
        for x in(30,570):
            for y in(40,560): cn.append(near((x,y,z1)))
        post+=['*NSET,NSET=NK']+[f'{c},' for c in cn]+[f'*RIGID BODY,NSET=NK,REF NODE={nn},ROT NODE={nn+1}',f'*ELEMENT,TYPE=MASS,ELSET=EM',f'{eid},{nn}','*MASS,ELSET=EM','0.062']; eid+=1
    S=[x for k in sec for x in(f'*SHELL SECTION,ELSET=E{k},MATERIAL=ST',f'{T[k]}')]
    open(f'{HH}/{tag}.inp','w').write('\n'.join(N+L+['*MATERIAL,NAME=ST','*ELASTIC','206000,0.3','*DENSITY','7.85E-9']+S+post+['*STEP','*FREQUENCY','14','*NODE FILE,OUTPUT=2D','U','*END STEP'])+'\n')
    subprocess.run(['ccx',tag],cwd=HH,stdout=open(f'{HH}/{tag}.log','w'),timeout=400,env=dict(os.environ,OMP_NUM_THREADS='2'))
    d=open(f'{HH}/{tag}.dat').read(); fr=[];  blk=d.split('P A R T I C I P A T I O N')
    for l in blk[0].split('\n'):
        w=l.split()
        if len(w)==5 and w[0].isdigit(): fr.append(float(w[3]))
    eff=[]; m=re.search(r'E F F E C T I V E   M O D A L   M A S S(.*?)T O T A L',d,re.S)
    if m:
        for l in m[1].split('\n'):
            w=l.split()
            if len(w)==7 and w[0].isdigit(): eff.append([float(v) for v in w[1:4]])
    tot=np.sum(eff,0) if eff else 1
    print(tag,'마디',len(ids)); [print('  %2d %.1f Hz'%(i+1,f),'유효질량 비',np.round(np.array(e)/tot,2)) for i,(f,e) in enumerate(zip(fr,eff))]
    return fr,(np.array(eff)/tot).round(3).tolist()
if __name__=='__main__':
    R={}; 
    for tag,a in [q for q in(('cab_alone',dict(stack=False)),('cab_stack',dict(stack=True))) if q[0] in sys.argv[1]]: R[tag]=go(tag,**a)
    json.dump(R,open(HH+'/'+sys.argv[1]+'.json','w'),ensure_ascii=False)
