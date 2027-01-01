"""모듈 뗀 건조기에 붙이는 표 셋 (인증 157-3·160·164절 글). 실제 크기 PDF·PNG → labels_module_out/. python module_out_labels.py
한국어·영어만 확정 글. 프랑스어 (캐나다·프랑스) 와 나머지 EU 말은 초안, 원어민 검수 전 인쇄 금지."""
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as p,matplotlib.patches as m,os
from matplotlib.font_manager import FontProperties as FP
D=os.path.dirname(os.path.abspath(__file__))+'/';O=D+'labels_module_out/';os.makedirs(O,exist_ok=True)
for q in os.listdir(O): os.remove(O+q)
F=lambda mm:FP(fname=D+'KR.otf',size=mm/.3528/.72)      # 대문자 높이 mm
# 켜지 마세요, 꽂지 마세요, 떼었습니다, 덮개, 표 떼기
T=dict(
KO=('켜지 마세요','꽂지 마세요','냉매 부품을 떼었습니다.','플러그를 꽂지 마세요.','이 덮개를 열지 마세요.','새 부품을 달면 이 표를 뗍니다.','켜지 마세요.'),
EN=('Do not turn on','Do not plug in','Refrigerant module removed.','Do not plug in.','Do not open this cover.','Remove this label when the new part is fitted.','Do not turn on.'),
FR_CA=('Ne pas mettre en marche','Ne pas brancher','Module frigorifique retiré.','Ne pas brancher.','Ne pas ouvrir ce panneau.','Retirer cette étiquette lorsque la nouvelle pièce est installée.','Ne pas mettre en marche.'),
FR=('Ne pas mettre en marche','Ne pas brancher','Module frigorifique retiré.','Ne pas brancher.','Ne pas ouvrir ce capot.','Retirer cette étiquette une fois la nouvelle pièce montée.','Ne pas mettre en marche.'),
DE=('Nicht einschalten','Nicht einstecken','Kältemodul ausgebaut.','Netzstecker nicht einstecken.','Diese Abdeckung nicht öffnen.','Dieses Schild entfernen, wenn das neue Teil eingebaut ist.','Nicht einschalten.'),
IT=('Non accendere','Non inserire la spina','Modulo refrigerante rimosso.','Non inserire la spina.','Non aprire questo coperchio.','Togliere questa etichetta quando il nuovo componente è montato.','Non accendere.'),
ES=('No encender','No enchufar','Módulo de refrigeración retirado.','No enchufar.','No abrir esta tapa.','Quitar esta etiqueta cuando se instale la pieza nueva.','No encender.'),
NL=('Niet inschakelen','Stekker niet insteken','Koelmodule verwijderd.','Stekker niet insteken.','Deze afdekking niet openen.','Verwijder dit label wanneer het nieuwe onderdeel is geplaatst.','Niet inschakelen.'),
SV=('Slå inte på','Sätt inte i kontakten','Kylmodulen är borttagen.','Sätt inte i kontakten.','Öppna inte denna lucka.','Ta bort etiketten när den nya delen är monterad.','Slå inte på.'),
PL=('Nie włączać','Nie podłączać do prądu','Moduł chłodniczy wymontowany.','Nie podłączać do prądu.','Nie otwierać tej osłony.','Usunąć tę etykietę po zamontowaniu nowej części.','Nie włączać.'))
LOW=[]
def make(n,W,H,a_,b_,kind):
    one=a_ is b_
    bar={'plate':26,'control':14,'plug':15}[kind];f=p.figure(figsize=(W/25.4,H/25.4));a=f.add_axes([0,0,1,1]);a.set_xlim(0,W);a.set_ylim(0,H);a.axis('off')
    hi=1 if kind=='plug' else 0; x0=5 if kind!='plug' else 4; lim=W-4
    a.add_patch(m.Rectangle((0,0),W,H,fc='white',ec='#1b1c1e',lw=1.5));a.add_patch(m.Rectangle((0,H-bar),W,bar,fc='#F2B705',ec='none'))
    k=bar*.36;cx,cy=x0+k,H-bar/2;a.add_patch(m.Polygon([(cx-k,cy-k*.8),(cx+k,cy-k*.8),(cx,cy+k*.95)],closed=True,fc='#1b1c1e'));a.text(cx,cy-k*.12,'!',ha='center',va='center',color='#F2B705',fontproperties=F(bar*.33))
    f.canvas.draw()
    def put(x,y,t,h,L):      # 넘치면 줄임
        while 1:
            q=a.text(x,y,t,va='center',color='#1b1c1e',fontproperties=F(h));w=q.get_window_extent().transformed(a.transData.inverted())
            if w.x1<=L: return h
            q.remove();h-=.1
    hl=W-4
    if kind=='plug': a.add_patch(m.Circle((W-5,cy),2.2,fc='white',ec='#1b1c1e',lw=1));hl=W-9
    hs=[put(cx+k+2,cy,a_[hi] if one else a_[hi]+'  /  '+b_[hi],bar*.28,hl)]
    if kind=='plate': R=[(0,2,8),(0,3,8),(1,2,7),(1,3,7),None,(0,4,8),(1,4,7),None,'tel',(0,5,4.5),(1,5,4.5)]
    elif kind=='control': R=[(0,(2,3),4.6),(1,(2,3),4.6),'tel',(0,5,3.2),(1,5,3.2)]
    else: R=[(0,(2,6),3.8),(1,(2,6),3.8),'tel',(0,5,3.),(1,5,3.)]
    if one: R=[q for q in R if not(isinstance(q,tuple) and q[0]==1)]
    L=(a_,b_);sz=lambda q:5*.9 if q is None else (8 if kind=='plate' else 5 if kind=='control' else 4.5)*1.6 if q=='tel' else q[2]*1.6
    sc=(H-bar-4)/sum(sz(q) for q in R);y=H-bar-2
    for q in R:
        h=sz(q)*min(sc,1.25);y-=h
        if q is None: continue
        if q=='tel': hs.append(put(x0,y+h/2,'{전화 / Phone}',h/1.6/max(min(sc,1.25),1),lim));continue
        t=L[q[0]][q[1]] if isinstance(q[1],int) else ' '.join(L[q[0]][j] for j in q[1]);hs.append(put(x0,y+h/2,t,min(q[2],h/1.5),lim))
    LOW.append((n,round(min(hs),1)));f.savefig(O+n+'.pdf')
    if b_ in(T['EN'],T['FR_CA']) and a_ in(T['KO'],T['EN']) or a_ is T['DE']: f.savefig(O+n+'.png',dpi=200)
    p.close(f)
for tag,x,y in[('KR','KO','EN'),('US_UK_AU','EN','EN'),('CA','EN','FR_CA')]+[(c,c,'EN') for c in('DE','FR','IT','ES','NL','SV','PL')]:
    for kind,W,H in(('plate',260,150),('control',170,60),('plug',125,75)): make(f'{tag}_{kind}_{W}x{H}'+('' if tag in('KR','US_UK_AU') else '_DRAFT'),W,H,T[x],T[y],kind)
print('가장 작은 글자 (대문자 높이 mm)',sorted(LOW,key=lambda q:q[1])[:8])
