"""뒤 롤러 가지 5판 = hp10/branch_roller 4판 + 생산기술 v4 고침 (발 3.0, C 1 mm 앞으로, 선반 날개).
본 조립·4판 파일은 읽기만. 나온 것은 이 폴더 parts/ 에만 씀. 실행: python build_roller5.py"""
import cadquery as cq,os,shutil,json
from cadquery import Vector as V
R='/mnt/project-files/dryer24/';B=R+'hp10/branch_roller/parts/';M=R+'mfg/check/rear_roller/v4/';M5=R+'mfg/check/rear_roller/v5/';O=R+'costcut/R_roller5/parts/'
L=lambda p:cq.importers.importStep(p).val();S=lambda s,n:cq.exporters.export(cq.Workplane(obj=s),O+n+'.step')
for f in os.listdir(B): shutil.copyfile(B+f,O+f)
meta=json.load(open(B+'../parts_branch.json'));chg=[]
def put(s,n,note):
    s=max(s.Solids(),key=lambda q:q.Volume());S(s,n);meta[n]['volume_cm3']=round(s.Volume()/1000,2);meta[n]['note']+=' | 5판: '+note;chg.append(n)
    b=s.BoundingBox();print(n,round(s.Volume()),[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)],flush=True)
for t in'RL':
    meta[f'rear_roller_bracket_c_{t}']['material']='항복 340~355 MPa 급 저합금 강판 2.0 (SPCC 대신: QA 메시 178 MPa)'
    put(L(M+f'bracket_c_fix_{t}.step'),f'rear_roller_bracket_c_{t}','1 mm 앞으로, 파낸 자리 없음 (좌우 거울)')
    put(L(M5+f'rear_roller_bracket_{t}.step'),f'rear_roller_bracket_{t}','발 두께 2.0 -> 3.0, 밀림 받이 혀 (생산기술 v5)');meta[f'rear_roller_bracket_{t}']['material']='항복 340 MPa 이상 저합금 강판 3.0 (항복 340~355 급, 두께 ±0.15; 벨트 힘 때문에 SPCC 대신, 생산기술 받음)'
    put(L(M+f'shelf_fix_{t}.step'),f'rear_roller_shelf_{t}','날개 2.0, A 에 닿게')
    put(L(M5+f'rear_thrust_pad_{t}.step'),f'rear_thrust_pad_{t}','홈으로 발의 혀를 감싸고 혹 0.5 로 걸림 (생산기술 v5), 드럼 틈 1.0 그대로')
    for i in(1,2,3):
        put(L(B+f'rear_roller_weldnut_{t}_{i}.step').translate(V(0,-1,0)),f'rear_roller_weldnut_{t}_{i}','1 mm 앞으로')
        n=f'scr_rear_roller_{t}_{i}';s=L(B+n+'.step');q=s.BoundingBox()
        put(s.fuse(cq.Solid.makeCylinder(2.5,2.5,V((q.xmin+q.xmax)/2,q.ymin+.5,(q.zmin+q.zmax)/2),V(0,-1,0))),n,'M5x8 -> M5x10');meta[n]['material']=meta[n]['material'].replace('M5x8','M5x10')
# 떠 있던 것 둘: 가운데 사이통 뒤 끝이 본 조립 뒤판의 Ø60 구멍 안에 떠 있었음 -> 뒤판 구멍 (Ø60, 베어링 나사 셋) 을 안 뚫고 Ø5.5 하나만
D=R+'hp10/out/parts/';cy=lambda x,z,r:cq.Solid.makeCylinder(r,.8,V(x,646.2,z),V(0,1,0))
rp=L(D+'rear_panel.step');rp=rp.fuse(cy(300,538,30),*[cy(300+49*a,538+49*b,2.75) for a,b in((0,1),(-.8660254,-.5),(.8660254,-.5))]).clean().cut(cy(300,538,2.75))
meta['rear_panel']=dict(material='SECC 0.8 (본 조립체, 가운데 Ø60 과 나사 구멍 셋을 안 뚫고 Ø5.5 하나)',note='',volume_cm3=0,solids=1);put(rp,'rear_panel','사이통 뒤 끝이 닿게')
for y in(530,556):
    n=f'scr_rear_shelf_L_{y}';put(L(B+n+'.step').translate(V(.1,0,0)),n,'머리 0.1 뜬 것 바로잡음')
# 가운데 사이통: 뒤벽에 돌기 용접하는 Ø30 테 + Ø11 기둥, 뒤 끝 M5 탭 (생산기술 v5 3절의 Ø20 관은 나사 조임을 판이 Ø17 빈 자리 위에서 받아 항복 -> README 1절)
yc=lambda r,y0,y1:cq.Solid.makeCylinder(r,y1-y0,V(300,y0,538),V(0,1,0))
sp=yc(15,586,588).fuse(yc(5.5,588,646.2)).clean().cut(yc(2.1,630.2,646.2))
meta['rb_center_spacer'].update(material='강 냉간 단조 기둥 (테 Ø30x2, 돌기 셋 반지름 12.5, 몸통 Ø11, 뒤 끝 M5 깊이 14)',note='뒤벽 뒷면에 돌기 용접, 뒤판을 떼도 남음')
put(sp,'rb_center_spacer','통짜 Ø20 관 대신, 뒤벽에 붙음')
n='scr_rb_center';meta[n].update(material='M5x12 8.8 톱니 머리, 3.0 ±0.3 N·m',note='뒤판 뒤에서 기둥 끝 탭으로. 뒤판 나사 가운데 맨 먼저 풀고 맨 나중에 조임. 다시 끼운 뒤 드럼 접지 0.1 Ω 확인')
put(yc(2.1,635.8,647).fuse(yc(4.25,647,650.5)).clean(),n,'M5x70 -> M5x12')
meta['_changed5']=chg;json.dump(meta,open(O+'../parts_branch.json','w'),ensure_ascii=False,indent=0)
