"""결과 모으기와 그림"""
import sys,json,csv,numpy as np
sys.path[:0]=['/mnt/project-files/spin-launch/aero']
import theory,mesh
from split import split
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
[fm.fontManager.addfont(f) for f in fm.findSystemFonts() if 'Nanum' in f]
plt.rcParams.update({'font.family':'NanumGothic','axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#c8c8c8','text.color':'#191919','axes.labelcolor':'#666666','xtick.color':'#666666','ytick.color':'#666666','axes.grid':True,'grid.color':'#ececec','axes.axisbelow':True,'font.size':11,'axes.titlelocation':'left','figure.dpi':150})
C1,C2,C3='#257de0','#f47230','#00b894'; W='/home/user/w/aero/'
def last(n,ks):
    r=list(csv.reader(open(W+n+'/history.csv'))); H=[h.strip().strip('"') for h in r[0]]; a=np.array([[float(x[H.index(k)]) for k in ks] for x in r[1:] if len(x)==len(H)]); return a[-60:].mean(0),a[-60:].std(0)
R=dict(cfd={n:split(n) for n in ('bm','bf','im','sel')}); base=.033
for n in ('bm','bf','im','sel'): d=R['cfd'][n]; d['body_total']=d['nose']+d['cone']+d['aft']+d['friction']
R['base_cd_AUSM_medium']=base; R['cd_total_medium']=R['cfd']['bm']['body_total']+base; R['cd_total_fine']=R['cfd']['bf']['body_total']+base
th=np.radians(7.805); R['theory']=dict(cone_angle_deg=7.805,taylor_maccoll_cp=float(theory.cone(6.213,th)[2]),shock_deg=float(theory.cone(6.213,th)[0]),friction_vanDriest2=float(theory.cf_vd2(6.213,1.37e9,600/284.)*21.93/.50265))
def st(n,aoa,cg):
    (cd,cl,cm),s=last(n,['CD','CL','CMy']); a=np.radians(aoa); cn=2*(cl*np.cos(a)+cd*np.sin(a)); return dict(aoa=aoa,CD_wave_only=2*cd,CNa=cn/a,xcp=-2*cm*.8/cn,cg=cg,margin_cal=(-2*cm*.8/cn-cg)/.8,CL_noise_sd=2*s[1])
CGb=(4255*6.56+501*3.1+80*1.7+164*1.9)/5000; k=170
cg=lambda x:(CGb*4830+k*x)/5000
R['cg_layout']=dict(stage1=[4255,6.56],stage2=[501,3.1],fairing=[80,1.7],payload=[164,1.9],cg_body=CGb,note='1단 추진제 4.2~8.8 m 배치 가정, 앞서 쓴 6.44 m를 대체')
R['stability']={'치마 없음':st('e_bare',2,CGb),'몸통 치마 D1.4 L1.0':st('e_f14',2,cg(9.5)),'몸통 치마 D1.4 L3.0':st('e_f14L',2,cg(8.7)),'몸통 치마 D1.6 L3.0':st('e_f16L',2,cg(8.7)),'꼬리 연장 치마 D1.4 L2.5':st('e_sel',2,cg(11.3))}
try: R['selected_fine_mesh_FIRST_ORDER_only']=st('e_self',2,cg(11.3))
except Exception: pass
I=5000*100/12; b=R['stability']['치마 없음']; K=2.549e6*.50265*b['CNa']*(b['cg']-b['xcp']); R['no_tail_growth_time_ms']=1e3*(I/K)**.5
R['tail']=dict(kg=170,basis='펼침 면적 8.7 m2 x 15 kg/m2 + 기구 40 kg (추정)',cd_wave=R['cfd']['sel']['aft'],cd_friction=R['cfd']['sel']['friction']-R['cfd']['bm']['friction'],cd_base=base*((.7/.4)**2-1)); R['tail']['cd_total']=R['tail']['cd_wave']+R['tail']['cd_friction']+R['tail']['cd_base']
R['payload']=[json.loads(l) for f in ('p30','p35','pvar','p35_5170') for l in open(f'{f}.json') if l.strip()]
R['payload_no_tail_kd1.1']=161.14; R['payload_no_tail_kd1.0']=164.01
json.dump(R,open('results.json','w'),indent=1,default=float,ensure_ascii=False)
print(json.dumps({k:v for k,v in R.items() if k not in('payload',)},indent=0,default=float,ensure_ascii=False))
f,ax=plt.subplots(figsize=(8,4))
for n,c,l in (('bm',C1,'CFD 15,200칸'),('bf',C2,'CFD 34,200칸')):
    r=list(csv.DictReader(open(W+n+'/surface.csv'))); x=np.array([float(a['x']) for a in r]); cp=np.array([float(a['Pressure_Coefficient']) for a in r]); o=np.argsort(x); ax.plot(x[o],cp[o],color=c,lw=2,label=l,ls='-' if n=='bm' else '--')
t=R['theory']['taylor_maccoll_cp']; ax.plot([.05,2.6],[t,t],color='#191919',lw=1.2,ls=':',label='뾰족 원뿔 이론값'); ax.set_ylim(-.02,.12); ax.set_xlim(0,10); ax.set_xlabel('앞끝에서 거리 (m)'); ax.set_ylabel('압력 계수'); ax.legend(frameon=False); ax.set_title('방출 직후(마하 6.2, 고도 600 m) 표면 압력. 앞끝 1.8은 잘림'); f.tight_layout(); f.savefig('surface_cp.png'); plt.close()
f,ax=plt.subplots(figsize=(8.6,3.8)); S=R['stability']; nm=list(S)
v=[S[n]['margin_cal'] for n in nm]; b=ax.barh(range(len(nm)),v,color=C1,height=.55); ax.axvline(0,color='#191919',lw=1); ax.axvline(.5,color='#191919',lw=1.2,ls='--',ymax=.93,zorder=0); ax.text(.54,-.72,'목표 +0.5'); ax.set_yticks(range(len(nm)),nm); ax.invert_yaxis(); ax.grid(axis='y',visible=False)
[ax.text(-.08 if q>0 else q-.06,i,f'{q:+.2f}',ha='right',va='center') for i,q in enumerate(v)]; ax.set_xlim(-3.7,1.4); ax.set_ylim(4.5,-1); ax.set_xlabel('안정 여유 (몸통 지름의 배수, 오른쪽이 안정)'); ax.set_title('꼬리 모양별 정적 안정 여유 (마하 6.2, 받음각 2도)'); f.tight_layout(); f.savefig('stability.png'); plt.close()
P=R['payload']; g=lambda m,a:[p['payload'] for p in P if p['m0']==m and p['ang']==a][0]
f,ax=plt.subplots(figsize=(8,3.9)); L=[('치마 없음, 30도\n(불안정)',161.1),('치마, 30도',g(5000,30)),('치마, 35도',g(5000,35)),('치마, 40도',g(5000,40)),('치마를 5 t에 더함\n(5,170 kg), 35도',g(5170,35))]
b=ax.bar(range(5),[q[1] for q in L],color=['#b5b5b5']+[C1]*4,width=.55); ax.bar_label(b,fmt='%.0f',padding=2); ax.axhline(150,color='#191919',lw=1.2,ls='--'); ax.set_xlim(-.5,5.2); ax.text(5.15,152,'목표 150',ha='right'); ax.set_xticks(range(5),[q[0] for q in L]); ax.grid(axis='x',visible=False); ax.set_ylim(0,190); ax.set_ylabel('페이로드 (kg)'); ax.set_title('안정용 꼬리 치마를 단 뒤의 페이로드'); f.tight_layout(); f.savefig('payload_tail.png'); plt.close()
import pyvista as pv; m=pv.read(W+'sel/vol_solution.vtu'); pts=m.points; tri=m.triangulate(); c=tri.cells.reshape(-1,4)[:,1:]
f,ax=plt.subplots(figsize=(9,3.3)); q=ax.tripcolor(pts[:,0],pts[:,1],c,np.log10(m['Pressure']/94322),shading='gouraud',cmap='Blues',vmin=-.3,vmax=1.2,rasterized=True); ax.set_aspect('equal'); ax.set_xlim(-.3,12.5); ax.set_ylim(0,2.8); ax.grid(False); cb=f.colorbar(q,ax=ax,fraction=.012,pad=.01); cb.set_label('주변 압력의 몇 배 (10의 거듭제곱)',fontsize=8); ax.set_xlabel('앞끝에서 거리 (m)'); ax.set_ylabel('반지름 (m)'); ax.set_title('꼬리 치마를 편 모습의 압력 (아래 흰 부분이 발사체)'); f.tight_layout(); f.savefig('pressure_field.png')
