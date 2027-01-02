import sys; sys.path.insert(0,'/mnt/project-files/vacuum/calc')
import vcalc as v
S=v.S; other=3.1e6; cyc=27.1e6
print('배터리 출력별 시간(분):',{P:round(v.runtime(P)[0],1) for P in(380,350,330,310,300,290,280,270)})
for f in(1,.7,.56,.5,.45,.4,.3):
    S['k_int']=cyc*f+other
    print('사이클론 손실 x%.2f'%f,{P:(round(a[0]),round(a[1],1),round(a[4])) for P in(350,300,280,260,240) for a in[v.airwatt(P)]})
