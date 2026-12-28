# 12-27 생산기술·전장: 같은 무리 안에서 (칸 수, 키) 가 겹치면 바꿔 꽂힘 -> 불합격. CAD 부품이 parts.json 에 있는지도 봄
import csv, json, sys, os
H = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(H, 'connector_keys.csv'))))
parts = set(json.load(open(os.path.join(H, '..', 'out', 'parts.json'))).keys()) if os.path.exists(os.path.join(H, '..', 'out', 'parts.json')) else set()
bad = 0; seen = {}
for r in rows:
    k = (r['group'], r['cells'], r['key'])
    if k in seen: print('겹침', seen[k], r['site']); bad += 1
    seen[k] = r['site']
    if parts and r['cad_part'] not in parts: print('CAD 부품 없음', r['site'], r['cad_part']); bad += 1
print(f'커넥터 {len(rows)}, 불합격 {bad}'); sys.exit(1 if bad else 0)
