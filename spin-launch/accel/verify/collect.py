import json,numpy as np,re
s=open('loss.py').read()
def L(sub):
    g={'OUTF':'/dev/null'}; exec(s.replace("np.minimum(24,2/MU0/np.maximum(pk,1))",sub).replace("print(json","(lambda *a:0)(json").replace("json.dump(","(lambda *a,**k:0)("),g); return g['out']['3%Si']['end_By_N']
lo=L("0*pk+0.5"); hi=L("0*pk+24")
def spin(P,k):
    v=t=s=E=0.;dt=.02
    while v<2100 and t<3000:
        F=min(250e3,P/max(v,1)); D=k*9000*v*v/1000+1009*(v/2100)**2; a=(F-D)/9000
        if a<=1e-3: return None
        E+=F*v*dt; v+=a*dt; s+=v*dt; t+=dt
    return dict(t_s=round(t),laps=round(s/6283.2,1),E_mech_GJ=round(E/1e9,1))
sp={f'{P}MW_ratio{k}':spin(P*1e6,k) for P in(80,120,150,200) for k in(3.5e-4,1.4e-3)}
A=json.load(open('r3d_A.json'));C=json.load(open('r3d_C.json'));loss=json.load(open('loss.json'));d2=json.load(open('r2d.json'));sw=json.load(open('sweep2d.json'))
fA=-(A['Fx_MN']+A['Fx_maxwell_MN'])/2; f2=5.3010; Leff=fA/f2
F2=lambda I:np.interp(I,[1.3,1.5,1.7,1.9],[3.469,4.0888,4.6988,5.301]) if I<=1.9 else 5.301+(I-1.9)*3.0
need={str(m):float(next(I for I in np.arange(1.5,2.4,.001) if F2(I)*Leff>=m*4.41)) for m in(9,9.5,10)}
taller=5.7406/5.3010
need_t={str(m):float(next(I for I in np.arange(1.5,2.4,.001) if F2(I)*Leff*taller>=m*4.41)) for m in(9,9.5,10)}
r=dict(note='3D는 전체의 1/4 모델, Fx는 전체 값(MN). dynamic=레일 속 진행 방향 자속 차단 극한',F3D_dynamic_1p9MA_50mm=fA,F3D_dynamic_1p9MA_60mm_coarse=-(C['Fx_MN']+C['Fx_maxwell_MN'])/2,F3D_1p7MA_50mm_coarse=dict(static=37.64,dynamic=36.34),effective_length_m=Leff,current_needed_MA=need,current_needed_taller_rail_2m_MA=need_t,end_loss_bounds_kN=dict(mu1p5=lo/1e3,mid=loss['3%Si']['end_By_N']/1e3,mu25=hi/1e3),spinup=sp,loss=loss,case_A=A,case_C=C,r2d=d2,sweep2d=sw)
json.dump(r,open('results.json','w'),indent=1,ensure_ascii=False,default=float); print(json.dumps({k:r[k] for k in list(r)[:9]},indent=0,ensure_ascii=False))
