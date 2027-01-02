"""북미 세탁기 조작부 띠 (24인치 좌표, 실제 치수). python band_print_na.py out.png 2 3; 창 속은 washer_lcd.py 의 glass_normal.png 를 (1240,220) 에 1070x340 으로 얹음"""
import sys,os
from PIL import Image,ImageDraw,ImageFont
OUT=sys.argv[1];FT=os.path.expanduser('~/work/KR.otf');S=10;X0,X1,Z0,Z1=226,600,777.1,849
im=Image.new('RGB',(int((X1-X0)*S),int((Z1-Z0)*S)),'#08090A');d=ImageDraw.Draw(im)
p=lambda x,z:((x-X0)*S,(Z1-z)*S);ink='#C9C5BE';on='#FFF4E2'
def cap(t,x,z,h,c,a='ms'):
    f=ImageFont.truetype(FT,100);b=f.getbbox('H');f=ImageFont.truetype(FT,int(h*S*100/(b[3]-b[1])));d.text(p(x,z),t,font=f,fill=c,anchor=a);return f.getlength(t)/S
def disc(x,z,r,c,o=None): a=p(x-r,z+r);b=p(x+r,z-r);d.ellipse([a,b],fill=c,outline=o,width=4)
disc(300,813,26,'#B9B2A8');disc(300,813,19,'#A9A298')
for x in(246,478,505,532): disc(x,813,8.6,'#2A2D31','#3b3e42')
disc(566,813,14.6,'#B9B2A8');d.polygon([p(562,820),p(562,806),p(573,813)],outline='#1b1c1e',width=8)
d.rectangle([p(350,827),p(457,793)],fill='#000')
def dig(ch,x,z,h,w,c):
    t=2.3;G=dict(a=(0,h,w,h-t),g=(0,h/2+t/2,w,h/2-t/2),d=(0,t,w,0),f=(0,h,t,h/2),e=(0,h/2,t,0),b=(w-t,h,w,h/2),c=(w-t,h/2,w,0))
    for s in{'1':'bc','5':'afgcd','2':'abged','0':'abcdef'}[ch]: a=G[s];d.rectangle([p(x+a[0]+.25,z+a[1]-.25),p(x+a[2]-.25,z+a[3]+.25)],fill=c)
for ch,x in zip('125',(391,411,427)): dig(ch,x,800,24,12.6,on)
for z in(807,816): disc(407.5,z,1.1,on)
disc(357,820,3.1,'#000',on);d.chord([*p(354.9,822.1),*p(359.1,817.9)],-25,205,fill=on)
C=(('Cold','Froid',363),('Cool','Frais',388),('Warm','Tiède',415),('Hot','Chaud',439))
SEL=int(sys.argv[2])
for i,(e,f,x) in enumerate(C):
    if i==SEL: d.polygon([p(x-2.6,797.6),p(x+2.6,797.6),p(x,793.8)],fill=on)
    print(e,round(max(cap(e,x,787.2,3.0,ink),cap(f,x,782.2,3.0,ink)),1))
def btn(x,t):
    for k,q in enumerate(t): cap(q,x,798.6-4.3*k,2.5,ink)
disc(371,820,.01,'#000');cap('+',372.6,818.6,3.2,on)
d.arc([*p(364.8,823.2),*p(371.2,816.8)],0,180,fill=on,width=5);d.line([p(364.3,820),p(371.7,820)],fill=on,width=5)
# 탈수 세기 (코스가 정함): 막대 셋 가운데 켜진 수
spin=int(sys.argv[3]) if len(sys.argv)>3 else 3
import math
d.line([p(382+(.5+a*.0075)*math.cos(math.radians(a)),820+(.5+a*.0075)*math.sin(math.radians(a))) for a in range(0,400,10)],fill=on,width=5)
for k in range(3): d.rectangle([p(387+k*2.2,817.4+1.6+1.5*k),p(388.4+k*2.2,817.0)],fill=on if k<spin else '#202124')
btn(478,('Temp.',));btn(505,('Extra Rinse','Rinçage +'));btn(532,('Delay','Différé'))
im.save(OUT)
