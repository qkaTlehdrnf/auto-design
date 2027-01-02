"""팬 결과: python3 post_fan.py 케이스 풍량L/s rpm -> fan.json"""
import sys,json,numpy as np,pyvista as pv,math
d,Q,rpm=sys.argv[1],float(sys.argv[2])*1e-3,float(sys.argv[3]); rho=1.18; w=rpm*math.pi/30
r=pv.POpenFOAMReader(d+'/c.foam') if hasattr(pv,'POpenFOAMReader') else pv.OpenFOAMReader(d+'/c.foam')
r.case_type='decomposed'; r.enable_all_patch_arrays(); r.reader.Update(); r.set_active_time_value(r.time_values[-1]); r.cell_to_point_creation=True; m=r.read(); v=m['internalMesh']; b=m['boundary']
def integ(s,f): s=s.compute_cell_sizes(length=False,volume=False); return (f*s['Area']).sum()
pin=b['inlet']; pc=pin.point_data_to_cell_data() if 'p' not in pin.cell_data else pin
s=pin.compute_cell_sizes(length=False,volume=False); p1=(np.asarray(s.cell_data['p'])*s['Area']).sum()/s['Area'].sum(); Ain=s['Area'].sum(); pt1=p1+.5*(Q/Ain)**2
o=b['outlet'].compute_cell_sizes(length=False,volume=False); Uo=np.asarray(o.cell_data['U']); ke=.5*((Uo**2).sum(1)*Uo[:,2]*o['Area']).sum()/(Uo[:,2]*o['Area']).sum()
rt=b['rot'].extract_surface().compute_normals(cell_normals=True,point_normals=False,auto_orient_normals=False,consistent_normals=False).compute_cell_sizes(length=False,volume=False); c=rt.cell_centers().points; n=rt['Normals']; f=rho*np.asarray(rt.cell_data['p'])[:,None]*n*rt['Area'][:,None]; Tp=(c[:,0]*f[:,1]-c[:,1]*f[:,0]).sum()
def L(z,a,bb):
    sl=v.slice(normal='z',origin=(0,0,z)).compute_cell_sizes(length=False,volume=False); q=sl.cell_centers().points; rr=np.hypot(q[:,0],q[:,1]); k=(rr>a)&(rr<bb); U=np.asarray(sl.cell_data['U']); return (rho*(q[:,0]*U[:,1]-q[:,1]*U[:,0])*U[:,2]*sl['Area'])[k].sum(),(U[:,2]*sl['Area'])[k].sum(), (((U**2).sum(1)*.5+np.asarray(sl.cell_data['p']))*U[:,2]*sl['Area'])[k].sum()/(U[:,2]*sl['Area'])[k].sum()
z2=.1414; T2,q2,pt2=L(z2,.0200,.0250); T3,q3,pt3=L(.1575,.0200,.0250)
Tin=L(.1185,0,.012)[0]
out=dict(시각=r.time_values[-1],풍량확인=[Q,q2,q3],전압상승Pa=dict(팬출구정압_빼기_입구전압=round(-pt1*rho),날개뒤전압=round((pt2-pt1)*rho),디퓨저뒤전압=round((pt3-pt1)*rho)),토크_mNm=dict(압력=round(abs(Tp)*1e3,3),각운동량=round((T2-Tin)*1e3,3)),)
P=max(abs(T2-Tin),abs(Tp))*w; out.update(축동력W=round(P,1),날개효율=round((pt2-pt1)*rho*Q/P,3),전체효율_정압기준=round(-pt1*rho*Q/P,3),출구운동에너지Pa=round(ke*rho))
print(json.dumps(out,ensure_ascii=False)); 
if len(sys.argv)>4: json.dump(out,open(sys.argv[4],'w'),ensure_ascii=False,indent=1)
