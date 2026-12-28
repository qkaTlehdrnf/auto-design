import json, sys, collections
sys.path.insert(0, '/mnt/project-files/dryer24/purchasing')
import cost_model as c
P = '/mnt/project-files/dryer24/hp2/out'
parts = json.load(open(f'{P}/parts.json')); fast = json.load(open(f'{P}/fasteners.json'))
R = c.run(c.KOREA); rows = {r['name']: r for r in R['rows']}
mc = json.load(open('/mnt/project-files/dryer24/purchasing/out/module_cost.json'))
DEN = {k: v[0] for k, v in c.MAT.items()}
OVR = {'rear_duct_foam': 1.0}   # 12-24 구매 추정 (원가 모델에 아직 없음)
out = []
for n, v in parts.items():
    r = rows.get(n, {})
    kg = v.get('mass_kg') or r.get('kg')
    if kg is None:
        d = next((DEN[k] for k in DEN if k.lower() in (v['material'] or '').lower()), None)
        kg = v['volume_cm3'] * d / 1000 if d else None
    out.append(dict(id=n, m=v['module'], kind={'custom': '제작', 'cots': '구매품'}.get(v['kind'], v['kind']), mat=v['material'], proc=v['process'],
                    note=v.get('note', ''), step=v['step'], kg=round(kg, 3) if kg else None, cost=round(r.get('unit', OVR.get(n, 0)), 2),
                    tool=round(r.get('tool', 0)), bbox=v['bbox']))
fg = collections.Counter((f['module'], f['spec'], f['kind']) for f in fast)
fl = [dict(m=m, spec=s, kind=k, qty=q) for (m, s, k), q in sorted(fg.items())]
extra = [dict(name=r['name'], m=r['module'], cost=round(r['unit'], 2)) for r in R['rows'] if r['cls'] in ('fastener', 'process', 'pack', 'print', 'labor')]
json.dump(dict(parts=out, fasteners=fl, extra=extra, total_should=round(R['total'], 1), direct=round(R['direct'], 1),
               final=mc['total'], final_note=mc['note'], extras=mc['extras'], tool_total=round(mc['tool_total'])),
          open(sys.argv[1], 'w'), ensure_ascii=False)
print(len(out), len(fl), sum(f['qty'] for f in fl))
