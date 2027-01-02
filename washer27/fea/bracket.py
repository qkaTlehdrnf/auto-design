"""모서리 받침 2.0: 발 하나 몫 118 kg/4 x 2배 = 579 N, 발 Ø44 가운데 x45. 옆판 턱 (x<14) 과 세운 벽 아래 (가로대 위 y 17~44) 에 얹힘. 윗판이 나눠 드는 몫은 넣지 않음."""
import sys,json,numpy as np; sys.path.insert(0,'..'); sys.path.insert(0,'.')
from fe import *
t,X,E,com,vol=mesh(['../cad/parts/stack_bracket_L1.step'],2.5,'brk'); z1=X[:,2].max()
F=118*9.81*2/4; up=(abs(X[:,2]-z1)<1e-3)&(np.hypot(X[:,0]-45,X[:,1]-45)<22)
s1=(abs(X[:,2]-(z1-2))<1e-3)&(X[:,0]<14); s2=(abs(X[:,2]-X[:,2].min())<1e-3)&(X[:,1]<44); print(len(t),up.sum(),s1.sum(),s2.sum())
with open('brk.inp','w') as f:
    head(f,t,X,E); f.write('*NSET,NSET=SUP\n'); wr(f,t[s1|s2]); f.write('*MATERIAL,NAME=S\n*ELASTIC\n206000,.3\n*PLASTIC\n230,0\n330,.15\n')
    for k in E: f.write(f'*SOLID SECTION,ELSET=E{k},MATERIAL=S\n')
    a=t[s1][0]; f.write(f'*BOUNDARY\nSUP,3,3\n'+''.join(f'{n},1,2\n' for n in t[s1][:3])+'*STEP\n*STATIC\n.25,1.\n*CLOAD\n'+'\n'.join(f'{n},3,{-F/up.sum():.5g}' for n in t[up])+'\n*NODE FILE\nU\n*EL FILE\nS,PEEQ\n*END STEP\n')
print(solve('brk',2)); R=frd('brk'); S=[x for x in R if x[0]=='STRESS'][-1]; U_=[x for x in R if x[0]=='DISP'][-1]; P=[x for x in R if x[0]=='PE']
v=vm(S[2]); o=dict(load=F,vm=float(v.max()),p999=float(np.quantile(v,.999)),defl=float(abs(U_[2][:,2]).max()),peeq=float(P[-1][2].max()) if P else None); print(o); json.dump(o,open('bracket.json','w'))
