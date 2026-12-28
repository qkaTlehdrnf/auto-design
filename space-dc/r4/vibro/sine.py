"""정현파 (Falcon 이용자 안내서 2025, 1.8 t 초과 탑재체): 모드 유효질량과 Q=1/(2 zeta)로 밑면 힘과 준정적 환산 g"""
import json,sys,numpy as np
R=json.load(open(sys.argv[1])); f=np.array(R['f']); e=np.array(R['eff'])[:len(f)]
ax=lambda x:np.interp(x,[5,20,35,35.01,75,85,100],[.5,.8,.8,.6,.6,.9,.9]); la=lambda x:np.interp(x,[5,85,100],[.5,.5,.6]); w=np.linspace(5,100,8000); o={}
for z in(.02,.03,.05):
    for nm,c,inp in(('축',0,ax),('가로',2,la)):
        T=(1-e[:,c].sum())+sum(ei*(fi**2+2j*z*fi*w)/(fi**2-w**2+2j*z*fi*w) for fi,ei in zip(f[:len(e)],e[:,c])); g=abs(T)*inp(w); k=g.argmax(); o[f'{nm} 감쇠 {z:.0%}']=dict(밑면_환산_g=float(g[k]),Hz=float(w[k]),준정적기준_g=6. if c==0 else 2.,노칭_비=float(min(1,(6. if c==0 else 2.)/g[k])))
for k,v in o.items(): print(k,{a:round(b,2) for a,b in v.items()})
json.dump(o,open('/mnt/project-files/space-dc/vibro/sine.json','w'),ensure_ascii=False,indent=1)
