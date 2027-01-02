"""latest_pnl.md 의 숫자 표를 다시 씀 (글은 손으로 고칠 것). 이 폴더에서 python3 -B regen_pnl.py"""
import sys,re,math; sys.path.insert(0,'.')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import stack_base as B, latest_levers as V
L=V.L; MS=V.MS; K1=B.keep(1); Ks=[B.keep(j) for j in range(3)]
f=lambda t:f'{-t[1]:.0f}~{-t[0]:.0f}'
CN=f'{L.t.CANDC:g}'.replace('24.3','24')
nm=['1. 본 손익 (확정)','2. + 새 줄 (읽기 메뉴 상담, 계단, 압축기 5년 보증, 24시간 전화, 방문 기록, 회수 업체 계약, 유통사 기사 교육, 되가져오기 포함)','3. + 누설 안전 약속 (첫 안전 방문 10년 무료)','4. + 판정 대기 부품·환급, 유통사 배송 몫, 미국 수입자, 리콜 보험','5. 판정 전 절감 후보까지 모두 성공 (원가 −%s $)'%CN]
A=[]
for i in range(5):
    n,d=B.unit(i,K1); a,b=B.need(i,K1); A.append('| '+nm[i]+' | '+' | '.join(str(d[m]) for m in MS)+f' | {f(B.rng(i,[K1]))} | {f(B.rng(i,Ks))} | {a}~{b} |')
n,_,T=L.k.run(L.t.CONF-L.S,detail=1); fx=(L.f.fix(n,'위탁',650000,1,0)+L.k.CS)/n; C=[]
for i,(_,v,F,lk) in enumerate(L.ST):
    Y=L.yr(v,F,i); a,b=L.need(v,F,i); mid=sum(F)/2-(L.LEAK if lk else 0)
    C.append('| '+nm[i].replace(', 되가져오기','')+' | '+' | '.join(f"{T[m][2]-v*L.VF-fx-mid*1e4/n-(L.LK[m] if lk else 0)-L.X(i,m):+.0f}" for m in MS)+f' | {-max(Y):.0f}~{-min(Y):.0f} | {a:.0f}~{b:.0f} |')
def g(i,key,grid,c,p=0,**a):
    r=V.solve(i,key,grid,cut=c,**a); none=None in r; r=[x for x in r if x is not None]
    if not r: return '안 됨'
    fm=(lambda x:f'{x*100:.0f}') if p else (lambda x:f'{x:.1f}')
    return (fm(min(r))+(' 이상' if none else '~'+fm(max(r))))+(' %' if p else '배')
kq=[x/20 for x in range(10,400)]; up=[x/100 for x in range(150)]
D=[f"| {i+1} | {g(i,'kq',kq,L.t.CONF)} / {g(i,'kq',kq,L.t.CANDC)} | {g(i,'up',up,L.t.CONF,1)} / {g(i,'up',up,L.t.CANDC,1)} | {g(i,'up',up,L.t.CONF,1,el=2)} / {g(i,'up',up,L.t.CANDC,1,el=2)} |" for i in range(5)]
D[4]="| 5 | 4번 줄의 후보 값 (배) 과 거의 같음 (후보가 이미 들어 있음) | | |"
h=lambda **a:(lambda t:f'{t[0]:+.0f}~{t[1]:+.0f}')(V.rng(**a))
co=[(f'절감 {CN} (후보) + 물량 2배',dict(cut=L.t.CANDC,kq=2)),('절감 75 + 물량 1.25배 (옛 조건, 폐기)',dict(cut=75,kq=1.25)),('절감 75 + 물량 1.5배 (적자 보고서의 새 출시 조건)',dict(cut=75,kq=1.5)),(f'절감 {CN} (후보) + 물량 1.5배 + 둘째 제품이 본사·상담·수리망 절반 분담',dict(cut=L.t.CANDC,kq=1.5,fixcut=53.5)),('절감 75 + 물량 1.25배 + 둘째 제품',dict(cut=75,kq=1.25,fixcut=53.5))]
E=[f'| {a} | '+' | '.join(h(i=i,**b) for i in (0,2,3))+' |' for a,b in co]
print('\n'.join(A+C+D+E)); w=[V.k.run(56-L.S-v*L.VF)-sum(F)/2-L.xyr(i,1399,2) for i,(_,v,F,_) in enumerate(L.ST[:4])]; print(w)
v3=[[B.Y(2,B.ONE,u=u,e=e)-B.Y(2,k,u=u,e=e) for u,e in B.C4] for k in Ks]; V3=[f'{min(x):.0f}~{max(x):.0f}' for x in v3]; print(V3)
s=open('latest_pnl.md').read(); i=s.index('## 쌓기가 될 때'); a,b=s[:i],s[i:]
for q in range(5):
    a,n1=re.subn(rf'(?m)^\| {q+1}\. .*$',lambda m:A[q],a,count=1); b,n2=re.subn(rf'(?m)^\| {q+1}\. .*$',lambda m:C[q],b,count=1); b,n3=re.subn(rf'(?m)^\| {q+1} \| .*(배|안 됨).*$',lambda m:D[q],b,count=1); assert n1 and n2 and n3,(q,n1,n2,n3)
for (t,_),l in zip(co,E): b,n4=re.subn(r'(?m)^\| '+re.sub(r'절감\\ [\d.]+\\ \\\(후보','절감 [\\\\d.]+ \\\\(후보',re.escape(t))+r' \|.*$',lambda m:l,b); assert n4,t
a,n5=re.subn(r'(?m)^\| 3번 줄 \(누설 약속까지\), 다 되찾음 \|.*$',lambda m:'| 3번 줄 (누설 약속까지), 다 되찾음 | '+' | '.join(V3)+' |',a); assert n5
s=a+b
s=re.sub(r'1번 -?\d+만, 2번 -\d+만, 3번 -\d+만, 4번 -\d+만','1번 %.0f만, 2번 %.0f만, 3번 %.0f만, 4번 %.0f만'%tuple(w),s)
s=re.sub(r'([\d.]+) 이상배',r'\1배 이상',s);s=re.sub(r'(\d+) 이상 %',r'\1 % 이상',s)
open('latest_pnl.md','w').write(s)
