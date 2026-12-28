"""정현파: 몸통 모드(FE)로 랙 고정 위치의 가속도를 구하고, 랙 자체 모드(FE)를 그 위에 얹음(연성: 랙의 추가 반력을 몸통 모드에 되먹임). 감쇠 3%"""
import sys,json,re,numpy as np
sys.path.insert(0,'../fea'); from fe import frd,freqs
wd=sys.argv[1]; mt=json.load(open(wd+'/result.json'))['info']['m_total']; f,rows=freqs(wd); M=frd(wd+'/modal.frd','DISP',3); X={}
for l in open(wd+'/model.inc'):
    if l.startswith('*ELEMENT'): break
    p=l.split(',')
    if len(p)==4 and p[0].strip().isdigit(): X[int(p[0])]=tuple(map(float,p[1:]))
s=open(wd+'/modal.dat').read().partition('P A R T I C I P A T I O N')[2].partition('E F F E C')[0]
part=np.array([[float(v) for v in l.split()[1:4]] for l in s.splitlines() if re.match(r'\s+\d+\s+\S+E',l)])
sel={'랙(압력용기)':[i for i,p in X.items() if abs(np.hypot(p[1],p[2])-.85)<2e-3 and -4.9<=p[0]<=-1.9],'몸통 끝':[i for i,p in X.items() if abs(p[0]+7.6)<1e-3 and abs(np.hypot(p[1],p[2])-1.2)<2e-3],'탱크 바닥판':[i for i,p in X.items() if abs(p[0]+6.2)<1e-3 and np.hypot(p[1],p[2])<1.]}
phi={k:np.array([np.mean([M[m][i] for i in v],0) for m in range(len(f))]) for k,v in sel.items()}
f=np.array(f); RK=json.load(open('rack_B_r2.json')); rf=np.array(RK['f']); re_=np.array(RK['eff'])
MR=RK['info']['mass']; w=np.linspace(5,100,12000); ax=np.interp(w,[5,20,35,35.01,75,85,100],[.5,.8,.8,.6,.6,.9,.9]); la=np.interp(w,[5,85,100],[.5,.5,.6]); o={'몸통 모드 수':len(f)}
z=.03; H=lambda fi:w**2/(fi**2-w**2+2j*z*fi*w)
for nm,c,inp,lim in(('축',0,ax,6.),('가로 Y',1,la,2.),('가로 Z',2,la,2.)):
    e=rows[:,1+c]/mt; base=np.abs(1+sum(ei*H(fi) for fi,ei in zip(f,e)))*inp; n=np.minimum(1,lim/base)   # 밑면 힘 노칭
    T={k:1+sum(part[m,c]*phi[k][m,c]*H(f[m]) for m in range(len(f))) for k in sel}
    S=sum(re_[m,c]*H(rf[m]) for m in range(len(rf))); un=T['랙(압력용기)']*(1+S)   # 비연성
    g_=sum(phi['랙(압력용기)'][m,c]**2*H(f[m]) for m in range(len(f))); den=1/(1-MR*g_*S); T0=T['랙(압력용기)']
    for k in sel: T[k]=T[k]+sum(phi['랙(압력용기)'][m,c]*phi[k][m,c]*H(f[m]) for m in range(len(f)))*MR*S*T0*den
    rk=T0*den*(1+S); base=np.abs(1+sum(ei*H(fi) for fi,ei in zip(f,e))+MR/mt*S*T0*T0*den)*inp; n=np.minimum(1,lim/base)
    d=dict(밑면=base.max(),노칭비=n.min(),노칭Hz=w[(lim/base).argmin()])
    for k,t in list(T.items())+[('랙 질량 환산',rk),('랙 비연성',un)]: g=abs(t)*inp; d[k+' 노칭 전']=g.max(); d[k+' Hz']=w[g.argmax()]; d[k+' 노칭 후']=(g*n).max()
    o[nm]={k:float(v) for k,v in d.items()}; print(nm,{k:round(float(v),2) for k,v in d.items()})
json.dump(o,open('rack_sine.json','w'),ensure_ascii=False,indent=1)
