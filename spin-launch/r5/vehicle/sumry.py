import json,sys
for f in sys.argv[1:]:
    d=json.load(open(f+'.json'));p=d['parts'];hi=max(p,key=lambda k:p[k]['fiber_max']);lo=min(p,key=lambda k:p[k]['fiber_min']);cf=[k for k in p if 'boss' not in k and k!='tipb'];ti=[k for k in p if k not in cf]
    a=max(cf,key=lambda k:p[k]['fiber_max']);b=min(cf,key=lambda k:p[k]['fiber_min']);c=max(ti,key=lambda k:max(p[k]['fiber_max'],-p[k]['fiber_min']))
    print(f,'CF 인장 %.2f %s 압축 %.2f %s | Ti %.2f %s | u %.1f | 좌굴 %s %s'%(p[a]['fiber_max']*1e3,a,p[b]['fiber_min']*1e3,b,max(p[c]['fiber_max'],-p[c]['fiber_min'])*1e3,c,d['u_max'],[round(v,2) for v in d.get('buckling',[])],d.get('mode1_at','')),{k:d[k] for k in('ax_g','ay_g','cd_nose_model','CNa_nose_model','residual','thrust_kN') if k in d})
