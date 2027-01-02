"""쌓은 상태 넘어짐 (손 계산): 세탁기 + 27인치 건조기. 발 x 45~641, y 45~750. 문 90도 열림, 문 끝 150 N, 바닥 기울기 10도."""
import json,math,cadquery as cq
from spec import *
J=json.load(open('cad/parts.json')); m=0;c=[0,0,0]
for k,v in J.items():
    if v['g']=='T': continue
    q=cq.importers.importStep(f'cad/parts/{k}.step').val().Center(); m+=v['m']
    for i,a in enumerate((q.x,q.y,q.z)): c[i]+=v['m']*a
w=(m,[a/m for a in c]); out={}
def comb(L): M=sum(l[0] for l in L); return M,[sum(l[0]*l[1][i] for l in L)/M for i in range(3)]
DR=lambda wet:[(91,(343,400,990+400))]+([(27,(343,370,990+530))] if wet else [])   # 건조기 무게 중심은 가정 (압축기가 아래)
for nm,L in {'세탁기만 빈 상태':[w],'쌓음, 빈 건조기':[w]+DR(0),'쌓음, 젖은 빨래 27 kg':[w]+DR(1)}.items():
    M,g=comb(L); side=min(g[0]-45,641-g[0]); fr=g[1]-45; bk=750-g[1]; top=990 if '만' in nm else 1980
    dz=(530 if '만' in nm else 1520); F10=M*9.81*math.sin(math.radians(10)); W=M*9.81
    a=[math.degrees(math.atan(x/g[2])) for x in (side,fr,bk)]
    # 10도 앞으로 + 문 끝 (앞면에서 510 mm) 에 아래로 150 N
    rst=W*math.cos(math.radians(10))*fr/1000-F10*g[2]/1000; ov=150*(45+510+34)/1000*math.cos(math.radians(10))
    out[nm]=dict(M=round(M,1),cg=[round(x) for x in g],angle=[round(x,1) for x in a],rest=round(rst),door=round(ov),push_top=round(W*side/top)); print(nm,out[nm])
json.dump(out,open('calc/stack.json','w'),ensure_ascii=False,indent=1)
