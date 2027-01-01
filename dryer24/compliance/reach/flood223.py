import numpy as np
from scipy import ndimage as nd
x0,y0,z0=110,-34,18;Z=np.load('/tmp/v223.npz');R={k:Z[k] for k in Z.files}
MOD={'hp_module_lower','hp_module_upper','hp_pallet','module_seal_gasket','compressor_R290','cmp_terminal_cover','comp_ntc_band','comp_ntc_cap','comp_ntc_clip','comp_shell_ntc','cmp_grommet_3','cmp_sleeve_3','cmp_clinch_m8_3','pal_clinch_m4_464_60','pal_weldnut_462_44','pal_weldnut_590_46','evaporator','condenser','evap_guard'}
PL={'module_out_plate','module_out_toggles'};HV='harness_drive'
def run(nm,drop):
    occ=np.zeros_like(R[HV])
    for k,v in R.items():
        if k not in drop and k!=HV:occ|=v
    hv=R[HV]
    sl=occ&hv;hv=hv&~occ
    d=nd.distance_transform_edt(~occ);dh=nd.distance_transform_edt(~hv)
    for r,t in((5.9,'Ø12'),(2.7,'Ø5.6')):
        free=(d>r)&(dh>r-.5)
        seed=np.zeros_like(free);seed[:,:6,:]=free[:,:6,:]
        lab,n=nd.label(free);ids=np.unique(lab[seed]);ids=ids[ids>0];reach=np.isin(lab,ids)
        inn=reach.copy();inn[:,:34+3,:]=False
        t2=reach&(dh<=r+1.5)
        # 앞면 y0 부터 공 중심이 간 길이 (26 방향 BFS 어림)
        msg='닿음 없음';L=np.nan
        if t2.any():
            cur=reach&False;cur[:,:35,:]=reach[:,:35,:];s=0;st=nd.generate_binary_structure(3,1);st2=nd.generate_binary_structure(3,3)
            while not (cur&t2).any() and s<400:cur=nd.binary_dilation(cur,st if s%2 else st2)&reach;s+=1
            p=np.argwhere(cur&t2);L=s*1.3;msg='닿음: 첫 자리 %s, 길이 약 %.0f mm'%((p[0]+[x0,y0,z0]).tolist(),L)
        g=dh[inn].min()-r if inn.any() else None
        q=np.argwhere(inn);print(nm,t,msg,'| 안으로 들어간 칸',int(inn.sum()),'가장 깊은 y',int(q[:,1].max()+y0) if len(q) else '-','선까지 가장 가까이',None if g is None else round(float(g),1))
        if inn.any() and not t2.any():
            i=np.argmin(np.where(inn,dh,1e9));print('    그 자리',(np.array(np.unravel_index(i,inn.shape))+[x0,y0,z0]).tolist())
run('A 모듈 달림',PL)
run('B 모듈 뺌 + 막이 판',MOD)
run('B2 모듈 뺌, 돌림쇠 없이 판만',MOD|{'module_out_toggles'})
run('C 모듈 뺌, 판 없음 (견줌)',MOD|PL)
