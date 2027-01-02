"""버튼 잠금 화면과 전원 2초로 끝내기 화면. python lcd_lock.py → img_d2/lcd_lock.png (칸 자리는 lcd_first_power.py 와 한 벌, 자물쇠는 시작 삼각형 위 43번째 칸)"""
import os
D=os.path.dirname(os.path.abspath(__file__));s=open(D+'/lcd_first_power.py').read();exec(s[:s.index("CW,CH=")].replace("os.path.abspath(__file__)","'%s/x'"%D))
def lock(ox,oy,c):
    x,y=u(ox+100.4),u(oy+7.2); line(P([(-9,-1),(9,-1),(9,12),(-9,12)],x,y,1),c,3,True); line([((x-5.5)*S,(y-1)*S)]+[((x+5.5*math.cos(math.radians(a)))*S,(y-6+5.5*math.sin(math.radians(a)))*S) for a in range(180,361,10)]+[((x+5.5)*S,(y-1)*S)],c,3)
def dash(ox,oy,ks):
    for k in ks: x=u(ox+GX+DX[k]); d.rectangle([x*S,(u(oy+TY)+u(DH)/2-u(1.1))*S,(x+u(DH)*.5)*S,(u(oy+TY)+u(DH)/2+u(1.1))*S],fill=on)
F=[('잠김: 자물쇠 켬, 시작 삼각형 끔','420',(0,),0,1,1,()),('잠긴 채 누름: 거절음, 자물쇠만 세 번 깜박임','420',(0,),0,1,2,()),
('운전 중 전원을 짧게: 가로줄 셋 1초','   ',(0,),0,0,0,(0,1,2)),('식힘이 3분을 넘음: 가로줄 하나가 옮겨 다님','   ',(0,),0,0,0,(1,))]
CW,CH=WW+16,WH+17; im=Image.new('RGB',(int((2*CW+6)*pm),int((2*CH+4)*pm)),'#F4F2EE');d=ImageDraw.Draw(im)
for i,(t,x,l,tr,co,lk,ds) in enumerate(F):
    ox,oy=11+i%2*CW,6+i//2*CH;show(ox,oy,x,l,tr,co);lock(ox,oy,on if lk else dim);dash(ox,oy,ds)
    if lk==2:
        x0,y0=(ox+100.4)*pm,(oy+7.2)*pm; d.ellipse([x0-5.6*pm,y0-5.2*pm,x0+5.6*pm,y0+6*pm],outline='#E8742A',width=int(.5*pm))
    d.text((ox*pm,(oy+WH+6)*pm),t,font=T(3.6),fill='#3a3732',anchor='lm')
im.resize((im.width//2,im.height//2),Image.LANCZOS).save(D+'/img_d2/lcd_lock.png')
