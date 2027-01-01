"""상자 면의 라벨·밴드 자리 (앞뒤 640 x 886, 옆 730 x 886). python box_layout.py → img_d2/box_layout.png. 겹침을 assert 로 봄"""
import matplotlib; matplotlib.use('Agg')
import box_transport_label as B, floor_only as F, rating_labels as R
from matplotlib.patches import Rectangle
from matplotlib.transforms import Affine2D
from PIL import Image
H=886; BW=16      # 밴드 폭은 가정
FR={'가스 운송 표시 (B, 148 x 119)':(452,H-60-119,148,119),'손수레 금지 (80 x 80)':(40,H-60-80,80,80),'번호 라벨 (100 x 50, 앞면만)':(500,60,100,50)}
BD=(150,580)      # 옆면 밴드 가운데, 앞에서 (생산기술 01-01)
SD={'손수레 쓰는 면 (200 x 150, 양 옆)':(265,620,200,150),'문 방향 라벨 (150 x 180, 오른 옆면)':(290,350,150,180)}
def chk(A,W,ex=[]):
    L=list(A.values())
    for i,(x,y,w,h) in enumerate(L):
        assert x>=40 and y>=40 and x+w<=W-40 and y+h<=H-40
        for a,b,c,d in L[:i]+ex: assert x>=a+c+20 or a>=x+w+20 or y>=b+d+20 or b>=y+h+20
chk(FR,640); chk(SD,730,[(b-BW/2,0,BW,H) for b in BD])
k=.25; f,ax=B.fig((640+730)*k+45,H*k+32); X2=640*k+30
for x,w,t in((10,640,'앞면 (뒷면은 번호 라벨만 없음)'),(X2,730,'오른 옆면 (왼쪽이 제품 앞)')): ax.add_patch(Rectangle((x,10),w*k,H*k,fc='#C9A77C',ec='#7d6240',lw=.8)); B.text(ax,x,H*k+14,t,3.2,1)
def cap(A,x0,W):
    for t,(x,y,w,h) in A.items(): B.text(ax,x0+min(x,W-190)*k,10+y*k-5,t,2.2)
o=lambda A,i,x0:(lambda v:(x0+v[0]*k,10+v[1]*k,k))(list(A.values())[i])
B.label(ax,140,0,1,o(FR,0,10)); F.notruck(ax,o(FR,1,10),'KR'); x,y,s=o(FR,2,10); ax.add_patch(Rectangle((x,y),100*k,50*k,fc='#fff',lw=0)); p=len(ax.patches); R.carton(ax,'KR')
for q in ax.patches[p:]: q.set_transform((q.get_data_transform()-ax.transData)+Affine2D().scale(s).translate(x,y)+ax.transData)
for b in BD: ax.add_patch(Rectangle((X2+(b-BW/2)*k,10),BW*k,H*k,fc='#e8e8e8',ec='#999',lw=.4)); B.text(ax,X2+b*k-8,5,f'밴드 {b}',2.2)
F.truck(ax,o(SD,0,X2),'KR'); x,y,s=o(SD,1,X2); ax.imshow(Image.open(B.D+'/door_side/label150x180_R_ko.png').convert('L'),cmap='gray',extent=(x,x+150*k,y,y+180*k),zorder=3,interpolation='antialiased'); ax.set_xlim(0,(640+730)*k+45); ax.set_ylim(0,H*k+32)
cap(FR,10,640); cap(SD,X2,730); f.savefig(B.D+'/img_d2/box_layout.png',dpi=110)
