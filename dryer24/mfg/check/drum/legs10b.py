"""고른 다리 길: 드라이어 12 앞으로, 입구 다리 (541,306), 증발기 다리 (485,302) z285 로 넘어감"""
from legs10 import *
sk=('capillary_cap','capillary_tube','filter_drier','drum_lifters_x3','dis_pclip_1')
dsh=S['drum_shell'][0]
def show(k,t,sk=sk): print(k,near(t,26,sk),'드럼',round(t.distance(dsh),1),flush=True)
show('입구',tube([(560,345,296),(560,345,284),(541,306,262),(541,306,88)],2))
for z in(280,283,286):
    show(f'증발기 가로 z{z}',tube([(485,302,z),(460,240,z),(443,206,z)],14))
show('증발기 세로',tube([(485,302,40),(485,302,283)],14))
show('끝 내림',tube([(442.5,204,283),(442,198,262)],14))
ev=tube([(485,302,40),(485,302,283),(460,240,283),(443,206,283),(442,198,262)],2)
for n in('compressor_R290','pipe_discharge','drum_motor','pipe_suction','drum_belt','pipe_aux_out','ntc_evap_in','hp_module_upper'): print(n,round(ev.distance(S[n][0]),1))
m=cq.importers.importStep(D+'drum_motor.step').val()
print('모터 흔들 때',[round(ev.distance(m.rotate(V(575,0,140),V(575,1,140),a)),1) for a in(-14.5,14.5)])
# 지지 기둥 (덮개와 한 몸)
for k,b in {'집게 기둥 A':(531,541,296,304,86,196),'집게 기둥 B':(487,497,304,312,86,196)}.items():
    c=cq.Workplane('XY').box(b[1]-b[0],b[3]-b[2],b[5]-b[4],centered=False).translate((b[0],b[2],b[4])).val();show(k,c)
h=S['harness_sensor'][0];hd=S['harness_drive'][0]
W=cq.Workplane('XY').box(80,80,260).translate((500,305,154)).val();print('다리 밑 배선',[(n,round(W.distance(S[n][0]),1)) for n in S if any(k in n for k in('harness','motor','wire','conn','ntc','hps'))])
t=S['capillary_tube'][0];c=t.intersect(cq.Workplane('XY').box(60,60,60).translate((515,320,280)).val()).BoundingBox();print('코일 지금 z',c.zmin,c.zmax)
