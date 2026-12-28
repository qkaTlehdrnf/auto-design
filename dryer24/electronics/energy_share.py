import sys,os,io,json,contextlib,math
D='/mnt/project-files/dryer24/electronics'; sys.path.insert(0,D)
src=open(D+'/chip_calc.py',encoding='utf-8').read().split("# ---------- 3.")[0]
g={'__name__':'cc','__file__':D+'/chip_calc.py'}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src,'c','exec'),g)
igbt,mos,pfc,M=g['igbt'],g['mos'],g['pfc'],g['M']['IPW60R099P7']
Pc=345.; MOT=65+50
f=55.7
for VB in (385.,345.):
    g['VB']=VB; m=min(1.15,1.15*f/90*.8*385/VB); I=Pc/(3*m*VB/2/math.sqrt(2)*.95)
    ig=igbt(I,6000,.95,.055,.95,.047,425e-6,10,300,m=m,dpwm=.55)['total']; mo=mos(I,6000,.18,865e-6,15,300,dpwm=.55)['total']
    p=pfc(230,Pc+ig+MOT,*M); print(VB,'m',round(m,2),'I',round(I,2),'IGBT',round(ig,1),'SJ',round(mo,1),'PFC',p['total'],p['loss'])
    for n in ('STGIPQ3H60T (IGBT)',): print('  팬·드럼',2*g['SM'][n](.35,16000)['total'])
    print('  다른 소형',{k:round(2*v(.35,16000)['total'],2) for k,v in g['SM'].items()}, '8k',{k:round(2*v(.35,8000)['total'],2) for k,v in g['SM'].items()})
w=.24*253.9/60+.76*143.8/60; E=.24*2.039+.76*1.128; SEC=1.17/.597
print('1 W 상시 = %.2f Wh = EEI %.3f; EEI 고정부하 %.1f'%(w,w/SEC/10,E/SEC*100))
