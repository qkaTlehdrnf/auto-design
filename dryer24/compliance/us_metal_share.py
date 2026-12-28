"""미국산 금속 85 % 조건 (232조 10 %) 이 되는지: hp10/out/weight10.json 의 금속 무게로 어림. 체결 부품·전선은 빠져 있음"""
import json, os
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = json.load(open(os.path.join(D, 'hp10/out/weight10.json')))['parts']
KEY = ('SECC', 'SPCC', 'STS', 'S45C', 'Cu', 'AL', 'ADC', '강')
NOT = ('펠트', 'PP +', '강화', '고무')
g = {'강판·드럼 등 강': 0, '열교환기·관 (구리+알루미늄)': 0, '압축기': 0, '모터 (드럼·송풍)': 0}
for n, p in P.items():
    m, k = p['material'], p['kg'] or 0
    if 'compressor' in n and 'R290' in n: g['압축기'] += k
    elif n in ('drum_motor', 'fan_motor_extrotor'): g['모터 (드럼·송풍)'] += k
    elif m.startswith('Cu') or m.startswith('AL') or m.startswith('ADC'): g['열교환기·관 (구리+알루미늄)'] += k
    elif m.startswith(KEY) and not any(x in m for x in NOT): g['강판·드럼 등 강'] += k
t = sum(g.values())
for k, v in g.items(): print(f'{k}: {v:.1f} kg, {v/t*100:.1f} %')
a = g['압축기'] + g['모터 (드럼·송풍)']
print(f'금속 합 {t:.1f} kg. 압축기와 모터만 수입이면 미국산 최대 {(t-a)/t*100:.1f} %, 압축기만 수입이면 {(t-g["압축기"])/t*100:.1f} %, 강판만 미국산이면 {g["강판·드럼 등 강"]/t*100:.1f} %')
for v in (15, 20): print(f'압축기·모터의 {v} % 가 금속이 아니라고 보면 {(t-a)/(t-a*v/100)*100:.1f} %')
# 세관 안내 (CSMS 68855869): 목록의 금속마다 따로 85 %. 건조기는 강과 알루미늄 (구리는 목록에 없음). 압축기·모터·체결의 재질 나눔은 가정
print('\n금속마다 따로 (강 / 알루미늄), 가정: 압축기 강 6.6 알 0.4, 모터 강 2.1 알 0.2, 체결 등 강 0.8, 열교환기 알 비율 45 %')
S = g['강판·드럼 등 강']; A = sum((p['kg'] or 0) * (.45 if 'Cu' in p['material'] and 'Al' in p['material'] else 1 if p['material'][:2] in ('AL', 'AD') else 0) for p in P.values())
CS, CA, MS, MA, FS = 6.6, .4, 2.1, .2, .8
TS, TA = S + CS + MS + FS, A + CA + MA
for n, s, a in (('강판만', S, 0), ('강판+열교환기 알루미늄', S, A), ('+모터', S + MS, A + MA), ('+모터+체결', S + MS + FS, A + MA), ('+압축기까지', TS, TA)):
    print(f'{n}: 강 {s/TS*100:.1f} %, 알루미늄 {a/TA*100:.1f} %')
print(f'압축기만 수입일 때 85 % 를 지키는 압축기 강 최대 {TS*.15/.99:.1f} kg 근처, 알루미늄은 수입분 {TA*.15:.2f} kg 까지 (알 합 {TA:.2f} kg)')
