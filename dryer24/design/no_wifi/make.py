# 끝난 일 (2027-01-01 17:46 UTC): 서비스가 뒤에 글을 더 고쳤으므로 다시 돌리지 말 것. 원본은 service/codes/*.csv. (베낀 곳에서 돌려 보니 옛 글을 못 찾아 아무것도 안 바꾸고 멈춤)
# 와이파이 빼기 (사용자 결정 2027-01-01 16:00 UTC) 를 고객 글에 넣음. python make.py --apply (두 번 돌려도 같음)
import csv, sys, re, os
H = os.path.dirname(os.path.abspath(__file__)); D = H + '/../../service/codes/'
def rd(f): return list(csv.reader(open(D + f, encoding='utf-8-sig', newline='')))
def wr(f, T):
    with open(D + f, 'w', encoding='utf-8', newline='') as o: csv.writer(o, lineterminator='\n').writerows(T)
def sub(s, a, b):
    if a in s: return s.replace(a, b)
    assert b == '' or b in s, ('못 찾음', a[:50]); return s
TAG = '[01-01 와이파이 빼기 반영] '
NO = '[쓰지 않음: 01-01 사용자 결정으로 와이파이를 뺌. 기록으로만 둠] '
M = rd('manual_text.csv'); ix = {r[0]: r for r in M}
def ed(k, c, *ab):
    r = ix[k]
    for a, b in ab: r[c] = sub(r[c], a, b)
def tag(k, t):
    if not ix[k][3].startswith(t): ix[k][3] = t + ix[k][3]
ed('운전 중 정전', 1, ('건조기 화면과 앱이 알려', '건조기가 알려')); ed('운전 중 정전', 2, ('The dryer display and the app cannot', 'The dryer cannot'))
K = '팔거나 넘기기 전 지우기'
ed(K, 1, ('이 기능은 앱 연결, Wi-Fi 정보, 예약,', '이 기능은 예약,'), ('필요한 값은 지우기 전에 앱에서 파일로 저장하세요.', '필요한 값은 지우기 전에 내 제품 메뉴에서 읽어 적거나 서비스에 파일로 요청하세요.'),
   (' 제품이 인터넷에 연결되어 있지 않으면 서버의 마지막 상태는 앱에서 제품을 삭제해야 지워집니다.', ''))
ed(K, 2, ('This erases the app connection, Wi-Fi details, scheduled start, last cycle and your settings.', 'This erases the scheduled start, last cycle and your settings.'),
   ('If you want to keep any values, save them as a file in the app first.', 'If you want to keep any values, read them in the My Dryer menu and write them down first, or ask service for a file.'),
   (' If the dryer is not connected to the internet, delete it in the app to erase its last status from the server.', ''))
ed(K, 3, (' 앱에도 같은 글. 마지막 문장 (서버) 은 전장이 맞다고 확인 (12-31).', '')); tag(K, TAG)
K = '상담 문구 드럼 점검 (E47, E22)'
ed(K, 1, ('예약과 앱 시작은 막혀 있습니다.', '예약은 막혀 있습니다.')); ed(K, 2, ('Delayed start and the app are blocked.', 'Delayed start is blocked.'))
ed('기사 절차 다른 제품의 주 기판을 달았을 때 (중고 기판)', 1, ('Wi-Fi, 앱 연결, 설정을 다시 해야 함', '설정을 다시 해야 함'))
ed('기사 절차 드럼 회전과 벨트 (E22·E47)', 1, ('예약·원격 시작이 계속', '예약이 계속'))
for k in ('앱과 원격 기능', '접수·안내 절차 보안 지원', '앱 알림 한 줄 E31'): tag(k, NO)
K = [k for k in ix if k.startswith('앱과 원격 기능이 없는 제품') or k == '저장된 값과 프로그램 업데이트']; r = ix[K[0]]; r[0] = '저장된 값과 프로그램 업데이트'
r[1] = sub(r[1], '이 건조기에는 Wi-Fi 와 앱 기능이 없습니다. 인터넷에 연결되지 않으며 모든 코스를 건조기에서 씁니다.', '이 건조기는 인터넷에 연결되지 않습니다. 모든 코스를 건조기에서 씁니다.')
r[1] = sub(r[1], ' 보안 지원은 {달, 해} 까지입니다.', ' {EU 만: 보안 지원은 {달, 해} 까지입니다.}') if '{EU 만' not in r[1] else r[1]
r[2] = sub(r[2], 'This dryer has no Wi-Fi and no app. It does not connect to the internet, and you use every program at the dryer.', 'This dryer does not connect to the internet. You use every program at the dryer.')
r[2] = sub(r[2], ' Security support ends in {MONTH YEAR}.', ' {EU only: Security support ends in {MONTH YEAR}.}') if '{EU only' not in r[2] else r[2]
r[3] = TAG + '여섯 시장 모두 씀. EU 만 기사용 단자 때문에 보안 지원 끝 날짜를 공개 (놓는 해 + 10년, 인증 120·123절), 나머지 시장은 그 문장을 뺌. 웹 주소는 미정. "나중에 원격 기능이 됩니다" 라고 적지 않음'
K = '상담 절차 원격 기능이 없는 제품'; r = ix[K]
r[1] = sub(r[1], '1. 제품 번호로 원격 기능이 없는 제품인지 봄. 앱을 깔라고 하거나', '1. 모든 제품에 원격 기능이 없음. 앱을 깔라고 하거나'); r[1] = sub(r[1], '89행 3번부터 (앱 이야기는 뺌)', '89행 3번부터'); tag(K, TAG)
K = '접수 절차 앱 없는 고객이 제품의 값을 달라고 할 때'; r = ix[K]
i, j = r[1].find(' 2. 앱을 쓸 수 있으면'), r[1].find(' 3. 앱을 쓰지 않으면 건조기의')
if i > 0: r[1] = r[1][:i] + ' 2. (뺌)' + ' 3. 건조기의' + r[1][j + len(' 3. 앱을 쓰지 않으면 건조기의'):]
ed(K, 1, ('EU·영국: 앱의 "내 제품 기록 전체 저장" 으로 받게 함. 앱이 없거나 휴대폰이 연결되지 않으면 읽기 메뉴의', 'EU·영국: 읽기 메뉴의'), ('한국: 앱에서는 꺼져 있으니 고객이 청하면', '한국: 고객이 청하면'))
ed(K, 3, ('[앱 이야기는 원격 기능이 있는 제품만. 없는 제품은 100행을 먼저 봄]', '[100행을 먼저 봄]'), (' b10 은 WPA3 전용 (전장 display_module.md 6절).', '')); tag(K, TAG)
ed('빠른 안내 (설명서 첫 장): 남은 시간', 3, (' 앱의 운전 화면에도 같은 문장 (app_events.csv)', ''))
N = ['예약이 취소되는 때', '예약한 뒤 문을 열거나, 정전이 되거나, 24시간이 지나면 예약이 취소되어 건조가 시작되지 않습니다. 건조하려면 다시 예약하거나 시작을 누르세요. 바로 건조하지 않으면 젖은 빨래를 꺼내 널어 주세요.',
     'Opening the door, a power cut or 24 hours passing cancels a delayed start, and the dryer will not run. To dry the load, set the delayed start again or press Start. If you do not dry it right away, take the wet laundry out and hang it up.',
     TAG + '앱 알림으로만 알리던 것 (app_events.csv 2~4행) 을 설명서로 옮김. 코스 안내의 예약 자리에 넣음. 서비스 확인 전']
if N[0] not in ix: M.append(N)
# 번호 안내
C = rd('codes.csv'); h = C[0]; ci = {r[1]: r for r in C[1:]}; ko, en, ako, aen = (h.index(x) for x in ('안내_한국어', '안내_영어', '앱_한국어', '앱_영어'))
F = rd('fr_ca.csv'); fx = {r[0]: r for r in F}; afr = {r[0]: r[1] for r in rd('app_fr_ca.csv') if len(r) > 1}
def code(k, ab_ko, ab_en, ab_fr):
    r = ci[k]; old = r[en]; r[ko] = sub(r[ko], *ab_ko); r[en] = sub(old, *ab_en)
    f = fx[old]; f[0] = r[en]; f[1] = sub(f[1], *ab_fr)
code('E26', ('고칠 때까지 예약과 앱 시작은 되지', '고칠 때까지 예약은 되지'), ('Delayed start and starting from the app do not work', 'Delayed start does not work'), ("Le départ différé et le démarrage par l'application ne fonctionnent pas", 'Le départ différé ne fonctionne pas'))
code('E47', ('예약과 앱 시작이 되지', '예약이 되지'), ('Delayed start and starting from the app are not available', 'Delayed start is not available'), ("Le départ différé et le démarrage à partir de l'application ne sont pas possibles", "Le départ différé n'est pas possible"))
for k in ('H01', 'H09', 'H04'):      # 필터 글이 앱 칸에만 있었음. 셋이 같은 글 (법률 12-27)
    r = ci[k]; a, b = r[ako], r[aen]
    if a not in r[ko]:
        o = r[en]; fr = (fx[o][1] if o else ''); r[ko] = (a + ' ' + r[ko]).strip(); r[en] = (b + ' ' + o).strip()
        if r[en] not in fx: x = [r[en], (afr[b] + ' ' + fr).strip()] + [''] * (len(F[0]) - 2); F.append(x); fx[x[0]] = x
if '--apply' in sys.argv: wr('manual_text.csv', M); wr('codes.csv', C); wr('fr_ca.csv', F)
# 남은 것 찾기: 고객이 읽는 칸에 앱·원격·와이파이가 남았는지
P = re.compile(r'Wi-?Fi|앱|원격|휴대폰에|\bapps?\b|b10|A 1|remote', re.I)
for r in M:
    if not r[3].startswith(NO):
        for c in (1, 2):
            for m in P.finditer(r[c]): print('남음', r[0], '|', r[c][max(0, m.start() - 30):m.end() + 30])
for r in C[1:]:
    for c in [h.index(x) for x in ('화면_한국어', '화면_영어', '안내_한국어', '안내_영어', '고객_조치')]:
        if P.search(r[c]): print('남음', r[1], h[c], r[c][:80])
print('끝')
