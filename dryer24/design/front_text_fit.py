"""앞면 안전 안내 (세 줄 문구, QA 2026-12-27) 자리 확인. 정면 1:1 (mm), 글자 높이는 대문자 높이 (한글은 h).
띠: 서랍 이음 x 148, 유리 끝 z 777, 전원 버튼 중심 (246, 811) 반지름 8.6, 다이얼 r 26 (중심 300, 811).
캐나다: 문 둘레 r 243, 아래 판 이음 z 250, 옆 모서리 R8 에서 모두 5 mm 이상."""
from PIL import Image, ImageDraw, ImageFont
import math, os
FP = os.path.expanduser('~/work/KR.otf'); FD = os.path.expanduser('~/work/font/package/dist/public/static/'); WT = dict(m=FD+'Pretendard-Medium.otf', s=FD+'Pretendard-SemiBold.otf', b=FD+'Pretendard-Bold.otf'); K = 4; W, Z0, Z1 = 600, 850, 240; WH, INK = '#F3EFE6', '#1d1e20'; F = {}; BAD = []
def font(cap, ref='H', w='m'):
    if (cap, ref, w) not in F:
        b = ImageFont.truetype(WT[w], 200).getbbox(ref); F[cap, ref, w] = ImageFont.truetype(WT[w], round(cap*K*200/(b[3]-b[1])))
    return F[cap, ref, w]
def base():
    im = Image.new('RGB', (W*K, (Z0-Z1)*K), '#E9E6DF'); d = ImageDraw.Draw(im)
    R = lambda x0, z1, x1, z0, c: d.rectangle([x0*K, (Z0-z1)*K, x1*K, (Z0-z0)*K], fill=c); C = lambda x, z, r, c: d.ellipse([(x-r)*K, (Z0-z-r)*K, (x+r)*K, (Z0-z+r)*K], fill=c)
    R(0, 850, 600, 777, '#0B0C0E'); C(300, 530, 240, '#A79B8C'); C(300, 530, 229, '#101114')
    for p in ([(148, 850), (148, 662)], [(0, 655), (97, 655)], [(503, 655), (600, 655)], [(0, 250), (600, 250)]): d.line([(x*K, (Z0-z)*K) for x, z in p], fill='#8a8780', width=3)
    d.rounded_rectangle([30*K, 18*K, 140*K, 45*K], 5*K, fill='#24262A'); C(300, 811, 26, '#B9B2A8'); d.rounded_rectangle([347*K, 22*K, 461*K, 60*K], 4*K, outline='#2a2b2e', width=3)
    d.text((452*K, (Z0-799)*K), '1:48', font=font(24), fill='#FFF4E2', anchor='rs')
    for x in (246, 480, 508, 535): C(x, 811, 8, '#1f2124')
    C(569, 811, 14, '#B9B2A8'); return im, d
def hit(a, b, c, e, cx, cz, r): return math.hypot(cx-min(max(cx, a), b), cz-min(max(cz, c), e)) < r
def parts(q, cap, ref):
    """[(글자, 크기, 기준 글자, 굵기, 왼쪽에서의 거리)]. E50 E31 은 굵게 6.4, 한글은 세미볼드(영문 미디엄과 같은 굵기로 보임)"""
    o, x = [], 0
    if q[:3] == 'E50': k = 9 if q[7:9] == ' :' else 8 if q[7:8] == ':' else 7; o.append((q[:k], 6.4, 'H', 'b', 0)); x = font(6.4, 'H', 'b').getlength(q[:k])/K + 2.6; q = q[k:].strip()
    if q: w = 's' if ref == '한' else 'm'; o.append((q, cap, ref, w, x)); x += font(cap, ref, w).getlength(q)/K
    return o, x
def put(d, n, x, z, q, cap, col, ref='H', band=True):
    P, w = parts(q, cap, ref); lo, hi = z-cap*.26, z+6.4
    for t, c, r, wt, dx in P: d.text(((x+dx)*K, (Z0-z)*K), t, font=font(c, r, wt), fill=col, anchor='ls')
    b = math.hypot(246-min(max(246, x), x+w), 811-min(max(811, lo), hi)) - 8.6      # 전원 버튼까지 거리
    if band: ok = x >= 150 and hi <= 848.6 and lo >= 778.6 and b >= 3 and not hit(x, x+w, lo, hi, 300, 811, 28)
    else: ok = x >= 13 and x+w <= 587 and lo >= 255 and not hit(x, x+w, lo, hi, 300, 530, 248)
    if not ok: BAD.append((n, q))
    print(n, repr(q), f'x {x:.0f}~{x+w:.1f} z {lo:.1f}~{hi:.1f}', f'버튼과 {b:.1f}' if band else '', '' if ok else '*** 넘침'); return x+w
ZB = {5: (840, 828.1, 816.2, 804.3, 792.4), 6: (840, 829.2, 818.4, 807.6, 796.8, 786)}      # 줄 수마다 같은 간격 11.9 / 10.8
# 01-01 인증 141-1: E50·E31 모두 집 밖, 신호나 무응답이면 신고. 뜻은 141-1, 줄 나눔은 여기. 전원 버튼 옆 (줄 2~4) 은 폭 80 mm 안
EN = lambda no: ['E50 E31: Do not open the door.', "No flames. Don't touch", 'plugs or switches.', 'Leave home.', 'Call service.', f'Smoke, hiss, no answer: {no}.']
BAND = {'한국': (['E50 E31 문을 열지 마세요', '불꽃 금지', '플러그와 스위치를', '만지지 마세요', '집 밖에서 서비스에 연락', '연기·쉭 소리·안 받으면 119'], 7, '한'),
        '미국': (EN(911), 6.4, 'H'), '영국 999 (호주 000)': (EN(999), 6.2, 'H'),
        '독일·오스트리아 (검수 전)': (['E50 E31: Tür nicht öffnen.', 'Keine Flammen. Stecker,', 'Schalter nicht berühren.', 'Ins Freie gehen.', 'Service anrufen.', 'Rauch, Zischen, keine Antwort: 112.'], 5.2, 'H')}
CA = (["E50 E31 : N'ouvrez pas la porte.", 'Pas de flamme. Ne touchez ni fiche', 'ni interrupteur.', 'Quittez le logement. Appelez le service.', 'Fumée, sifflement ou', 'pas de réponse : 911.'],
      ['E50 E31: Do not open the door.', "No flames. Don't touch", 'plugs or switches.', 'Leave home. Call service.', 'Smoke, hiss or', 'no answer: call 911.'])
ZC = (316.8, 306.4, 296, 285.6, 275.2, 264.8)
if __name__ == '__main__':
    ims = []
    for n, (R, cap, ref) in BAND.items():
        a, d = base()
        for z, q in zip(ZB[len(R)], R): put(d, n, 153, z, q, cap, WH, ref)
        ims.append((n, a, 850))
    a, d = base(); wr = max(parts(q, 6.4, 'H')[1] for q in CA[1])
    for z, q, r in zip(ZC, *CA): put(d, '캐나다', 14, z, q, 6.4, INK, band=False); put(d, '캐나다', 586-wr, z, r, 6.4, INK, band=False)
    ims.insert(2, ('캐나다 (글자는 문 아래 양쪽, 위 띠는 비움)', a, 390))
    c = Image.new('RGB', (1200, len(ims)*340), 'white'); g = ImageDraw.Draw(c)
    for i, (n, a, top) in enumerate(ims): c.paste(a.crop((0, (Z0-top)*K, W*K, (Z0-top+150)*K)).resize((1200, 300), Image.LANCZOS), (0, i*340+36)); g.text((8, i*340+4), n, font=ImageFont.truetype(FP, 24), fill='black')
    c.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'img_d2/front_text_fit.png') if os.path.isdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'img_d2')) else 'lab4.png'); print('넘침', BAD or '없음')
    import csv      # 서비스가 door_label.csv 로 옮길 줄 (번호 한 벌씩)
    rows=[('판','줄','문구','글자 수','폭 mm','이 줄의 폭 한도 mm')]; LIM=(130,115,84,84,84,120)
    for n,L,cap,ref in [('한국',)+BAND['한국'],('미국',)+BAND['미국'],('영국',)+BAND['영국 999 (호주 000)'],('호주',EN('000'),6.2,'H'),('독일·오스트리아 (검수 전)',)+BAND['독일·오스트리아 (검수 전)'],('캐나다 왼쪽 프랑스어 (검수 전)',CA[0],6.4,'H'),('캐나다 오른쪽 영어',CA[1],6.4,'H')]:
        for i,q in enumerate(L): rows.append((n,i,q,len(q),round(parts(q,cap,ref)[1],1),165 if '캐나다' in n else LIM[i]))
    csv.writer(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'front_text_lines.csv'),'w',encoding='utf-8-sig',newline='')).writerows(rows)
    print('한도 넘음',[r for r in rows[1:] if r[4]>r[5]])
