"""27인치 230 V 네 시장의 벽 전류·꼭지·방열 (elec27.py 의 식 그대로). 어림, 측정 없음."""
import io,contextlib
D='/mnt/project-files/dryer27/electronics'
G={'__name__':'e','__file__':D+'/elec27.py'}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(open(D+'/elec27.py',encoding='utf-8').read(),'e','exec'),G)
K=G['K']
def pt(P,V,hz,fan=160,aux=10):
    I,E,L=G['ipm'](45,hz,P);bus=P+L+fan+G['DR']+aux+15/.8;q=G['g']['pfc'](V,bus,.180,5e-6);Pin=bus/.955;A=Pin/V/.99
    return f'{Pin:.0f} W {A:.2f} A 꼭지 {A*1.414+2:.1f} A 열 {q["sink"]+L:.0f} W'
if __name__=='__main__':
    for n,V in(('미국·캐나다 102',102),('한국 220',220),('한국 198',198),('EU·영국·호주 230',230),('EU·영국 207',207),('호주 216',216),('최고 253',253)):
        print(n); [print('   ',s,pt(P,V,hz)) for s,P,hz in(('55.7Hz 64도 묶음 708',708,55.7),('55.7Hz 묶지 않음 738',738,55.7),('70Hz 묶지 않음',K*700,70))]
    for c in(330,470): print(c,'uF 돌입 에너지 J (253 V)',round(.5*c*1e-6*(253*1.414)**2,1),' 264 V',round(.5*c*1e-6*(264*1.414)**2,1))
