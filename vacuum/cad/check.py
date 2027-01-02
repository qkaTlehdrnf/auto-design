"""조립 검사: python3 check.py out -> out/check.json. 간섭, 덩이 수, 나사 물림, 빼는 길(컵·서랍·배터리·윗뚜껑·롤), 도는 부품 틈, 닿음 그래프."""
import cadquery as cq, json, sys, os, itertools, math
from concurrent.futures import ProcessPoolExecutor
O=sys.argv[1]; J=json.load(open(O+'/parts.json')); R={r['name']:r for r in J['parts']}; S={}
def L(n):
    if n not in S: S[n]=cq.importers.importStep(f'{O}/parts/{n}.step').val()
    return S[n]
def bbo(a,b,m=0): return all(a[i]-m<b[i+1] and b[i]-m<a[i+1] for i in (0,2,4))
def vol(a,b):
    try: return a.intersect(b).Volume()
    except Exception: return -1
def pair(t):
    a,b=t; v=vol(L(a),L(b)); d=0 if v>.01 else L(a).distance(L(b)); return a,b,round(v,2),round(d,3)
def gap(t):   # STL 거리 (스플라인 덮개는 B-rep 거리가 몇 분씩 걸림; 8판 B-rep 값 임펠러-덮개 0.25 에 STL 0.24)
    import pyvista as pv, numpy as np
    A,B=(pv.read(f'{O}/parts/{n}.stl') for n in t); r=[]
    for X,Y in((A,B),(B,A)):
        bb=Y.bounds; P=X.subdivide(1).points if X.n_cells<60000 else X.points
        P=P[np.all([(P[:,i]>bb[2*i]-5)&(P[:,i]<bb[2*i+1]+5) for i in range(3)],0)]
        if len(P): r.append(np.abs(pv.PolyData(P).compute_implicit_distance(Y)['implicit_distance']).min())
    return round(float(min(r)),2)
def screw(s):
    HD={'rear':'rear_R' if s['at'][1]<0 else 'rear_L'}; s['head']=HD.get(s['head'],s['head'])
    v=cq.Vector(*s['dir']); c=cq.Solid.makeCylinder(1.45,s['L'],cq.Vector(*s['at']),v).cut(cq.Solid.makeCylinder(1.25,s['L'],cq.Vector(*s['at']),v))
    a=math.pi*(1.45**2-1.25**2); real=vol(c,L(s['thread']))/a; hv=vol(c,L(s['head']))/a
    return dict(id=s['id'],물림_mm=round(real,1),머리부품_나사산걸림_mm=round(hv,1),합격=real>=6.0 and hv<.3)
def lumps(n):   # 한 부품 안의 떨어진 덩이마다 다른 부품에 닿는지 (생산기술 12판 지적)
    o=[]
    for k,q in enumerate(L(n).Solids()):
        b=q.BoundingBox(); b=[b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax]
        if not any(x!=n and bbo(b,R[x]['bb'],.3) and q.distance(L(x))<=.06 for x in R): o.append((n,k,[round(v) for v in q.Center().toTuple()]))
    return o
def driver(a):   # 이음 나사 드라이버 (지름 4) 가 밖에서 곧게 들어가는 길: 앞 조각과 띠만 뗀 상태
    u=cq.Vector(math.cos(math.radians(a)),math.sin(math.radians(a)),0); d=cq.Solid.makeCylinder(2.0,120,cq.Vector(0,0,54.6)+u*53.9,u); o=[]
    for n in R:
        if n in('neck_cover','belt_front','wire_belt_L','wire_belt_R'): continue
        bb=d.BoundingBox(); v=vol(d,L(n)) if bbo([bb.xmin,bb.xmax,bb.ymin,bb.ymax,bb.zmin,bb.zmax],R[n]['bb']) else 0
        if v>.05 or v<0: o.append((n,round(v,1)))
    return a,o
def sweep(t):
    grp,vec,n,step,rot=t; worst=[]; 
    oth=[k for k in R if k not in grp]; Y=lambda x,z:(cq.Vector(x,0,z),cq.Vector(x,1,z))
    REL={'batt_latch':(-132,99.3,5.4),'cup_latch':(-56.9,-11,-8.0),'wand_latch':(95+58,25-17.9,2.4),'wand_latch_low':(827.4+95-95-58,25+17.9,2.4)}      # 22판: 걸쇠를 누른 모양 (지레로 돌림)
    for i in range(1,n+1):
        for g in grp:
            m=L(g)
            if rot: m=m.rotate(cq.Vector(0,0,0),cq.Vector(0,0,1),rot)
            if g in REL and grp!=['x']: m=m.rotate(*Y(*REL[g][:2]),REL[g][2])
            if 'cup' in grp:      # 뒤를 내려 기울인 뒤 (앞 걸이를 축으로) 뒤·아래로
                m=m.rotate(*Y(55,-4),-min(i,8)*.5).translate(cq.Vector(-.035*min(i,8),0,0))
                if i>8: m=m.translate(cq.Vector(-min(i-8,4)*1.5,0,-max(0,i-12)*8))
                m=m.moved(cq.Location())
            if 'cup' not in grp: m=m.translate(cq.Vector(*(vec[i-1] if isinstance(vec[0],tuple) else [v*step*i for v in vec])))
            bb=m.BoundingBox(); bb=[bb.xmin,bb.xmax,bb.ymin,bb.ymax,bb.zmin,bb.zmax]
            for o in oth:
                if bbo(bb,R[o]['bb']):
                    v=vol(m,L(o)); 
                    if v>.05 or v<0: worst.append((g,o,i*step,round(v,1)))
    return worst
def term():      # 14판: 모터 선 단자 하나 (8 x 2.4 x 2.0) 가 모터 위에서 통 벽을 넘어 내려와 몸통 구멍으로 나가는 길 (배기 필터·고무 뺌, 손잡이 60 뒤)
    skip={'hepa','top_cap','motor_leads','lead_grommet','harness','ctrl_pcb','pcb_conn','pcb_conn_m','rear_L','rear_R','terminal'}|{n for n in R if R[n]['grp']=='배터리'}; o=[]
    V=[(-31,160),(-38,160)]+[(-41,z) for z in range(156,122,-4)]; B=[(x,0,z,90) for x,z in V]+[(x,0,120.6,0) for x in (-41,-44,-47,-50,-53,-56,-59,-62)]
    for x,y,z,v in B:
        q=cq.Workplane().box(*((2.0,2.4,8) if v else (8,2.4,2.0))).translate((x,y,z)).val(); b=q.BoundingBox(); b=[b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax]
        for n in R:
            if n not in skip and bbo(b,R[n]['bb']):
                w=vol(q,L(n))
                if w>.05 or w<0: o.append((n,(x,z),round(w,2)))
    return o
CUP=['cup_latch','cup','cup_seal','flap','flap_seal','hinge_pin','latch_pin','latch_spring','tube_seal']
if __name__=='__main__':
    ns=list(R); prs=[(a,b) for a,b in itertools.combinations(ns,2) if bbo(R[a]['bb'],R[b]['bb'],.5)]
    if len(sys.argv)>2:      # 고친 부품만 빠르게
        ch=set(sys.argv[2].split(',')); prs=[p for p in prs if ch&set(p)]
    sw={'먼지컵 (걸쇠 누르고 뒤를 4도 내린 뒤 뒤로 6, 아래로)':(CUP,(0,0,-1),24,1,0),
        '필터 서랍 +Y':(['filter_drawer','pre_filter','filter_seal','filter_seal_b'],(0,1,0),12,8,0),
        '배터리 뒤로 (걸쇠 누르고)':([n for n in ns if R[n]['grp']=='배터리'],(-1,0,0),24,4,0),'봉을 본체에서 (걸쇠 누르고)':([n for n in ns if R[n]['grp'] in('봉','바닥헤드')],(1,0,0),12,4,0),'바닥 헤드를 봉에서 (걸쇠 누르고)':([n for n in ns if R[n]['grp']=='바닥헤드'],(1,0,0),12,4,0),
        '윗뚜껑 위로(돌린 뒤)':(['top_cap'],(0,0,1),4,4,20),'배기 필터 위로(뚜껑 뺌)':(['hepa'],(0,0,1),8,7,0),
        '망 통 아래로(컵 뺌, 60도 돌림)':(['shroud_core','shroud_mesh'],(0,0,-1),12,8,60)}
    if len(sys.argv)>2: sw={}
    PK=['cone_pack','plug_seal_plug','plug_seal_plate','vf_plate','cone_seal']+[n for n in ns if n.startswith('vf_plug')]; HD_=['head','neck','neck_glue','neck_cover','belt_front','socket_contact','wire_belt_L','wire_belt_R','harness','harness_front','harness_tip','motor_leads','head_seal','tip_seal','shroud_core','shroud_mesh','cup','cup_latch','latch_pin','latch_spring','wand_tube']
    sw['콘 묶음 밑으로 (머리 떼고)']=(PK,(0,0,-1),12,8,0)
    sw['목 앞으로 (접착 전, 봉 없이)']=(['neck'],(1,0,0),12,8,0); sw['배선 띠 왼쪽 옆으로']=(['wire_belt_L'],(0,1,0),22,3,0); sw['배선 띠 오른쪽 옆으로']=(['wire_belt_R'],(0,-1,0),22,3,0)
    BSK=['neck_cover','belt_front','wire_belt_L','wire_belt_R','harness','harness_front','harness_tip']; sw['앞 접점과 전선 끝 (뒤로 10, 2.4 들고 뒤로 32, 수리)']=(['socket_contact','harness_tip'],tuple([(-2.*k,0,0) for k in range(1,6)]+[(-10.1,0,1.2),(-10.1,0,2.45)]+[(-10.-2*k,0,2.45) for k in range(1,12)]),18,1,0); sw['앞 조각 위로 (수리)']=(['neck_cover','belt_front'],(0,0,1),12,3,0)
    skip={'콘 묶음 밑으로 (머리 떼고)':HD_+[n for n in ns if R[n]['grp'] in('바닥헤드','봉','먼지통')],'목 앞으로 (접착 전, 봉 없이)':['neck_glue','neck_cover','belt_front','socket_contact','harness_front','harness_tip']+[n for n in ns if R[n]['grp'] in('바닥헤드','봉')],'앞 접점과 전선 끝 (뒤로 10, 2.4 들고 뒤로 32, 수리)':BSK,'앞 조각 위로 (수리)':['harness','harness_front','harness_tip'],'배선 띠 왼쪽 옆으로':BSK,'배선 띠 오른쪽 옆으로':BSK,'_':['harness','harness_front','harness_tip','rear_L','rear_R','top_cap','neck_cover','belt_front','neck','neck_glue','socket_contact']+[n for n in ns if R[n]['grp'] in('손잡이','전장','배터리')],'배기 필터 위로(뚜껑 뺌)':['top_cap'],'먼지컵 (걸쇠 누르고 뒤로 3, 아래로)':['cup_latch'],'망 통 아래로(컵 뺌, 60도 돌림)':CUP+['tip_seal']}
    PC_=['pcb_conn','pcb_conn_m']; W_=['harness','harness_front','harness_tip','motor_leads','lead_grommet']
    RG=[n for n in ns if (R[n]['grp'] in('손잡이','배터리') or n in PC_+['ctrl_pcb','terminal','led_pipe','mode_button','mode_switch','trig_switch','trig_spring','bridge']) and n not in W_]
    sw['커넥터 앞으로 (손잡이 60 뺀 뒤, 창으로)']=(PC_,(1,0,0),10,2,0); skip['커넥터 앞으로 (손잡이 60 뺀 뒤, 창으로)']=[n for n in ns if n not in RG]
    sw['손잡이 묶음 뒤로 60 (나사 여섯 풀고)']=(RG,(-1,0,0),12,5,0); skip['손잡이 묶음 뒤로 60 (나사 여섯 풀고)']=W_+[n for n in ns if n.startswith('wire_belt')]
    MU=[n for n in ns if R[n]['grp']=='모터' and n not in ('motor_leads','motor_clamp')]; sw['모터 누름 테 (25도 돌린 뒤 위로)']=(['motor_clamp'],(0,0,1),8,4,-25); skip['모터 누름 테 (25도 돌린 뒤 위로)']=['top_cap','hepa']+W_; sw['모터 묶음 위로 (뚜껑·배기 필터 뺌)']=(MU,(0,0,1),10,8,0); skip['모터 묶음 위로 (뚜껑·배기 필터 뺌)']=['top_cap','hepa','motor_clamp']+W_
    sw['충전 마개 뒤로']=(['charge_cap'],(-1,0,0),3,.9,0) 
    AN=sorted({int(s['id'].split('_')[1]) for s in J['screws'] if s['id'].startswith('S1_')})
    with ProcessPoolExecutor(4) as ex:
        fd=[ex.submit(driver,a) for a in AN]; fl=[ex.submit(lumps,n) for n in ns if R[n]['solids']>1]; pr=list(ex.map(pair,prs,chunksize=4)); ss=dict(zip(sw,ex.map(sweep,sw.values()))); dr=[f.result() for f in fd]; lp=[x for f in fl for x in f.result()]; print('떠 있는 덩이:',lp); tm=ex.submit(term).result(); print('모터 선 단자 한 가닥 길:',tm or '통과')
    skip['바닥 헤드를 봉에서 (걸쇠 누르고)']=['wand_latch_low','wand_latch_spring_low']; skip['먼지컵 (걸쇠 누르고 뒤를 4도 내린 뒤 뒤로 6, 아래로)']=[]
    OKS={('filter_drawer','chassis'):9,('neck','head'):7,('neck_cover','neck'):.2}   # 설계된 물림만: 목 빠짐 막이 걸이 0.6 (바닥판이 휨), 앞 조각 걸쇠 혀 0.13 x 0.2, 서랍 손가락 걸이 0.3 (휨)
    print('문턱 0.05 mm3, 계산 실패 (-1) 도 알림. 뺀 쌍: 가만히 있을 때 없음. 빼는 길에서 받아들인 물림:',OKS)
    for k,v in ss.items(): ss[k]=[w for w in v if not 0<=w[3]<OKS.get((w[0],w[1]),0)]
    for k,v in ss.items(): ss[k]=[w for w in v if w[1] not in skip.get(k,[])]
    print('빼는 길마다 먼저 떼었거나 따로 움직이는 것으로 본 부품:',{k:v for k,v in skip.items() if k!='_'})
    bad=[p for p in pr if abs(p[2])>.05]; touch=[(p[0],p[1]) for p in pr if p[3]<=.06]
    print('부품',len(ns),'쌍',len(prs)); print('간섭:',*sorted(bad,key=lambda p:-p[2]),sep='\n  ')
    for n in ns:
        if R[n]['solids']>1: print('   덩이',n,[(round(q.Volume()),[round(v) for v in q.Center().toTuple()]) for q in L(n).Solids()])
    print('여러 덩이:',[(n,R[n]['solids']) for n in ns if R[n]['solids']!=1])
    print('빼는 길:'); [print('  ',k,'통과' if not v else v[:6]) for k,v in ss.items()]
    print('이음 나사 드라이버 길:',dr)
    # 닿음 그래프
    adj={n:set() for n in ns}; 
    for a,b in touch+[(p[0],p[1]) for p in bad]: adj[a].add(b); adj[b].add(a)
    seen={'chassis'}; st=['chassis']
    while st:
        for b in adj[st.pop()]:
            if b not in seen: seen.add(b); st.append(b)
    print('몸통과 안 이어진 부품:',[n for n in ns if n not in seen])
    rot={'impeller':['fan_shroud','diffuser'],'rotor':['stator','motor_can'],'fh_core':['fh_cover','fh_base','fh_motor'],'fh_bristle':['fh_cover','fh_base']}
    with ProcessPoolExecutor(4) as ex:   # 서로 기대지 않는 일이라 네 갈래로
        fg=[(a,b,ex.submit(gap,(a,b))) for a,bs in rot.items() for b in bs]; fs=[ex.submit(screw,s) for s in J['screws']]
        gaps={f'{a}-{b}':f.result() for a,b,f in fg}; sc=[f.result() for f in fs]
    print('도는 부품 틈:',gaps); print('나사:',*sc,sep='\n  ')
    json.dump(dict(문턱_mm3=.05,뺀쌍_가만히=[],받아들인_물림={'-'.join(k):v for k,v in OKS.items()},길마다_뗀_부품={k:v for k,v in skip.items() if k!='_'},떠있는덩이=lp,드라이버=dr,간섭=bad,빼는길=ss,나사=sc,뜬부품=[n for n in ns if n not in seen],도는틈=gaps),open(O+'/check.json','w'),ensure_ascii=False,indent=1)
