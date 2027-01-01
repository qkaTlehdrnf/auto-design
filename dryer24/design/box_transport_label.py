"""상자 운송 정보 라벨 (R290). python box_transport_label.py → labels_box/*.pdf (1:1), img_d2/box_transport_label.png
글은 인증 92·94절 근거. 법률 의견과 프랑스어 원어민 검수 전. 위험물 마름모 표는 쓰지 않음 (면제 화물에 붙이면 위험물로 읽힘)."""
import os,matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from matplotlib.patches import PathPatch,Rectangle,Circle,Polygon
from matplotlib.transforms import Affine2D
D=os.path.dirname(os.path.abspath(__file__)); FD=os.path.expanduser('~/work/font/package/dist/public/static/'); INK='#111'
F=[FontProperties(fname=FD+'Pretendard-Medium.otf'),FontProperties(fname=FD+'Pretendard-Bold.otf')]; CAP=[TextPath((0,0),'H',100,prop=f).get_extents().height/100 for f in F]
def text(ax,x,y,t,cap,b=0,c=INK,o=(0,0,1)):
    p=TextPath((0,0),t,cap/CAP[b],prop=F[b]); ax.add_patch(PathPatch(p,fc=c,lw=0,transform=Affine2D().translate(x,y).scale(o[2]).translate(o[0],o[1])+ax.transData)); return p.get_extents().x1
def noair(ax,x,y,r,o):
    tr=Affine2D().scale(r/10).translate(x,y).scale(o[2]).translate(o[0],o[1])+ax.transData
    pl=[(0,8),(1.1,6),(1.1,2),(8,-1.6),(8,-3),(1.1,-1.2),(.8,-5),(2.8,-6.6),(2.8,-7.6),(0,-6.9)]; pl+=[(-a,b) for a,b in pl[::-1]]
    ax.add_patch(Polygon([(a*.72,b*.72) for a,b in pl],fc='#fff',lw=0,transform=tr))
    s=.62; ax.add_patch(Polygon([(-6.6-s,6.6-s),(-6.6+s,6.6+s),(6.6+s,-6.6+s),(6.6-s,-6.6-s)],fc='#fff',lw=0,transform=tr))
    from matplotlib.patches import Annulus
    ax.add_patch(Annulus((0,0),10,1.3,fc='#fff',lw=0,transform=tr))
W=148; HH=(80,119); DRAFT=1      # 확인이 끝나면 0
def label(ax,g,mod,ex,o=(0,0,1)):      # ex 1 = 면제 글 있는 판 (3배 압력 성적서 뒤), 0 = 없는 판
    H=HH[ex]; over=[]
    R=lambda x,y,w,h,c,e=None:ax.add_patch(Rectangle((x,y),w,h,fc=c,ec=e or c,lw=.6 if e else 0,transform=Affine2D().scale(o[2]).translate(o[0],o[1])+ax.transData))
    T=lambda x,y,t,c,b=0,k=INK:over.append((t,x+text(ax,x,y,t,c,b,k,o)))
    R(0,0,W,H,'#fff','#111'); R(0,H-31,W,31,'#111'); noair(ax,17,H-15.5,12,o)
    T(34,H-12.2,'NOT FOR AIR TRANSPORT',6,1,'#fff'); T(34,H-19.6,'INTERDIT AU TRANSPORT AÉRIEN',3.6,1,'#fff'); T(34,H-26.6,'항공 운송 금지',3.8,1,'#fff')
    y=H-40; T(6,y,'Heat pump module (spare part)' if mod else 'Heat pump tumble / clothes dryer',4,1)
    T(6,y-7.5,f'Contains {g} g R290 (flammable gas) in a sealed refrigerating circuit',2.8); T(6,y-12.6,f'Contient {g} g de R290 (gaz inflammable) dans un circuit frigorifique scellé',2.4)
    R(6,y-17,W-12,.35,'#111'); y-=17
    T(6,y-5.4,'Damaged or leaking: do not ship. Keep away from ignition sources and ventilate.',2.4,1)
    T(6,y-10,("Si le module est endommagé ou fuit" if mod else "Si l’appareil est endommagé ou fuit")+' : ne pas expédier.',2.05); T(6,y-13.6,"Tenir éloigné des sources d’inflammation et aérer.",2.05)
    if ex:      # 맨 아래 한 덩어리: 반품 때 이 칸만 스티커로 덮음
        R(4,4,W-8,40,'#fff','#111')
        T(7,38.6,'New, undamaged units only. Transport exemptions used (less than 12 kg of gas):',2.35,1)
        T(7,34.6,"Appareils neufs et intacts seulement. Exemptions de transport utilisées (moins de 12 kg de gaz) :",1.95) if not mod else T(7,34.6,"Modules neufs et intacts seulement. Exemptions de transport utilisées (moins de 12 kg de gaz) :",1.95)
        for i,t in enumerate(('Sea / Mer : IMDG Code, SP 291','EU, UK road / Route UE, R.-U. : ADR, SP 291','US road, rail, sea: 49 CFR 173.307(a)(4)(iii)','Canada road, rail / Route, rail : TDG Regulations / Règlement TMD, SP / DP 104')): T(7,29.4-i*4.3,t,2.3)
        T(7,10.6,'Returns: cover this panel completely.  /  Retours : couvrir entièrement cet encadré.',2.0,1); 
    if DRAFT: T(7,5.6 if ex else 3.2,'초안: 확인 전 사용 금지 / DRAFT, NOT FOR USE',2.4,1,'#c00000')
    bad=[(t,round(e,1)) for t,e in over if e>W-5]; assert not bad,bad
def fig(w,h): f=plt.figure(figsize=(w/25.4,h/25.4)); a=f.add_axes([0,0,1,1]); a.set_xlim(0,w); a.set_ylim(0,h); a.axis('off'); return f,a
if __name__=='__main__':
    for ex,v in((0,'A_no_exemption'),(1,'B_exemption')):
        for n,g,m in(('product_114',114,0),('product_140',140,0),('module_114',114,1),('module_140',140,1)):
            f,a=fig(W,HH[ex]); label(a,g,m,ex); f.savefig(f'{D}/labels_box/{v}_{n}.pdf'); plt.close(f)
    f,a=fig(400,190); a.add_patch(Rectangle((0,0),400,190,fc='#F4F2EE'))
    label(a,140,0,0,(8,98,1)); label(a,140,0,1,(164,59,1))
    text(a,8,182,'가: 압력 3배 시험 성적서가 나오기 전',3.2,1); text(a,164,182,'나: 성적서가 나온 뒤',3.2,1)
    k=.095; x0,y0=326,80; a.add_patch(Rectangle((x0,y0),640*k,886*k,fc='#C9A77C',ec='#7d6240',lw=.8)); label(a,140,0,1,(x0+(640-40-148)*k,y0+(886-60-119)*k,k))
    text(a,x0,y0-6,'상자 앞면과 뒷면, 위 60·옆 40',2.4); text(a,8,90,'실제 크기 148 x 80 / 148 x 119 mm',2.8)
    text(a,8,46,'반품 때',3.2,1); text(a,8,39,'142 x 42 흰 불투명 스티커로',2.6); text(a,8,34,'아래 칸만 덮음. 항공 금지와',2.6); text(a,8,29,'손상·누설 줄은 보이게 남김',2.6)
    o=(164,8,.4); label(a,140,0,1,o); a.add_patch(Rectangle((164+3*.4,8+3*.4),142*.4,42*.4,fc='#fff',ec='#888',lw=.8,ls='--')); text(a,176,16,'(덮은 스티커)',2.2,0,'#888')
    f.savefig(D+'/img_d2/box_transport_label.png',dpi=130)
