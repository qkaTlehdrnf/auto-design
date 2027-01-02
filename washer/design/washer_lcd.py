"""세탁기 LCD 유리 (창 107 x 34, 24·27인치·모든 나라 공통 바깥, 북미 코스 여덟) 실제 치수. python washer_lcd.py 나올폴더
코스·기호 그림 모양은 건조기 dryer24/design/display_messages.py 와 한 벌"""
import os,sys,math
from PIL import Image,ImageDraw,ImageFont
D='/mnt/project-files/dryer24/design/display_messages.py';s=open(D).read();exec(s[:s.index('def ico(')])
FONT=os.path.expanduser('~/work/KR.otf');OUT=sys.argv[1];U=.18;S=4;pm=S/U;u=lambda mm:mm/U
def spiral(x,y,c,r=11):line([((x+r*(.1+a/620)*math.cos(math.radians(a)))*S,(y+r*(.1+a/620)*math.sin(math.radians(a)))*S) for a in range(0,560,10)],c,3)
def drop(x,y,c,k=1):line([((x+5*k*math.cos(math.radians(a)))*S,(y+(3+5*math.sin(math.radians(a)))*k)*S) for a in range(-25,206,10)]+P([(0,-9)],x,y,k)+P([(5*math.cos(math.radians(-25)),3+5*math.sin(math.radians(-25)))],x,y,k),c,3)
def star(x,y,r,c):d.polygon([((x+(r if k%2==0 else r*.36)*math.cos(math.radians(45*k)))*S,(y+(r if k%2==0 else r*.36)*math.sin(math.radians(45*k)))*S) for k in range(8)],fill=c)
def jeans(x,y,c):line(P([(-10,-15),(10,-15),(13,15),(4,15),(0,-3),(-4,15),(-13,15)],x,y,1),c,3,True);line(P([(-10.5,-9.5),(10.5,-9.5)],x,y,1),c,2)
def fast(x,y,c):circ(x+4,y,12,c);line(P([(4,-7),(4,0),(9,3)],x,y,1),c,3);[line(P([(a,q),(-10.5,q)],x,y,1),c,3) for a,q in((-16,-7),(-19,0),(-16,7))]
def rinspin(x,y,c):drop(x-13,y,c,1.1);spiral(x+7.5,y,c,9.5)
def tub(x,y,c):circ(x,y,15,c);star(x-2,y+2,9.5,c);star(x+6,y-6,4,c)
def rinse(x,y,c):plus(x,y,c);bowl(x,y,c)
def bowl(x,y,c):
    line(P([(-16,-4),(10,-4)],x,y,1),c,3);d.arc([(x-14)*S,(y-16)*S,(x+8)*S,(y+9)*S],0,180,fill=c,width=3*S)
def plus(x,y,c):line(P([(14,-13),(14,-3)],x,y,1),c,3);line(P([(9,-8),(19,-8)],x,y,1),c,3)
def lock(x,y,c):d.rounded_rectangle([(x-10)*S,(y-2)*S,(x+10)*S,(y+13)*S],2*S,fill=c);d.arc([(x-7)*S,(y-15)*S,(x+7)*S,(y+3)*S],180,360,fill=c,width=3*S);line(P([(-5.5,-6),(-5.5,0)],x,y,1),c,3);line(P([(5.5,-6),(5.5,0)],x,y,1),c,3)
C=((basic,'Normal','Normal'),(jeans,'Heavy Duty','Intense'),(shirt,'Perm Press','Sans repassage'),(quilt,'Bedding','Literie'),(fast,'Quick','Rapide'),(feather,'Delicates','Délicat'),(rinspin,'Rinse + Spin','Rinçage + essorage'),(tub,'Tub Clean','Nettoyage cuve'))
IX,IP,RY,RP=5.2,9.4,4.9,8.9
GX,DH,DW,TY=42.6,19.8,0,4.2;DX=[0,18.4,33.4]
def lit_any(l,k):return any(i in l for i in k)
def glass(im_,ox,oy,lit,t,arrow,bars,off):
    global d;d=ImageDraw.Draw(im_);A=lit=='all';f=lambda n:on if A or n in lit else off
    d.rectangle([ox*pm,oy*pm,(ox+107)*pm,(oy+34)*pm],fill='#000')
    def q(fn,x,y,c):
        if c:fn(u(ox+x),u(oy+y),c)
    for k,(fn,_,_) in enumerate(C):q(fn,IX+k%4*IP,RY+k//4*RP,f(k))
    y3=RY+2*RP
    q(therm,5.2,y3,f('hot'));q(lock,13.6,y3,f('lock'));q(bowl,22.4,y3,on if A or lit_any(lit,('rinse','drain')) else off);q(plus,22.4,y3,f('rinse'));q(lambda x,y,c:spiral(x,y,c,12),31,y3,on if A or bars else off)
    for k in range(3):
        c=on if A or k<bars else off
        if c:d.rectangle([(ox+34.2+k*1.9)*pm,(oy+y3+2.2-1.5-1.4*k)*pm,(ox+35.5+k*1.9)*pm,(oy+y3+2.2)*pm],fill=c)
    global dim;o=dim;dim=off or '#000'
    c=f('drain')
    if c:line(P([(-2.5,11),(-2.5,24)],u(ox+22.4),u(oy+y3),1),c,3);line(P([(-7.5,19),(-2.5,25),(2.5,19)],u(ox+22.4),u(oy+y3),1),c,3)      # 물그릇 + 화살표 = 물만 빼기 (+ 칸은 꺼짐)
    for x,ch in zip(DX,t):dig(ch,u(ox+GX+x),u(oy+TY),u(DH),on)
    dim=o
    for y in(-4,4):circ(u(ox+GX+14.2),u(oy+TY+DH/2+y),u(1.1),on,1,on)
    for k,x in enumerate((13,38,65,89)):
        c=on if A or k==arrow else off
        if c:d.polygon([((ox+x+a)*pm,(oy+b)*pm) for a,b in((-2.6,29.4),(2.6,29.4),(0,33.2))],fill=c)
    c=on if A else off
    if c:line(P([(-9,-13),(-9,13),(14,0)],u(ox+100.4),u(oy+15),1),c,3,True);d.text(((ox+100.6)*pm,(oy+29.6)*pm),'eco',font=ImageFont.truetype(FONT,int(4.2*pm)),fill=c,anchor='mm')
if __name__=='__main__':
    T=lambda mm:ImageFont.truetype(FONT,int(mm*pm));im=Image.new('RGB',(int(135*pm),int(218*pm)),'#F4F2EE')
    glass(im,14,10,'all','888',None,3,None);d.text((14*pm,7.5*pm),'모든 칸을 켠 모습 (창 107 x 34 mm)',font=T(3),fill='#3a3732',anchor='ls')
    glass(im,14,56,(0,'lock'),'120',2,3,dim);d.text((14*pm,53.5*pm),'Normal 이 도는 중, 24인치 (꺼진 칸은 실제로 거의 안 보임)',font=T(3),fill='#3a3732',anchor='ls')
    glass(im,14,102,(0,'lock','drain'),'003',None,0,dim);d.text((14*pm,99.5*pm),'전원 2초로 취소해 물만 빼는 중',font=T(3),fill='#3a3732',anchor='ls')
    d.text((14*pm,145.5*pm),'코스 여덟 (다이얼 차례)',font=T(3),fill='#3a3732',anchor='ls')
    global_U=U
    for k,(fn,e,fr) in enumerate(C):
        x,y=14+k%4*27.4,149+k//4*33;d.rectangle([x*pm,y*pm,(x+24.8)*pm,(y+20)*pm],fill='#000')
        t=Image.new('RGB',(int(24.8*pm),int(20*pm)));S0=S;S=12;o=d;d=ImageDraw.Draw(t);fn(24.8*pm/2/S,20*pm/2/S,on);S=S0;d=o;im.paste(t,(int(x*pm),int(y*pm)))
        d.text(((x+12.4)*pm,(y+24)*pm),e,font=T(2.9),fill='#222',anchor='ms');d.text(((x+12.4)*pm,(y+28)*pm),fr,font=T(2.5),fill='#6b665e',anchor='ms')
    im.save(OUT+'/washer_lcd.png')
    g=Image.new('RGB',(int(107*pm),int(34*pm)));glass(g,0,0,(0,),'120',2,3,None);g.save(OUT+'/glass_normal.png')
