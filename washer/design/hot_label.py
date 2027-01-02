"""거름망 곁 뜨거운 물 라벨 40 x 20 (24인치 guard_plate_R 가운데 x500 z134). 삼각형 속은 자리 그림: 인쇄는 ISO 7010 W079 공식 그림으로. python hot_label.py out.png"""
import sys,os,math
from PIL import Image,ImageDraw,ImageFont
F=lambda mm:ImageFont.truetype(os.path.expanduser('~/work/KR.otf'),int(mm*K));K=40
im=Image.new('RGB',(75*K,41*K),'#F4F2EE');d=ImageDraw.Draw(im)
def label(ox,oy,k):
    q=lambda x,y:((ox+x*k)*K,(oy+y*k)*K);w=lambda m:max(1,int(m*k*K))
    d.rounded_rectangle([*q(0,0),*q(40,20)],1.5*k*K,fill='white',outline='#8a857c',width=3)
    def tri(s,c):a=[(11,2.5+5+0-s*.667*1.0+2.5),(11-s*.577,10+s*.333),(11+s*.577,10+s*.333)];d.polygon([q(x,y+2.5) for x,y in a],fill=c)
    tri(15,'#111');tri(12.2,'#F9A800')
    L=lambda P,m:d.line([q(x,y) for x,y in P],fill='#111',width=w(m),joint='curve')
    L([(7.9,12.2),(8.7,15.6),(13.3,15.6),(14.1,12.2)],.75);d.polygon([q(8.3,13.3),q(13.7,13.3),q(13.2,15.5),q(8.8,15.5)],fill='#111')
    for x in(9.6,11,12.4):L([(x+.35*math.sin(t/10*6.3),11.6-t*(.34 if x==11 else .24)) for t in range(11)],.5)
    d.text(q(30,10),'H81',font=F(7.2*k),fill='#111',anchor='mm')
label(3,7,1);d.text((3*K,5*K),'실제 비율 40 x 20 mm',font=F(2),fill='#3a3732',anchor='ls')
X=lambda x:(47+(x-451.5)*.25)*K;Z=lambda z:(7+(171-z)*.25)*K      # 자리: guard_plate_R 가운데 부분
d.text((47*K,5*K),'자리 (아래 덮개를 뗀 모습)',font=F(2),fill='#3a3732',anchor='ls')
d.rectangle([X(451.5),Z(171),X(548.5),Z(50)],fill='#DCDAD5',outline='#A9A49B',width=3)
d.ellipse([X(470.5),Z(112.5),X(529.5),Z(53.5)],fill='#8b8780');d.ellipse([X(472),Z(111),X(528),Z(55)],fill='#3A3D42')
d.rounded_rectangle([X(478),Z(87),X(522),Z(79)],K*.6,fill='#6b6f75')
label(47+(480-451.5)*.25,7+(171-144)*.25,.25)
im=im.crop((0,0,75*K,41*K)).resize((1500,820),Image.LANCZOS);im.save(sys.argv[1])
