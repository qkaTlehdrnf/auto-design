"""문 방향 그림: 상자 라벨(흑백)과 주문 화면용. python make.py <한글 글꼴 .otf>"""
import sys, os, math, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.patches as p
from matplotlib.font_manager import FontProperties
F = lambda s: FontProperties(fname=sys.argv[1], size=s); O = os.path.dirname(os.path.abspath(__file__))
def dryer(a, x, y, w, side, K='k', G='w', lw=5):
    """폭 w 인 건조기 정면. 문은 경첩 쪽으로 90도 가까이 열린 모습 (side -1 경첩 왼쪽, 1 오른쪽)"""
    s = w/600; H = 850*s; a.add_patch(p.FancyBboxPatch((x, y), w, H, boxstyle=f'round,pad=0,rounding_size={12*s}', fc=G, ec=K, lw=lw)); cx, cz = x+w/2, y+510*s
    a.add_patch(p.Rectangle((x, y+757*s), w, 73*s, fc=K)); a.add_patch(p.Circle((cx, y+794*s), 24*s, fc=G)); a.add_patch(p.Rectangle((cx+60*s, y+775*s), 110*s, 38*s, fc=G))
    a.add_patch(p.Circle((cx, cz), 190*s, fc=K)); a.add_patch(p.Circle((cx, cz), 160*s, fc='#777777' if K != 'k' else 'w', ec=K, lw=lw*.6))
    hx = cx + side*235*s; tip = hx + side*330*s; d = 60*s                       # 열린 문: 앞으로 나온 타원
    a.add_patch(p.Ellipse(((hx+tip)/2, cz-20*s), abs(tip-hx), 470*s, fc=G, ec=K, lw=lw)); a.add_patch(p.Ellipse(((hx+tip)/2, cz-20*s), abs(tip-hx)*.72, 350*s, fc='none', ec=K, lw=lw*.6))
    a.add_patch(p.Rectangle((hx-18*s, cz-105*s), 36*s, 210*s, fc=K, ec='none')); return hx, cz, s
def arrow(a, x0, y0, x1, y1, K, w): a.add_patch(p.FancyArrowPatch((x0, y0), (x1, y1), connectionstyle=f'arc3,rad={-.35 if x1 > x0 else .35}', arrowstyle=f'simple,head_length={w*1.3},head_width={w*1.6},tail_width={w*.5}', fc=K, ec='none'))
T = {-1: ('경첩 왼쪽', 'HINGE LEFT', 'CHARNIÈRE À GAUCHE', 'L'), 1: ('경첩 오른쪽', 'HINGE RIGHT', 'CHARNIÈRE À DROITE', 'R')}
B = {-1: 'G·L', 1: 'D·R'}      # 프랑스어 gauche/droite, 영어 left/right. 퀘벡: 프랑스어가 영어보다 작거나 뒤지면 안 됨
def label(side, lang):
    f = plt.figure(figsize=(6, 6)); a = f.add_axes([0, 0, 1, 1]); a.set_xlim(0, 1500); a.set_ylim(0, 1500); a.axis('off'); a.add_patch(p.Rectangle((12, 12), 1476, 1476, fc='w', ec='k', lw=6))
    x = 750 - 300 - side*165; hx, cz, s = dryer(a, x, 330, 600, side)
    arrow(a, x+300-side*60, 1235, x+300+side*520, 1235, 'k', 34)
    lx = 150 if side > 0 else 1350; a.add_patch(p.Circle((lx, 1330), 105, fc='k')); a.text(lx, 1322 if lang == 'ko' else 1326, T[side][3] if lang == 'ko' else B[side], color='w', fontproperties=F(50 if lang == 'ko' else 29), ha='center', va='center')
    if lang == 'ko': a.text(750, 165, T[side][0], fontproperties=F(62), ha='center', va='center')
    else: a.text(750, 225, T[side][2], fontproperties=F(33), ha='center', va='center'); a.text(750, 98, T[side][1], fontproperties=F(33), ha='center', va='center')
    n = f'{O}/box_{T[side][3]}_{lang}'; f.savefig(n+'.png', dpi=200); f.savefig(n+'.svg'); plt.close(f)
W = dict(ko=('세탁기', '빨래를 옮기는 길', '세탁기가 {}이면  {}', ('왼쪽', '오른쪽')), en=('WASHER', 'Laundry path', 'Washer on the {}: {}', ('left', 'right')), en_fr=('LAVEUSE\nWASHER', 'Trajet du linge / Laundry path', '', ()))
def order(side, lang):
    """주문 화면: 세탁기와 나란히 놓고, 세탁기 반대쪽에 경첩"""
    K, G = '#26282B', '#ECEAE4'; f = plt.figure(figsize=(8, 5.6)); a = f.add_axes([0, 0, 1, 1]); a.set_xlim(0, 2000); a.set_ylim(0, 1400); a.axis('off'); a.add_patch(p.Rectangle((0, 0), 2000, 1400, fc='#F7F5F0')); a.add_patch(p.Rectangle((0, 0), 2000, 210, fc='#D9D3C7'))
    xd = 1000 + (20 if side > 0 else -620); xw = 1000 + (-620 if side > 0 else 20); w = W[lang]
    a.add_patch(p.FancyBboxPatch((xw, 210), 600, 850, boxstyle='round,pad=0,rounding_size=12', fc='#E4E1DA', ec='#9A968D', lw=2.5)); a.add_patch(p.Rectangle((xw, 965), 600, 75, fc='#B9B5AC')); a.add_patch(p.Circle((xw+300, 640), 210, fc='#C9C5BC', ec='#9A968D', lw=2.5)); a.text(xw+300, 640, w[0], fontproperties=F(22), color=K, ha='center', va='center')
    dryer(a, xd, 210, 600, side, K, G, 2.5); arrow(a, xw+330, 1100, xd+300, 1100, '#9C6B3F', 26); a.text(1000, 1300, w[1], fontproperties=F(20), color='#7A5230', ha='center', va='bottom'); L = T[side][3]
    if lang == 'en_fr':
        a.text(1000, 145, f'Laveuse à {"gauche" if side > 0 else "droite"} : charnière à {"droite" if side > 0 else "gauche"} ({B[side]})', fontproperties=F(23), color=K, ha='center', va='center'); a.text(1000, 62, f'Washer on the {"left" if side > 0 else "right"}: hinge {"right" if side > 0 else "left"} ({B[side]})', fontproperties=F(23), color=K, ha='center', va='center')
    else: a.text(1000, 105, w[2].format(w[3][0 if side > 0 else 1], (T[side][0] if lang == 'ko' else 'hinge ' + ('right' if side > 0 else 'left')) + f' ({L})'), fontproperties=F(27), color=K, ha='center', va='center')
    f.savefig(f'{O}/order_{L}_{lang}.png', dpi=160); plt.close(f)
def wall(side):
    """쌓거나 따로 놓을 때: 벽 반대쪽에 경첩. 글자는 넣지 않음 (문구는 화면에서)"""
    K, G = '#26282B', '#ECEAE4'; f = plt.figure(figsize=(4.4, 4.4)); a = f.add_axes([0, 0, 1, 1]); a.set_xlim(0, 1100); a.set_ylim(0, 1100); a.axis('off'); a.add_patch(p.Rectangle((0, 0), 1100, 1100, fc='#F7F5F0')); a.add_patch(p.Rectangle((0, 0), 1100, 90, fc='#D9D3C7'))
    wx = 0 if side > 0 else 1010; a.add_patch(p.Rectangle((wx, 0), 90, 1100, fc='#B9B5AC', ec='#7F7B72', hatch='//', lw=0)); x = 110 if side > 0 else 390; dryer(a, x, 90, 600, side, K, G, 2.5); f.savefig(f'{O}/wall_{T[side][3]}.png', dpi=160); plt.close(f)
for s in (-1, 1):
    [order(s, l) for l in ('ko', 'en', 'en_fr')]; wall(s); [label(s, l) for l in ('ko', 'en_fr')]
