"""LCD 창 107 x 34 mm (지금 CAD 의 창 x 350~457, z 793~827) 안의 실제 치수 배치. python lcd_layout_mm.py → img_d2/lcd_layout_mm.png"""
import os
from PIL import Image, ImageDraw, ImageFont
D=os.path.dirname(os.path.abspath(__file__)); s=open(D+'/display_messages.py').read(); exec(s[:s.index('def ico(')])      # 그림 모양은 display_messages.py 와 한 벌
FONT='KR.otf' if os.path.exists('KR.otf') else os.path.expanduser('~/work/KR.otf')
U=.18; S=4; pm=S/U      # 그림 단위 → mm, 화소/mm
WW,WH,M=107,34,14
im=Image.new('RGB',(int((WW+2*M)*pm),int((2*WH+3.4*M)*pm)),'#F4F2EE'); d=ImageDraw.Draw(im); u=lambda mm:mm/U
T=lambda mm:ImageFont.truetype(FONT,int(mm*pm))
IX,IP,RY,RP=5.2,9.4,4.7,8.2      # 첫 칸 가운데 x, 칸 간격, 첫 줄 y, 줄 간격
GX,DH,DW,TY=41.6,21.6,10.8,17-10.8      # 숫자 시작, 획 가운데 높이·폭, 위 y (겉높이 24.0)
DX=[0,19.6,35.6]
def glass(ox,oy,lit):
    d.rounded_rectangle([(ox-6)*pm,(oy-2.5)*pm,(ox+WW+6)*pm,(oy+WH+2.5)*pm],.8*pm,outline='#A9A49B',width=3)
    d.rectangle([ox*pm,oy*pm,(ox+WW)*pm,(oy+WH)*pm],fill='#0A0B0D'); c=lambda n: on if n in lit else dim
    for k,f in enumerate(COURSE+(therm,door,tank,filt,snow,hang,moon)): f(u(ox+IX+k%4*IP),u(oy+RY+k//4*RP),on if lit=='all' or k in lit else dim)
    a=on if lit=='all' else None
    for x,ch in zip(DX,'888' if a else '335'): dig(ch,u(ox+GX+x),u(oy+TY),u(DH),on)
    for y in(-4.4,4.4): circ(u(ox+GX+15.2),u(oy+17+y),u(1.15),on,1,on)
    circ(u(ox+GX+50.6),u(oy+TY),u(.9),a or dim,2)
    line(P([(-9,-13),(-9,13),(14,0)],u(ox+100.4),u(oy+17),1),a or dim,3,True)
    d.text(((ox+100.6)*pm,(oy+29.2)*pm),'eco',font=T(4.6),fill=a or c('eco'),anchor='mm')
def dimh(x0,x1,y,t): d.line([x0*pm,y*pm,x1*pm,y*pm],fill='#6b665e',width=3);[d.line([x*pm,(y-1)*pm,x*pm,(y+1)*pm],fill='#6b665e',width=3) for x in(x0,x1)];d.text(((x0+x1)/2*pm,(y-2.6)*pm),t,font=T(3),fill='#3a3732',anchor='mm')
def dimv(y0,y1,x,t): d.line([x*pm,y0*pm,x*pm,y1*pm],fill='#6b665e',width=3);[d.line([(x-1)*pm,y*pm,(x+1)*pm,y*pm],fill='#6b665e',width=3) for y in(y0,y1)];d.text(((x-1.4)*pm,(y0+y1)/2*pm),t,font=T(3),fill='#3a3732',anchor='rm')
glass(M,M,'all'); glass(M,2*M+WH+4,(0,'eco'))
dimh(M,M+WW,M-4.5,'보이는 창 107'); dimv(M,M+WH,M-7.5,'34'); d.text((M*pm,(M+WH+5.5)*pm),'위: 모든 칸을 켠 모습. 회색 선: 유리 바깥 119 x 39 (좌우 핀 자리, 가려짐). 아래: 유럽의 기본 코스. 단위 mm',font=T(2.7),fill='#3a3732',anchor='lm')
im.save(D+'/img_d2/lcd_layout_mm.png')
