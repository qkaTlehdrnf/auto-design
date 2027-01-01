"""바닥 설치 전용 안내 셋 + 상자 옆면 손수레 표시. python floor_only.py → labels_install/*.pdf (1:1), img_d2/floor_only.png, img_d2/box_handtruck.png
글: 인증 116·122·141절. 프랑스어·독일어는 검수 전."""
import os,math
from box_transport_label import plt,text,Rectangle,Circle,Polygon,Affine2D,D,fig
from matplotlib.patches import FancyBboxPatch,Annulus
K,G,RD,O='#1D1E20','#C9C5BE','#C4261D','#E8742A'
class P:      # 원점과 배율이 있는 붓
    def __init__(s,ax,x=0,y=0,k=1): s.ax,s.o=ax,(x,y,k); s.tr=Affine2D().scale(k).translate(x,y)+ax.transData
    def r(s,x,y,w,h,f='none',e=K,lw=1.2,q=0): s.ax.add_patch(FancyBboxPatch((x+q,y+q),w-2*q,h-2*q,boxstyle=f'round,pad={q},rounding_size={q}' if q else 'square,pad=0',fc=f,ec=e or 'none',lw=lw*s.o[2]*2.83*.35 if e else 0,transform=s.tr))
    def c(s,x,y,r,f='none',e=K,lw=1.2): s.ax.add_patch(Circle((x,y),r,fc=f,ec=e or 'none',lw=lw*s.o[2] if e else 0,transform=s.tr))
    def p(s,pts,f=K,e=None,lw=0): s.ax.add_patch(Polygon(pts,fc=f,ec=e or 'none',lw=lw*s.o[2],transform=s.tr))
    def l(s,a,b,w=1,c=K):
        L=math.hypot(b[0]-a[0],b[1]-a[1]); n=(-(b[1]-a[1])/L*w/2,(b[0]-a[0])/L*w/2); s.p([(a[0]+n[0],a[1]+n[1]),(b[0]+n[0],b[1]+n[1]),(b[0]-n[0],b[1]-n[1]),(a[0]-n[0],a[1]-n[1])],c); [s.c(*q,w/2,c,None) for q in(a,b)]
    def t(s,x,y,t,cap,b=0,c=K,a='l'):
        q=[]; e=text(s.ax,0,-9999,t,cap,b,c,(0,0,1)); s.ax.patches[-1].remove(); X=x-(e/2 if a=='c' else e if a=='r' else 0); text(s.ax,X,y,t,cap,b,c,s.o); return X+e
def dryer(p,x,y,w):      # 앞모습 (검은 유리 띠, 물통, 먹색 문)
    h=w*1.4; p.r(x,y,w,h,'#fff',K,2,w*.025); p.r(x+w*.02,y+h*.9,w*.96,h*.085,K,None); p.r(x+w*.02,y+h*.82,w*.22,h*.165,K,None); p.c(x+w*.54,y+h*.46,w*.35,'#3A3D42',K,1.5); p.c(x+w*.54,y+h*.46,w*.27,'none',G,1.5)
def washer(p,x,y,w):
    h=w*1.4; p.r(x,y,w,h,'#fff',K,2,w*.025); p.l((x+w*.03,y+h*.86),(x+w*.97,y+h*.86),w*.012); p.c(x+w*.8,y+h*.93,w*.045,'none',K,1.5); p.c(x+w*.5,y+h*.42,w*.32,'#E9EDF0',K,2); p.c(x+w*.5,y+h*.42,w*.22,'none',G,1.5)
def ban(p,x,y,r):
    p.ax.add_patch(Annulus((x,y),r,r*.13,fc=RD,lw=0,transform=p.tr)); a=r*.68; p.l((x-a,y+a),(x+a,y-a),r*.13,RD)
def ok(p,x,y,r): p.c(x,y,r,'#3C8D5A',None); p.l((x-r*.45,y),(x-r*.1,y-r*.35),r*.2,'#fff'); p.l((x-r*.1,y-r*.35),(x+r*.5,y+r*.35),r*.2,'#fff')
def pair(p,x,y,w):      # 왼쪽 금지 (쌓은 모습), 오른쪽 바닥
    h=w*1.4; washer(p,x,y,w); dryer(p,x,y+h+w*.02,w); ban(p,x+w/2,y+h,w*.95); X=x+w*2.05; dryer(p,X,y,w); p.l((x-w*.55,y-w*.02),(X+w*1.3,y-w*.02),w*.025); ok(p,X+w/2,y+h+w*.36,w*.2)
# 나라별 글. ca = 영어와 프랑스어를 같은 크기로. de·fr 은 검수 전 초안. 다른 유럽 말은 번역 뒤 같은 칸에 넣음
W=lambda w:dict(t='Floor installation only',b=[f'Do not stack on a {w} or any other appliance,','even with a universal stacking kit or strap.'],y=['It can tip over and cause injury.','A refrigerant leak could cause a fire.'],s=['If it is already stacked, do not use or touch it.','Contact service.'],e=['Remove this sheet after placing the dryer on the floor.','Keep the manual.'],r=[f'Do not place on a {w} without the','stacking kit named in the manual.'],
 h='HAND TRUCK ON THIS SIDE',two=['2 people +','appliance hand truck','rated 150 kg (330 lb) or more'],st=['Straps over the','corner posts'],ld=['Do not','lay down'],n=['No hand truck here'])
T=dict(kr=dict(t='바닥에만 놓으세요',b=['세탁기나 다른 가전 위에 올리지 마세요.','여러 회사용 쌓기 키트나 끈을 써도 안 됩니다.'],y=['넘어져 다칠 수 있고,','냉매가 새면 불이 날 수 있습니다.'],s=['이미 쌓았다면 쓰지 말고 만지지 말고','서비스에 연락하세요.'],e=['건조기를 바닥에 놓은 뒤 이 종이를 치우세요.','설명서는 보관하세요.'],r=['설명서에 적힌 쌓기 키트 없이','세탁기 위에 올리지 마세요.'],h='손수레는 이 옆면에',two=['두 사람 +','띠 있는 가전용 손수레','정격 150 kg 이상'],st=['띠는 모서리','기둥 위로'],ld=['눕히지','마세요'],n=['손수레 금지']),
 us=W('washer'),uk=W('washing machine'),
 fr=dict(t='Installation au sol seulement',b=['Ne pas superposer sur une laveuse ou un autre','appareil, même avec un ensemble universel ou une sangle.'],y=['La sécheuse peut basculer et causer des blessures.','Une fuite de frigorigène pourrait causer un incendie.'],s=["Si elle est déjà superposée, ne pas l’utiliser ni la toucher.",'Appelez le service.'],e=['Retirez cette feuille une fois la sécheuse au sol.','Conservez le manuel.'],r=["Ne pas placer sur une laveuse sans l’ensemble",'de superposition indiqué dans le manuel.'],h='CHARIOT DE CE CÔTÉ',two=['2 personnes +','chariot pour électroménagers','capacité 150 kg (330 lb) ou plus'],st=['Sangles sur les',"montants d’angle"],ld=['Ne pas','coucher'],n=['Pas de chariot ici']),
 de=dict(t='Nur auf dem Boden aufstellen',b=['Nicht auf eine Waschmaschine oder ein anderes Gerät stellen,','auch nicht mit universellem Stapelsatz oder Gurt.'],y=['Der Trockner kann kippen und Personen verletzen.','Austretendes Kältemittel kann einen Brand verursachen.'],s=['Falls bereits gestapelt: nicht benutzen, nicht berühren.','Service anrufen.'],e=['Dieses Blatt nach dem Aufstellen entfernen.','Anleitung aufbewahren.'],r=['Nicht ohne den in der Anleitung genannten','Stapelsatz auf eine Waschmaschine stellen.'],h='SACKKARRE AN DIESER SEITE',two=['2 Personen +','Sackkarre mit Gurt','Tragkraft mind. 150 kg'],st=['Gurte über die','Eckpfosten'],ld=['Nicht','hinlegen'],n=['Keine Sackkarre hier']))
MK=dict(KR=['kr'],US=['us'],CA=['us','fr'],UK_AU=['uk'],DE=['de']); DR={'fr','de'}; KG='83 kg  (183 lb)'      # 가장 무거운 판을 올림. 실물 저울 뒤 확정
def fit(p,x,y,t,cap,wmax,b=0,c=K,a='l'):      # 폭이 넘치면 줄임
    e=text(p.ax,0,-9999,t,1,b,c,(0,0,1)); p.ax.patches[-1].remove(); cap=min(cap,wmax/e); p.t(x,y,t,cap,b,c,a); return cap
def same(ls,cap,wmax,ax,b=0):      # 여러 말이 같은 크기가 되게 가장 긴 줄로 맞춤
    w=[]
    for t in ls: w.append(text(ax,0,-9999,t,1,b,K,(0,0,1))); ax.patches[-1].remove()
    return min(cap,wmax/max(w))
def sheet(ax,o=(0,0,1),mk='KR'):      # A4. 윗판에 얹고 위 포장 트레이가 눌러 잡음 (테이프·풀 없음)
    p=P(ax,*o); L=[T[q] for q in MK[mk]]; n=len(L); p.r(0,0,210,297,'#fff','#111',.6); p.r(0,247,210,50,K,None); C=lambda k,cap,b=0:same([t for q in L for t in q[k]],cap,186,ax,b)
    ct=same([q['t'] for q in L],11 if n==1 else 8.5,186,ax,1)
    for i,q in enumerate(L): p.t(12,266.5 if n==1 else 275-i*17,q['t'],ct,1,'#fff')
    w=42 if n==1 else 33; pair(p,105-1.4*w,122 if n==1 else 147,w); y=108 if n==1 else 136; cb,cy,cs,ce=C('b',5.4 if n==1 else 4.2,1),C('y',4.6 if n==1 else 3.5),C('s',4.6 if n==1 else 3.5,1),C('e',3.6 if n==1 else 2.9)
    for q in L:
        for ls,c,b,col in((q['b'],cb,1,K),(q['y'],cy,0,K),(q['s'],cs,1,RD),(q['e'],ce,0,'#444')):
            for t in ls: y-=c*1.0; p.t(12,y,t,c,b,col); y-=c*.85
            y-=c*.75
        p.r(12,y+1,186,.4,K,None) if q is not L[-1] else 0; y-=3
    assert y>3,(mk,y)
    if DR&set(MK[mk]): p.t(198,4,'번역 검수 전 초안 / DRAFT',2.4,1,RD,'r')
def rear(ax,o=(0,0,1),mk='KR'):      # 120 x 50 영구 라벨
    p=P(ax,*o); L=[T[q] for q in MK[mk]]; n=len(L); p.r(0,0,120,50,'#fff','#111',.6,2); w=11; washer(p,14,6,w); dryer(p,14,6+w*1.42,w); ban(p,14+w/2,6+w*1.42,w*1.05)
    c=same([t for q in L for t in q['r']],3.6 if n==1 else 3.0,78,ax,1); y=28 if n==1 else 39
    for q in L:
        for t in q['r']: p.t(38,y,t,c,1); y-=c*1.9
        y-=4
    if DR&set(MK[mk]): p.t(117,2.2,'검수 전',1.6,1,RD,'r')
def manual(ax,o=(0,0,1)):      # 설명서 설치 장 맨 앞 그림 150 x 100 (글 없음)
    p=P(ax,*o); p.r(0,0,150,100,'#fff','#bbb',.4)
    w=27; pair(p,24,12,w)
    p.ax.patches[-1]
def man(p,x,y,s,face=1):      # 사람 (키 s)
    p.c(x,y+s*.9,s*.085,K,None); p.l((x,y+s*.72),(x,y+s*.45),s*.15); p.l((x-s*.03,y+s*.42),(x-s*.07,y+s*.04),s*.075); p.l((x+s*.03,y+s*.42),(x+s*.09,y+s*.04),s*.075); p.l((x,y+s*.74),(x+face*s*.2,y+s*.56),s*.06)
def truck(ax,o=(0,0,1),mk='KR'):      # 상자 옆면 표시 200 x 150
    p=P(ax,*o); L=[T[q] for q in MK[mk]]; n=len(L); p.r(0,0,200,150,'#fff','#111',.8); p.r(0,120,200,30,K,None); c=same([q['h'] for q in L],9 if n==1 else 7.5,184,ax,1)
    for i,q in enumerate(L): p.t(8,130.5 if n==1 else 137-i*12,q['h'],c,1,'#fff')
    # 옆에서 본 상자: 손수레 등판이 이 옆면에 닿음. 앞 유리는 다른 면
    a=math.radians(14); rt=lambda u,v:(43+u*math.cos(a)+v*math.sin(a),24-u*math.sin(a)+v*math.cos(a))
    B=[rt(*q) for q in((0,0),(36,0),(36,64),(0,64))]; p.p(B,'#D9BE95',K,1.6)
    for u in(3,33): p.l(rt(u,1),rt(u,63),2.2,'#A98455')      # 모서리 기둥
    p.l(rt(-3,-1.6),rt(24,-1.6),2.4); p.l(rt(-3,-1.6),rt(-3,78),2.4); p.l(rt(-3,78),rt(-11,81),2.4); p.c(*rt(-6,-5),7,'#fff',K,2.6); p.c(*rt(-6,-5),2,K,None); p.l((12,11.5),(118,11.5),1)
    for v in(20,46): p.l(rt(-3,v),rt(37.5,v),2.4,O)
    man(p,19,12,82); man(p,109,12,82,-1)
    X=126; p.r(X,102,66,14,'none',K,1.4,1.5); p.t(X+33,106,KG,4.6,1,K,'c')
    def blk(x,y,k,cap,wm,col=K):
        c=same([t for q in L for t in q[k]],cap,wm,ax,1)
        for i,q in enumerate(L):
            for t in q[k]: y-=c; p.t(x,y,t,c,1,col); y-=c*.55
            y-=c*.5
        return y,c
    y,c1=blk(X,98,'two',4 if n==1 else 3,66); y,c2=blk(X,y-2,'st',4 if n==1 else 3,66,'#B4500F')
    p.p([(X+2,18),(X+26,18),(X+26,32),(X+2,32)],'#D9BE95',K,1.4); ban(p,X+14,25,12.5); y3,c3=blk(X+30,33 if n==1 else 36,'ld',4 if n==1 else 3,36); assert y>38 and y3>8,(mk,y,y3)
    p.t(8,3.5,'초안: 수레 시험, 실물 무게, 번역 확인 전 / DRAFT',2.2,1,RD)
def notruck(ax,o=(0,0,1),mk='KR'):      # 앞면·뒷면 80 x 80, 글자 5 이상
    p=P(ax,*o); L=[T[q] for q in MK[mk]]; n=len(L); p.r(0,0,80,80,'#fff','#111',.8); q=P(ax,o[0]+(8 if n==1 else 13)*o[2],o[1]+(12 if n==1 else 20)*o[2],o[2]*(.8 if n==1 else .67)); q.r(34,26,24,36,'#D9BE95',K,1.6); q.l((30,22),(50,22),2.4); q.l((30,22),(30,68),2.4); q.l((30,68),(23,71),2.4); q.c(27,19,5,'#fff',K,2.4); ban(q,41,43,30)
    ls=[t for r in L for t in r['n']]; c=same(ls,6,74,ax,1); assert c>=5,(mk,c)
    for i,t in enumerate(ls): p.t(40,7+(len(ls)-1-i)*9,t,c,1,K,'c')
if __name__=='__main__':
    import glob
    for f in glob.glob(D+'/labels_install/*.pdf'): os.remove(f)      # 이 스크립트가 만든 것만 있는 폴더
    for mk in MK:
        for n,f,w,h in(('sheet_top_A4',sheet,210,297),('rear_label_120x50',rear,120,50),('box_side_200x150',truck,200,150),('box_front_rear_80x80',notruck,80,80)): g,a=fig(w,h); f(a,mk=mk); g.savefig(f'{D}/labels_install/{mk}_{n}.pdf'); plt.close(g)
    g,a=fig(150,100); manual(a); g.savefig(D+'/labels_install/all_manual_picture_150x100.pdf'); plt.close(g); N=dict(KR='한국',US='미국',CA='캐나다 (같은 크기)',UK_AU='영국·호주',DE='독일 (검수 전)')
    g,a=fig(560,262); a.add_patch(Rectangle((0,0),560,262,fc='#F4F2EE')); q=P(a)
    for i,mk in enumerate(MK): x=8+i*110; q.t(x,254,N[mk],4,1); sheet(a,(x,102,.495),mk); rear(a,(x,53,.866),mk)
    k=.055; q.t(8,42,'뒤판 라벨 자리 (뒤에서 본 그림): x 390~510, z 690~740. 가운데 보강판과 구멍, 루버를 피함.',3.2); q.t(8,35,'설치 뒤에는 안 보이므로 안내지·설명서·판매 글과 함께 씀. 명판과 같은 문지름·붙음 시험.',3.2); q.t(8,28,'안내지는 테이프 없이 윗판에 얹고 위 포장 트레이가 눌러 잡음 (윗판 자국 없음).',3.2); x0,y0=230,3; q.r(x0,y0,600*k,809*k,'#EDEBE6',K,1); q.r(x0+240*k,y0,120*k,809*k,'#DAD7D0',None); q.r(x0+90*k,y0+670*k,120*k,50*k,'#fff',RD,1.2); q.t(290,42,'설명서 설치 장 맨 앞 그림 (글 없음)',3.2); manual(a,(395,2,.46)); g.savefig(D+'/img_d2/floor_only.png',dpi=110); plt.close(g)
    g,a=fig(560,150); a.add_patch(Rectangle((0,0),560,150,fc='#F4F2EE')); q=P(a)
    for i,mk in enumerate(MK): x=8+i*110; q.t(x,142,N[mk],4,1); truck(a,(x,58,.52),mk); notruck(a,(x,8,.56),mk)
    q.t(62,40,'위: 옆면 두 곳 (200 x 150)',2.8); q.t(62,34,'아래: 앞·뒷면 (80 x 80)',2.8); g.savefig(D+'/img_d2/box_handtruck.png',dpi=110)
