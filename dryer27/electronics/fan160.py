"""27인치 송풍 160 W 일 때 102 V 전류 (elec27.py 의 식 그대로). 어림, 측정 없음."""
import io,contextlib,math
D='/mnt/project-files/dryer27/electronics'
G={'__name__':'e','__file__':D+'/elec27.py'}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(open(D+'/elec27.py',encoding='utf-8').read(),'e','exec'),G)
def amp(P,fan,V,hz=55.7,aux=0,dr=G['DR']):
    I,E,L=G['ipm'](45,hz,P);bus=P+L+fan+dr+aux+15/.8;return bus/.955/V/.99
K=G['K']
print('압축기 W \\ 송풍 W',[118,145,160,176])
for n,P in(('모의 최고 612',612),('모의 35도 방 634',634),('64도에서 묶음 708',708),('가장 무거운 점 738',K*10*55.7)):
    print(n,[round(amp(P,f,102),2) for f in(118,145,160,176)],'보조 팬 10 W 더하면',[round(amp(P,f,102,aux=10),2) for f in(160,176)])
print('12 A 에 들어가는 압축기 W:',{f:next(p for p in range(900,400,-1) if amp(p,f,102)<=12) for f in(145,160,176)},'11.7 A (모터 편차 몫):',{f:next(p for p in range(900,400,-1) if amp(p,f,102)<=11.7) for f in(145,160,176)})
for hz in(50,52.5,53,54): print(hz,'Hz 가장 무거운 점',[round(amp(K*10*hz,f,102,hz),2) for f in(160,176)])
print('120 V',[round(amp(738,f,120),2) for f in(160,176)],'108 V',[round(amp(738,f,108),2) for f in(160,176)])
