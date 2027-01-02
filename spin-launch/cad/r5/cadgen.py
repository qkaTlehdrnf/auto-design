"""r5 발사체·라이너·제어 장치 자리의 CAD 파일을 해석과 같은 치수로 만든다."""
import numpy as np,sys
O=sys.argv[1]+'/'
def dome(y0,rp,sg,t,f,tb,n=10,d=230.,R=394.):
    """바깥면 = 타원, 안쪽 법선으로 두께. 끝 f mm 는 보스 고리 두께 tb"""
    ph=np.linspace(0,np.arccos(rp/R),801);p=np.c_[R*np.cos(ph),y0+sg*d*np.sin(ph)];s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    tg=np.gradient(p,axis=0);tg/=np.hypot(*tg.T)[:,None];nn=np.c_[tg[:,1]*-sg,tg[:,0]*sg];nn=np.where(((nn*np.c_[p[:,0],0*p[:,0]]).sum(1)>0)[:,None]&True,-nn,nn)
    def seg(a,b,th,m):
        q=np.linspace(a,b,m);o=np.c_[np.interp(q,s,p[:,0]),np.interp(q,s,p[:,1])];k=np.c_[np.interp(q,s,nn[:,0]),np.interp(q,s,nn[:,1])];return np.r_[o,(o+k*th)[::-1]]
    L=s[-1];return seg(0,L-f+.5,t,n+1),seg(L-f,L,tb,3)
fm=lambda P:'polygon(['+', '.join(f'[{a:.2f} mm, {b:.2f} mm]' for a,b in P)+'])'
def tube(y0,y1,t,ro=400.):return fm([(ro-t,y0),(ro,y0),(ro,y1),(ro-t,y1)])
WHY='  // 민간 위성 발사용 2단 발사체의 구조 껍데기. 안의 추진제, 엔진, 분리 장치는 설계하지 않고 질량만 있는 대체물로 둔다\n'
def stage(fn,title,col,kg,pieces,note,extra=''):
    L=['partdown 3',f'part "{title}" {{','  material "CFRP" (density: 1600 kg/m3)',f'  mass {kg} kg',f'  color "{col}"','  made by layup','  or made by "filament winding"',WHY+note,'  sketch half on xy {']
    for k,v in pieces:L.append(f'    {k} = {v}')
    L+=['  }','  body = revolve(half, axis: y)',extra,'  frame base = place(origin: [0, 0, 0], z: [0, 0, 1])','  frame travel = place(origin: [0, 0, 0], z: [0, 1, 0], x: [1, 0, 0])','}']
    open(O+fn,'w').write('\n'.join(l for l in L if l)+'\n')
a,ab=dome(-4100,200,-1,14,45,36);f,fb=dome(400,80,1,14,45,36)
stage('stage1.part.txt','1단 구조 (복합재 껍데기)','#e9ecef',M1:=369,[('aft_skirt',tube(-5000,-4100,5)),('case_wall',tube(-4100.5,400.5,6.5)),('aft_thick',tube(-4100.5,-3950,10)),('front_thick',tube(250,400.5,10)),('aft_dome',fm(a)),('aft_boss',fm(ab)),('front_dome',fm(f)),('front_boss',fm(fb)),('interstage',tube(400,1345,5)),('joint_ring',tube(1325,1345,12))],
 '  // why: 원통 두께는 140 g 옆 하중, 내압, 안쪽 비상 접촉을 전체 둘레 해석으로 본 값(r5)이다. 양 끝은 돔 이음 때문에 4 mm 더 두껍다\n  // rough: 보스 고리는 티타늄이지만 한 파일이라 복합재로 표시된다. 무게는 부품 합계로 적었다')
a,ab=dome(1400,130,-1,6,45,20);f,fb=dome(1850,80,1,6,45,20)
stage('stage2.part.txt','2단 구조와 위성 받침','#d97757',M2:=92,[('aft_ring',tube(1345.1,1400.5,5)),('case_wall',tube(1400,1850,3.5)),('aft_thick',tube(1400,1550,6.5)),('front_thick',tube(1700,1850.5,6.5)),('aft_dome',fm(a)),('aft_boss',fm(ab)),('front_dome',fm(f)),('front_boss',fm(fb)),('front_skirt',tube(1849.5,2200,5)),('frame_ring',tube(2188,2200,60)),('cone',fm([(389,2199.5),(241,2382),(240,2390),(231,2390),(231,2382),(378.3,2199.5)])),('cone_ring',tube(2380,2390,40,240.))],
 '  // why: 위성이 140 g 에서 앞으로 처지며 받침 뿌리를 꺾는다. 앞 고리(안쪽 60, 두께 12)와 8 mm 원뿔이 없으면 변형률이 한도의 두 배를 넘었다')
# 대체 질량
def inner(y0,rp0,y1,rp1,t,td0,tb0):
    a,b=dome(y0,rp0,-1,td0,45,tb0);c,d=dome(y1,rp1,1,td0,45,tb0);I=lambda q:q[len(q)//2:][::-1]
    A=I(a);B=I(b);C_=I(c);D=I(d);R=400-t-.5
    lo=[q for q in A if q[0]<R-7]+list(B);hi=[q for q in C_ if q[0]<R-7]+list(D)
    sm=lambda q,g:[(max(x-.8,0),y+g) for x,y in q]
    lo=sm(lo,4);hi=sm(hi,-4);return [(0,lo[-1][1])]+lo[::-1]+[(R-5,y0+6),(R-5,y1-6)]+hi+[(0,hi[-1][1])]
for fn,tt,kg,pr in(('mass1.part.txt','1단 추진제 대체 질량',3634,inner(-4100,200,400,80,10,14,36)),('mass2.part.txt','2단 추진제 대체 질량',591,inner(1400,130,1850,80,7,6,20))):
    open(O+fn,'w').write(f'''partdown 3
part "{tt}" {{
  mass {kg} kg
  color "#c9ccd1"
  bought
  // rough: 무게만 맞춘 속이 찬 덩어리. 추진제의 모양과 성분은 설계하지 않는다
  sketch half on xy {{ body = {fm(pr)} }}
  body = revolve(half, axis: y)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1])
}}
''')
from scipy.interpolate import PchipInterpolator
fp=PchipInterpolator([2400,3000,3700,4500,4960],[400,330,235,120,50]);yy=np.r_[np.arange(2400,4900,200),4860.];o=[(400,2200)]+[(float(fp(y)),y) for y in yy];i=[(392.,2200),(392.,2395),(394.,2400)];i=(i+[(r-6.,y) for r,y in o[2:]])[::-1]
ty=np.array([4859.5,4910,4960.]);to=[(float(fp(min(y,4960))),y) for y in ty]+[(44,4976),(30,4990),(0,5000)];ti=[(0,4960)]+[(r-15,y) for r,y in to[:3]][::-1]
open(O+'fairing.part.txt','w').write(f'''partdown 3
part "위성 덮개" {{
  material "CFRP" (density: 1600 kg/m3)
  mass 68 kg
  color "#f4f1ea"
  made by layup
  or made by "filament winding"
  // why: 두께 6 mm 는 튜브를 나와 공기를 만나는 순간의 바깥 압력 좌굴(선형 배율 2.7 이상, 계산값)이 정했다
  // why: 밑동 200 mm 는 8 mm. 비상 접촉 때 이음 자리의 압축 변형률이 6 mm 에서 기준선 4.0e-3 을 조금 넘었다
  // 둥근 앞끝(반지름 50 mm 수준, 티타늄 15 mm)으로 앞끝 열을 낮춤
  sketch half on xy {{
    skin = {fm(o+i)}
    tip = {fm(to+ti)}
  }}
  shell_body = revolve(half, axis: y)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1])
}}
''')
open(O+'satellite.part.txt','w').write('''partdown 3
part "위성 (150 kg 급 대체 형상)" {
  mass 155 kg
  color "#c9a227"
  bought
  // rough: 위성은 크기와 무게만 맞춘 상자다. 위성도 옆 140 g 을 견뎌야 한다
  param side = 440 mm in 300..460 mm "한 변"
  param len = 700 mm in 400..700 mm "길이"
  sketch box_plan on xz(-2400 mm) { box = rect(side, side, corner: 70 mm) }
  body = extrude(box_plan, len - 10 mm, down: true)
  // 원뿔 받침에 얹는 고리
  sketch ring_plan on xz(-2390 mm) { ring = circle(d: 470 mm) - circle(d: 420 mm) }
  adapter = extrude(ring_plan, 11 mm, down: true)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1])
}
''')
open(O+'liner.part.txt','w').write('''partdown 3
part "발사체 받침 안감" {
  material "Glass fiber foam" (density: 1000 kg/m3)
  mass 100 kg
  color "#c9a227"
  made by mold
  // rough: 무게는 안감 약 42 kg 과 속이 빈 샌드위치 옆 받침 약 58 kg 의 합. 아주 낮은 온도와 미끄럼에서의 성질은 시험이 필요하다
  // why: 아래 절반만 받치면 140 g 에서 1단 통이 60 mm 넘게 눌려 깨지는 것으로 계산됐다. 좌우 130도까지 감싸면 변형률이 한도의 절반 아래로 내려간다
  // 좌표는 썰매 기준
  param pad: length = 5 mm in 3..8 mm "안감 두께"
  let r_in = 400 mm
  sketch liner_plan on xz(-3990 mm) { band = (circle(r: r_in + pad) - circle(r: r_in)) & rect(500 mm, 900 mm, center: [250 mm, 0]) }
  liner = extrude(liner_plan, 9838 mm)
  // 옆 받침: 띠의 곧은 다리와 발사체 사이를 채운다. 뒤쪽 고정 블록 자리는 비운다
  sketch side_plan on xz(-3990 mm) {
    top = polygon([[0, 310 mm], [0, 404.9 mm], [-150 mm, 404.9 mm], [-258 mm, 389 mm], [-258 mm, 300 mm]]) - circle(r: r_in)
    both = top + mirror(top, across: x)
  }
  side_pads = extrude(side_plan, 9590 mm)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1])
}
''')
open(O+'control_boxes.part.txt','w').write('''partdown 3
part "제어 장치 상자 (대체 형상)" {
  mass 3060 kg
  color "#4a6fa5"
  bought
  // rough: 간격 제어 장치 3.06 t 이 들어갈 자리와 무게만 보인다. 안의 전력 장치와 배선은 설계하지 않았다
  // why: 리브 사이 칸에 넣고 양쪽 리브에 볼트로 건다. 얇은 띠나 뒤판에 걸지 않는다. 리브 바깥의 세로 판을 피해 세 칸과 어깨 두 칸으로 나눈다
  param depth = 160 mm in 120..168 mm "칸 방향 길이"
  let inner_shape = formula(is: rect(162 mm, 226 mm, center: [-519 mm, 0]) + rect(162 mm, 196 mm, center: [-519 mm, 226 mm]) + rect(162 mm, 196 mm, center: [-519 mm, -226 mm]))
  let shoulder = formula(is: polygon([[-604 mm, 474 mm], [-420 mm, 474 mm], [-420 mm, 594 mm], [-540 mm, 690 mm], [-604 mm, 690 mm]]))
  sketch main_plan on xz(3780 mm + depth / 2) { all = inner_shape() + shoulder() + mirror(shoulder(), across: x) }
  box = extrude(main_plan, depth, down: true)
  boxes = repeat(box, count: 43, by: [0, 180 mm, 0])
  sketch rear_plan on xz(5530 mm + depth / 2) { all = inner_shape() }
  rear_box = extrude(rear_plan, depth, down: true)
  rear_boxes = repeat(rear_box, count: 7, by: [0, 180 mm, 0])
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1])
}
''')
m=open(O+'main.asm.txt').read()
if 'liner.part' not in m:
    m=m.replace('  use pads = part("skirt_pads.part")\n','  use pads = part("liner.part")\n  use controls = part("control_boxes.part")\n').replace('  use satellite =','  use mass1 = part("mass1.part")\n  use mass2 = part("mass2.part")\n  use satellite =')
    m=m.replace('  joint j_pads = fixed(sled.base, pads.base, same_way: true)\n','  joint j_pads = fixed(sled.base, pads.base, same_way: true)\n  joint j_controls = fixed(sled.base, controls.base, same_way: true)\n').replace('  joint j_satellite =','  joint j_mass1 = fixed(stage1.base, mass1.base, same_way: true)\n  joint j_mass2 = fixed(stage1.base, mass2.base, same_way: true)\n  joint j_satellite =')
    m=m.replace('간격 제어 장치 약 3.1 t은 자리를 정하지 않아 그리지 않았다','간격 제어 장치 3.06 t은 리브 사이 상자로 자리만 보인다')
    open(O+'main.asm.txt','w').write(m)
s=open(O+'tail_skirt.part.txt').read().replace('param wall: length = 14 in','param wall: length = 8 in');open(O+'tail_skirt.part.txt','w').write(s)
