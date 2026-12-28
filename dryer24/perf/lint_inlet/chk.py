import sys; sys.path.insert(0,'<cadquery 가짜 모듈 폴더>')
import sys; sys.path.insert(0,'<hp2_package 압축 푼 폴더>/hp2'); sys.argv=['x']
import perf_air as P
base=P.system
def mk(win_A, fscale, K=1.0):
    def s(Q, lint=0.0, **kw):
        el=base(Q, lint=lint, **kw)
        k=[k for k in el if k.startswith('린트필터')][0]
        el[k]=el[k]/fscale**2
        if win_A: el['입구 창']=K*P.dyn(Q/win_A)
        return el
    return s
cases={'old (창 손실 0, 비교 기준)':(None,1.0),'old 창 K1 24882':(24882e-6,1.0),'new 창 K1 14163':(14163e-6,1.0),'new 창 K1 + 필터면 0.57':(14163e-6,0.75),'new 창 K1.5 + 필터면 0.57':(14163e-6,0.75,1.5)}
for nm,c in cases.items():
    P.system=mk(*c)
    for lint in (0.0,0.5,0.8):
        r=P.rpm_for(300/3600,lint=lint); o=P.operate(2638.0,lint=lint)
        print(nm,'lint',lint,'| 300m3h rpm',round(r['rpm']),'dp',r['dp_Pa'],'elec',r['elec_W'],'| 고정rpm Q',o['Q_m3h'])
