"""첫 전원 때 물통 / 배수 호스 고르기 화면과 막힌 E80 화면. python lcd_first_power.py → img_d2/lcd_first_power.png (칸 자리는 lcd_layout_mm.py 와 한 벌, 호스 그림은 16번째 빈칸)"""
import os
D=os.path.dirname(os.path.abspath(__file__));s=open(D+'/lcd_layout_mm.py').read()
exec(s[:s.index("glass(M,M,'all')")].replace("os.path.abspath(__file__)","'%s/x'"%D))
import math
def hose(x,y,c):      # 세운 배수관에 걸친 호스
    line([((x-15)*S,(y+15)*S),((x-15)*S,(y-5)*S)]+[((x-5+10*math.cos(math.radians(a)))*S,(y-5+10*math.sin(math.radians(a)))*S) for a in range(180,361,10)]+[((x+5)*S,(y+1)*S)],c,3)
    line(P([(-1,5),(-1,15)],x,y,1),c,3);line(P([(11,5),(11,15)],x,y,1),c,3)
NAMES=(tank,hose)
def show(ox,oy,txt,lit,tri,colon=False):
    d.rounded_rectangle([(ox-6)*pm,(oy-2.5)*pm,(ox+WW+6)*pm,(oy+WH+2.5)*pm],.8*pm,outline='#A9A49B',width=3);d.rectangle([ox*pm,oy*pm,(ox+WW)*pm,(oy+WH)*pm],fill='#0A0B0D')
    for k,f in enumerate(COURSE+(therm,door,tank,filt,snow,hang,moon,hose)): f(u(ox+IX+k%4*IP),u(oy+RY+k//4*RP),on if k in lit else dim)
    for x,ch in zip(DX,txt): dig(ch,u(ox+GX+x),u(oy+TY),u(DH),on)
    for y in(-4.4,4.4): circ(u(ox+GX+15.2),u(oy+17+y),u(1.15),on if colon else dim,1,on if colon else dim)
    circ(u(ox+GX+50.6),u(oy+TY),u(.9),dim,2);line(P([(-9,-13),(-9,13),(14,0)],u(ox+100.4),u(oy+17),1),on if tri else dim,3,True);d.text(((ox+100.6)*pm,(oy+29.2)*pm),'eco',font=T(4.6),fill=dim,anchor='mm')
CW,CH=WW+16,WH+17
F=[('물통 (처음 모습). 호스와 2초씩 번갈아 나옴','P 0',(10,),1,0),('배수 호스. 다이얼을 돌리면 둘 가운데 하나로 멈춤','P 1',(15,),1,0),('3초 두면 저장, 확정 소리. 그다음 평소 화면','420',(0,),1,1),('E80 으로 시작이 막힌 때: 계속 보임, 삼각형 꺼짐','E80',(0,),0,0)]
im=Image.new('RGB',(int((2*CW+6)*pm),int((2*CH+4)*pm)),'#F4F2EE');d=ImageDraw.Draw(im)
for i,(t,x,l,tr,co) in enumerate(F):
    ox,oy=11+i%2*CW,6+i//2*CH;show(ox,oy,x,l,tr,co);d.text((ox*pm,(oy+WH+6)*pm),t,font=T(3.6),fill='#3a3732',anchor='lm')
im=im.resize((im.width//2,im.height//2),Image.LANCZOS);im.save(D+'/img_d2/lcd_first_power.png');print(im.size)
