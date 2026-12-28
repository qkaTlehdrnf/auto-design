exec(open('cand.py').read().split("print('밖 귀")[0])
F=json.load(open(R+'fasteners.json'))
EB=[n for n in P if P[n]['step'] in(11.5,11.6)]
allm=mg([n for n in P if P[n]['step']<=11.6])
for f in F:
    if f['name'].startswith(('scr_ebox','scr_mod_145')):
        s=np.array(f['p'],float)-np.array(f['axis'],float)*4.2
        print(f['name'],[(2*r,q(allm,trimesh.creation.cylinder(radius=r,segment=[s,s-np.array(f['axis'],float)*350],sections=24))) for r in(3.5,5,6)])
E1=[n for n in EB if P[n]['step']==11.5]
def sw(movers,stat,vec,ds):
    m=mg(stat);h={}
    for d in ds:
        T=np.eye(4);T[:3,3]=np.array(vec,float)*d
        for n in movers:
            for k in m.in_collision_single(A[n],T,return_names=True)[1]:h.setdefault((n,k),[]).append(d)
    return {k:(v[0],v[-1]) for k,v in h.items()}
ds=[0,.5,1,2,4,8,15,25,40,60,90,130,180,250]
base=[n for n in P if P[n]['step']<=11]
MOD=[n for n in('hp_module_lower','hp_module_upper','hp_pallet') if n in P]
print('전기함 먼저, 모듈 내리기',sw(MOD,EB,[0,0,1],ds))
print('모듈 먼저, 전기함 위에서',sw(EB,[n for n in base if n!='base_pan'],[0,0,1],ds))
# 앞판 밀기: 앞판과 앞판에 딸린 것
FP=[n for n in P if P[n]['step']==22]; print('step22',FP)
print('앞판',sw(['front_panel'],[n for n in P if P[n]['step']<22],[0,-1,0],[1,2,4,8,15,30,60,100]))
print('캡 나사',[f['name'] for f in F if 'cap' in f['name'] or 'serial' in f['name']])
for n in('serial_port','serial_sleeve','e50_button','service_cap','bus_test_points','drum_hall_magnet','drum_hall_sensor','tank_full_reed','door_hall','fire_buzzer'):print(n,A[n].bounds.round(1).tolist(),P[n]['note'][:130])
# 탐침 Ø12 단자 위
b=A['bus_test_points'];print([c.bounds.round(1).tolist() for c in b.split()])
nl=mg([n for n in P if P[n]['step']<=11.5])
for c in b.split():
    x,y=c.bounds.mean(0)[:2];z=c.bounds[1][2];print((round(x,1),round(y,1)),q(nl,trimesh.creation.cylinder(radius=6,segment=[[x,y,z+.3],[x,y,z+200]],sections=24)))
# 드럼 자석 회전 대 뒤 칸막이
st=mg([n for n in P if P[n]['step']<16 and n!='drum_hall_magnet']);h={}
for a in range(0,360,3):
    T=trimesh.transformations.rotation_matrix(np.radians(a),[0,1,0],[300,0,538])
    for k in st.in_collision_single(A['drum_hall_magnet'],T,return_names=True)[1]:h.setdefault(k,[]).append(a)
print('자석 회전',{k:(len(v)) for k,v in h.items()})
print('드럼 삽입 때 자석', sw(['drum_hall_magnet'],[n for n in P if P[n]['step']<16 and n!='drum_hall_magnet'],[0,-1,0],[0,2,5,10,20,50,100,200,400]))
