"""latest_pnl.md 표와 누설 카드 표를 한 번에 다시 씀. 실행: python3 -B update_all.py "2027-01-01 13:40 KST" """
import re, subprocess, sys, os
H = os.path.dirname(os.path.abspath(__file__)); P = H + '/latest_pnl.md'; run = lambda f, **e: subprocess.run([sys.executable, '-B', f], cwd=H, env={**os.environ, **e}, capture_output=True, text=True, check=True).stdout
run('regen_pnl.py'); R = lambda fire: [re.findall(r'(\d+~\d+) 미국 (-\d+)', l) for l in run('leak_stay.py', FIRE=fire).split('\n') if '숙박 냄' in l or '안 냄' in l][:6]
t, r = R('0'), [x[1] for x in R('1')]
N = [('가 확인된 때만 무료', '안 냄'), ('가', '냄'), ('가+ 누설로 접수한 방문은 모두 무료 (10년)', '안 냄'), ('가+', '냄 (앞 권고)'), ('나 첫 방문 모두 무료', '안 냄'), ('나', '냄')]
s = open(P).read(); i = s.index('|---|---|---|---|\n| 가 확인된') + len('|---|---|---|---|\n'); j = s.index('\n이 표에 든 것')
s = s[:i] + ''.join(f'| {a} | {b} | {m[0][0]} / {m[1][0]} | {m[0][1]} / {m[1][1]} |\n' for m, (a, b) in zip(t, N)) + s[j:]
i = s.index('연 적자 (미국 대당): 숙박비 안 냄'); j = s.index('\n', i)
s = s[:i] + f'연 적자 (미국 대당): 숙박비 안 냄 가 {r[0][0]} ({r[0][1]}), 가+ {r[2][0]} ({r[2][1]}), 나 {r[4][0]} ({r[4][1]}); 냄 가 {r[1][0]} ({r[1][1]}), **가+ {r[3][0]} ({r[3][1]})**, 나 {r[5][0]} ({r[5][1]}).' + s[j:]
q = [l.split('|')[-2].strip() for l in s.split('\n') if l.startswith(('| 2. + 새 줄', '| 3. + 누설 안전'))]
s, n = re.subn(r'새 줄까지 \d+~\d+ \$ → 누설 약속까지 \d+~\d+ \$', f'새 줄까지 {q[2]} $ → 누설 약속까지 {q[3]} $', s); assert n == 1
if len(sys.argv) > 1: s = re.sub(r'\(2027-\d\d-\d\d \d\d:\d\d KST\)', f'({sys.argv[1]})', s, count=1)
open(P, 'w').write(s)
print('새 누설 권고 표는 leak_safe.py·leak_market.py 를 돌려 손으로 고칠 것')
for l in s.split('\n'):
    if re.match(r'\| [1-5]\. ', l): print(re.sub(r' \((?:통신|읽기 메뉴)[^)]*\)', '', l))
print('카드 가+ 냄:', t[3], '소방까지', r[3], '| 가+ 안 냄:', t[2], r[2])
