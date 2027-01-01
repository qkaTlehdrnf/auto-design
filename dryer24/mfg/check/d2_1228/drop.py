# 앞판 묶음을 앞에서 넣고 (z +d) 아래로 d 내려 거는 길: 이미 달린 부품과 겹침
exec(open('/root/mfg/check/d2_1228/probe.py').read().split("print(len(BD)")[0])
import re,json
src=open('/mnt/project-files/dryer24/hp10/d2front.py').read()
sub=re.findall(r'\("(\w+)", "[^"]*", [^,]+(?:, | \+ "[^"]*", )22,',src)+['front_panel','door_catch','door_switch','door_hall','service_cap','fire_buzzer','flap_magnet_1','flap_magnet_2']
sub.append('controller_pcb'); sub=[n for n in dict.fromkeys(sub) if n in BD]; print(len(sub),sub)
late=set(sub)|{n for n in BD if n.startswith(('door_','hinge_','glass','pin_plug','latch','band_drawer','top_panel','rear_panel','water_tank','tank_','plinth_filter','plinth_sponge','plinth_cassette','kick','label','lint_filter','FAST'))}-{'tank_housing','tank_full_hall'}
fix=[n for n in BD if n not in late and BD[n][0][1]<45]
print('붙어 있는 앞쪽 부품',fix)
def test(dy,dz):
    o={}
    for n in sub:
        s=L(n).moved(cq.Location(V(0,dy,dz))); b=BD[n]
        for m in fix:
            q=BD[m]
            if q[0][0]>b[1][0] or q[1][0]<b[0][0] or q[0][1]>b[1][1]+dy or q[1][1]<b[0][1]+dy or q[0][2]>b[1][2]+dz or q[1][2]<b[0][2]+dz: continue
            v=s.intersect(L(m)).Volume()
            if v>.05: o[n+'/'+m]=round(v,1)
    return o
for dy,dz in((0,4),(0,8),(0,10),(-1,10),(-3,10),(-12,10),(-25,10)): print('앞으로',-dy,'위로',dz,test(dy,dz),flush=True)
