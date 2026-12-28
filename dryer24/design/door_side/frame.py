"""상자 라벨 150 x 180 mm, 203 dpi 흑백 1비트. 위 150 mm 는 문 방향 그림, 아래는 품번·바코드 자리(인쇄기가 채움). python frame.py <글꼴>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
O = os.path.dirname(os.path.abspath(__file__)); mm = lambda v: round(v*203/25.4)
for d in 'LR':
    for l in ('ko', 'en_fr'):
        c = Image.new('L', (mm(150), mm(180)), 255); c.paste(Image.open(f'{O}/box_{d}_{l}.png').convert('L').resize((mm(150), mm(150)), Image.LANCZOS), (0, 0)); D = ImageDraw.Draw(c)
        for x in (mm(2), mm(148)):          # 바코드 자리 146 x 20 mm 의 모서리 표시만, 안은 비움
            s = 1 if x < mm(75) else -1
            for y, t in ((mm(156), 1), (mm(176), -1)): D.line([(x+s*mm(4), y), (x, y), (x, y+t*mm(4))], fill=0, width=3)
        c.point(lambda v: 255 if v > 128 else 0).convert('1').save(f'{O}/label150x180_{d}_{l}.png', dpi=(203, 203))
