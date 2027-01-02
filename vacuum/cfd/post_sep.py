"""먼지 분리부 압력 손실: python3 post_sep.py 케이스 풍량L/s [json]"""
import sys,json,math,numpy as np,pyvista as pv
d,Q=sys.argv[1],float(sys.argv[2])*1e-3; rho=1.18; r=pv.POpenFOAMReader(d+'/c.foam'); r.case_type='decomposed'; r.enable_all_patch_arrays(); r.reader.Update(); T=r.time_values[-1]; r.set_active_time_value(T); b=r.read()['boundary']
def av(n):
    s=b[n].compute_cell_sizes(length=False,volume=False); p=np.asarray(s.cell_data['p']); a=s['Area']; return (p*a).sum()/a.sum(),a.sum()
pi,Ai=av('inlet'); po,Ao=av('outlet'); pt=pi+.5*(Q/Ai)**2; o=dict(시각=T,입구전압_빼기_출구정압Pa=round((pt-po)*rho),k=round((pt-po)*rho/Q**2),입구면적mm2=round(Ai*1e6,1),출구면적mm2=round(Ao*1e6,1)); print(json.dumps(o,ensure_ascii=False))
if len(sys.argv)>3: json.dump(o,open(sys.argv[3],'w'),ensure_ascii=False,indent=1)
