"""물통 6i 그림: (왼) 뺀 물통을 앞 아래에서 본 받침 홈, (오른) 위에서 본 140 mm 줄·손 그림, (아래) 미국 앞 표시 104x23 mm → img_d2/tank_6i.png"""
import cadquery as cq,os,math,glob
from OCP.HLRBRep import HLRBRep_Algo,HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2,gp_Pnt,gp_Dir
from OCP.BRepLib import BRepLib
from PIL import Image,ImageDraw,ImageFont
D='/mnt/project-files/dryer24/design/';P=D+'step_tank/'
F=lambda s:ImageFont.truetype(next(f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'DejaVuSans-Bold.' in f or 'LiberationSans-Bold.' in f),s)
sh=[s for q in('tank_body_6i','tank_front','tank_lid','band_drawer') for s in cq.importers.importStep(P+q+'.step').solids().vals()]
def view(el,az,w,h,cx,S,marks):
    e,a=math.radians(el),math.radians(az);n=(-math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e));xd=(math.cos(a),-math.sin(a),0)
    yd=(n[1]*xd[2]-n[2]*xd[1],n[2]*xd[0]-n[0]*xd[2],n[0]*xd[1]-n[1]*xd[0]);pr=lambda p:(sum(u*v for u,v in zip(p,xd)),sum(u*v for u,v in zip(p,yd)))
    H=HLRBRep_Algo();[H.Add(s.wrapped) for s in sh];H.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0,0,0),gp_Dir(*n),gp_Dir(*xd))));H.Update();H.Hide();r=HLRBRep_HLRToShape(H)
    im=Image.new('RGB',(2*w,2*h),'white');d=ImageDraw.Draw(im);o=pr(cx);m=lambda p:((pr(p)[0]-o[0])*S*2+w,h-(pr(p)[1]-o[1])*S*2)
    marks(d,m)
    for f,k in((r.VCompound,4),(r.OutLineVCompound,5)):
        c=f()
        if c is None or c.IsNull(): continue
        BRepLib.BuildCurves3d_s(c)
        for ed in cq.Shape.cast(c).Edges():
            q=[ed.positionAt(t/12) for t in range(13)];d.line([((v.x-o[0])*S*2+w,h-(v.y-o[1])*S*2) for v in q],fill='#1D1E20',width=k)
    return im.resize((w,h),Image.LANCZOS)
def under(d,m): d.polygon([m(p) for p in((23.1,3.3,695),(106,3.3,695),(106,39,695),(23.1,39,695))],fill='#F6C9A4')
def line(d,m):
    for p in(((21,138.5,842),(145,138.5,842),(145,141.5,842),(21,141.5,842)),((21,138.5,842),(21,141.5,842),(20.5,141.5,740),(20.5,138.5,740))): d.polygon([m(q) for q in p],fill='#5B5B5D')
    # 140 줄에 맞춰 그림은 10 앞으로
    # 두 손 그림 (옆에서 본 통 앞부분): 위 손은 손잡이 막대를 감고, 아래 손은 앞 아래 홈을 받침. 화살표 없음 (법률 102-6절)
    def R(q,c='#1D1E20'): d.polygon([m((x,y-10,842)) for x,y in q],fill=c)
    box=lambda x0,x1,y0,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    def cap(a,b,w,c='#1D1E20'):
        t=math.atan2(b[1]-a[1],b[0]-a[0]);R([(a[0]+w*math.cos(t+math.pi/2+k*math.pi/12),a[1]+w*math.sin(t+math.pi/2+k*math.pi/12)) for k in range(13)]+[(b[0]+w*math.cos(t-math.pi/2+k*math.pi/12),b[1]+w*math.sin(t-math.pi/2+k*math.pi/12)) for k in range(13)],c)
    R([(66,138),(116,138),(116,102),(90,102),(90,107),(72,107),(72,102),(66,102)]);R([(68.5,135.5),(113.5,135.5),(113.5,104.5),(92.5,104.5),(92.5,109.5),(69.5,109.5),(69.5,104.5),(68.5,104.5)],'#FFFFFF')
    R(box(66,86,126,135.5),'#FFFFFF');R(box(66,68.5,123.5,126));R(box(66,86,123.5,126));R(box(83.5,86,123.5,138));cap((70,133.5),(70,133.5),3.4)
    for a,b,w in(((44,140),(64,140),3.6),((64,140),(77,139),2.6),((77,139),(77,129.5),2.4),((44,98),(64,98),3.6),((64,98),(80,99),2.6),((80,99),(81,104.5),2.4)): cap(a,b,w)
W,H_=900,640
A=view(-32,28,W,H_,(83,110,745),2.9,under);Bv=view(42,28,W,H_,(83,120,800),2.9,line)
L=Image.new('RGB',(143*9,20*9),'#1D1E20');d=ImageDraw.Draw(L)
def t(y,cap,s):      # cap = 대문자 높이 mm
    z=10
    while F(z).getbbox('H')[3]-F(z).getbbox('H')[1]<cap*9: z+=1
    b=d.textbbox((0,0),s,font=F(z));d.text((27,y*9-b[1]),s,fill='white',font=F(z));print(s,'너비 mm',round((b[2]-b[0])/9,1),'(칸 137)')
t(1.6,5,'CAUTION');t(8.6,3.5,'Full tank 15.6 lb (7.1 kg). No stop.');t(14.0,3.5,'Hold with both hands. It can fall and hurt you.')
im=Image.new('RGB',(W*2,H_+L.size[1]+60),'white');im.paste(A,(0,0));im.paste(Bv,(W,0));im.paste(L,((2*W-L.size[0])//2,H_+30));im.save(D+'img_d2/tank_6i.png')
