#!/usr/bin/env python3
"""부서 규칙·노하우 보관소 도구. 원본은 rules/<부서>.yaml 이다.
  kb.py check                                    양식 검사와 빈칸 집계
  kb.py find 단어 [단어...]                       모든 부서에서 찾기
  kb.py list --다음 다른제품|가전|건조기|이제품|발사체 [--때 외형,전장] [--부서 QA]   다음 설계용 점검표 (마크다운)
  kb.py add 부서 '{"규칙": "...", ...}'            새 항목 (번호는 자동)
  kb.py retire 번호 "지운 이유" [--대신 번호]       지우기 (줄은 남는다)
  kb.py page                                     찾아보기 화면 index.html 다시 만들기"""
import sys, json, re, argparse, datetime, pathlib, os
import yaml, signal
if hasattr(signal, "SIGPIPE"): signal.signal(signal.SIGPIPE, signal.SIG_DFL)
D = pathlib.Path(__file__).resolve().parent
KEYS = ['번호','종류','상태','범위','때','규칙','근거','확인','지우는 조건','함께 볼 것','옛 번호','날짜','제품']
NEED = ['번호','종류','상태','범위','때','규칙','근거','날짜']
KIND, STATE = ['규칙','노하우'], ['사용','잠정','폐기']
SCOPE = ['공통','가전','건조기','제품']
WHEN = ['시작','사양','형상','외형','전장','시험','원가','공급사','시장','규정','수리','보고']
NEXT = {'다른제품': SCOPE[:1], '가전': SCOPE[:2], '건조기': SCOPE[:3], '이제품': SCOPE, '발사체': ['공통', '제품']}
PROD = {'발사체': '회전 발사체'}   # 범위가 제품인데 "제품" 칸이 비면 지금 만드는 건조기
def load():
    o = ['PRJ','ENG','QA','PERF','ELE','DES','MFG','PUR','MKT','REG','SVC','LAW','CTQ']
    P = sorted((D/'rules').glob('*.yaml'), key=lambda p: (o.index(p.stem) if p.stem in o else 99, p.stem))
    return {p.stem: yaml.safe_load(p.read_text('utf-8')) for p in P}
def save(code, doc):
    p = D/'rules'/f'{code}.yaml'; t = p.with_suffix('.tmp')
    t.write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=1000), 'utf-8'); os.replace(t, p)
def check(docs):
    err, ids = [], set()
    for c, d in docs.items():
        for r in d['항목']:
            n = r.get('번호', '?')
            if n in ids: err.append(f'{n}: 번호가 겹침')
            ids.add(n)
            if not re.fullmatch(c + r'-\d{2,3}', n): err.append(f'{n}: 번호 모양이 {c}-NN 이 아님')
            err += [f'{n}: "{k}" 가 비어 있음' for k in NEED if not r.get(k)]
            err += [f'{n}: 모르는 칸 "{k}"' for k in r if k not in KEYS]
            for k, ok in (('종류', KIND), ('상태', STATE), ('범위', SCOPE)):
                if r.get(k) not in ok: err.append(f'{n}: {k} 는 {ok} 가운데 하나')
            err += [f'{n}: 때 "{w}" 는 목록에 없음' for w in r.get('때', []) if w not in WHEN]
    for d in docs.values():
        for r in d['항목']:
            err += [f'{r["번호"]}: 함께 볼 것 {x} 가 없음' for x in r.get('함께 볼 것', []) if x not in ids]
    return err
def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('cmd', choices=['check','find','list','add','retire','page']); a.add_argument('args', nargs='*')
    a.add_argument('--다음', default='건조기', choices=list(NEXT)); a.add_argument('--때', default=''); a.add_argument('--부서', default=''); a.add_argument('--대신', default='')
    o = a.parse_args(); docs = load(); today = datetime.date.today().isoformat()
    if o.cmd == 'check':
        e = check(docs); print('\n'.join(e) or '양식 오류 0건')
        print(f'{"부서":<6}{"사용":>5}{"잠정":>5}{"폐기":>5}{"확인 빈칸":>8}{"지우는 조건 빈칸":>10}')
        for c, d in docs.items():
            R = d['항목']; L = [r for r in R if r['상태'] != '폐기']
            print(f'{c:<8}', *(f'{sum(r["상태"] == s for r in R):>6}' for s in STATE), f'{sum(not r.get("확인") for r in L):>8}{sum(not r.get("지우는 조건") for r in L):>12}')
        sys.exit(bool(e))
    if o.cmd == 'find':
        for d in docs.values():
            for r in d['항목']:
                if all(w in json.dumps(r, ensure_ascii=False) for w in o.args): print(f'{r["번호"]} [{r["상태"]}·{r["범위"]}] {r["규칙"]}\n    근거: {r["근거"]}')
    if o.cmd == 'list':
        when, dep = set(filter(None, o.때.split(','))), set(filter(None, o.부서.split(',')))
        if when - set(WHEN): sys.exit(f'때는 {WHEN} 가운데서')
        for c, d in docs.items():
            R = [r for r in d['항목'] if r['상태'] != '폐기' and r['범위'] in NEXT[o.다음] and (r['범위'] != '제품' or r.get('제품') == PROD.get(o.다음)) and (not when or when & set(r['때'])) and (not dep or c in dep)]
            if R: print(f'\n## {d["부서"]}\n')
            for r in R: print(f'- [ ] **{r["번호"]}** {"(잠정) " if r["상태"] == "잠정" else ""}{r["규칙"]}' + (f' (확인: {r["확인"]})' if r.get('확인') else ''))
    if o.cmd == 'add':
        c, r = o.args[0], json.loads(o.args[1]); d = docs[c]
        lo, hi = (101, 900) if r.get('종류') == '노하우' else (1, 99)
        used = [int(x['번호'].split('-')[1]) for x in d['항목']]
        r = {'종류': '규칙', '상태': '사용', '날짜': today, **r, '번호': f'{c}-{max([u for u in used if lo <= u <= hi] or [lo - 1]) + 1:02d}'}
        d['항목'].append({k: r[k] for k in KEYS + [k for k in r if k not in KEYS] if r.get(k)})
        e = check(docs)
        if e: sys.exit('넣지 않음:\n' + '\n'.join(e))
        save(c, d); print(r['번호'])
    if o.cmd == 'retire':
        n, why = o.args[:2]; c = n.split('-')[0]
        r = next((x for x in docs[c]['항목'] if x['번호'] == n), None) or sys.exit(f'{n} 없음')
        r['상태'] = '폐기'; r['근거'] += f' / 지운 이유 ({today}): {why}'
        if o.대신: r['함께 볼 것'] = sorted({*r.get('함께 볼 것', []), o.대신})
        e = check(docs)
        if e: sys.exit('지우지 않음:\n' + '\n'.join(e))
        save(c, docs[c]); print('폐기', n)
    if o.cmd == 'page':
        data = [{**r, 'd': d['부서']} for d in docs.values() for r in d['항목']]
        opn = yaml.safe_load((D/'open_items.yaml').read_text('utf-8'))
        js = lambda x: json.dumps(x, ensure_ascii=False, default=str).replace('<', '\\u003c')
        t = (D/'page_template.html').read_text('utf-8').replace('/*DATA*/[]', js(data)).replace('/*OPEN*/[]', js(opn)).replace('/*DATE*/', today)
        (D/'index.html').write_text(t, 'utf-8'); print('index.html', len(data))
if __name__ == '__main__': main()
