"""세제 서랍 표백제 금지 자리: 세제 칸 앞쪽에 턱 (x12~77, y30~46, z832 = 앞턱과 같은 높이) 을 세우고 63 x 16 에 도드라진 글자 0.3 (금형 끼움쇠). 24·27인치 같은 서랍 (27인치 z+140). python drawer_bleach.py 나올폴더"""
import sys,os,math,cadquery as cq
from PIL import Image,ImageDraw,ImageFont
O=sys.argv[1];d0='/mnt/project-files/washer/cad/parts/'
B=lambda a,b,c,d,e,f:cq.Workplane('XY').box(b-a,d-c,f-e,centered=False).translate((a,c,e))
s=cq.importers.importStep(d0+'drawer.step')
n=s.union(B(11,77,30,46,784,832)).cut(B(12.5,75.5,31,44,780,830)).clean()
W=cq.Workplane('YZ').polyline([(31,832),(46.1,832-15.1*math.tan(math.radians(2))),(46.1,832.5),(31,832.5)]).close().extrude(64.5).translate((11.9,0,0))      # 윗면을 세제 칸 쪽으로 2도 (인증 40절)
n=n.cut(W).clean();v=n.val();print('덩어리',len(n.solids().vals()),v.isValid(),'더한 살 cm3',round((v.Volume()-s.val().Volume())/1000,1),'세제 칸 줄어듦 mL',round(63*15*41.5/1000,1),'옛 칸 mL',round(63*162*41.5/1000))
cq.exporters.export(n,O+'/drawer_bleach.step');cq.exporters.export(n,'/tmp/dn.stl',tolerance=.05)
K=30;c='#E4E0D8';F=lambda cap:(lambda f:ImageFont.truetype(f,int(cap*K/.727)))(os.path.expanduser('~/work/KR.otf'))
def art(path,lines):
    im=Image.new('RGB',(63*K,16*K),'#4A5057');d=ImageDraw.Draw(im);q=lambda x,y:(x*K,y*K);w=int(.65*K)
    # 금지 그림: 병 + Cl + 둥근 금지 테
    d.line([q(7,3.2),q(9,3.2),q(9,5),q(11,7),q(11,12.4),q(5,12.4),q(5,7),q(7,5),q(7,3.2),q(9,3.2)],fill=c,width=int(.5*K),joint='curve')
    d.text(q(6.95,10.55),'Cl',font=F(2.1),fill=c,anchor='mm')
    d.ellipse([*q(1,1),*q(15,15)],outline=c,width=w);a=7*math.cos(math.pi/4)-.2
    d.line([q(8-a,8-a),q(8+a,8+a)],fill='#4A5057',width=int(1.5*K));d.line([q(8-a,8-a),q(8+a,8+a)],fill=c,width=w)
    for i,t in enumerate(lines):
        y=8+(i-(len(lines)-1)/2)*5.4;f=F(2.5);print(t,round(f.getlength(t)/K,1));d.text(q(17.5,y),t,font=f,fill=c,anchor='lm')
    im.save(path)
art('/tmp/lab_na.png',['No chlorine bleach','Pas de javellisant au chlore']);art('/tmp/lab_en.png',['No chlorine bleach']);art('/tmp/lab_kr.png',['염소계 표백제 금지']);art('/tmp/lab_x.png',[])
import vtk
R=vtk.vtkRenderer();R.SetBackground(.93,.92,.9)
def stl(p,col,dy=0,dz=0):
    r=vtk.vtkSTLReader();r.SetFileName(p);m=vtk.vtkPolyDataMapper();m.SetInputConnection(r.GetOutputPort());a=vtk.vtkActor();a.SetMapper(m);a.SetPosition(0,dy,dz);a.GetProperty().SetColor(*[int(col[i:i+2],16)/255 for i in(1,3,5)]);a.GetProperty().SetSpecular(.15);R.AddActor(a)
P=-150
stl('/tmp/dn.stl','#4A5057',P);stl('/tmp/drawer_front.stl','#0B0C0E',P)
for nme,col in(('band_control','#0B0C0E'),('top_panel','#F1F0EC'),('front_panel','#F1F0EC')):
    q=cq.importers.importStep(d0+nme+'.step');cq.exporters.export(q,f'/tmp/_{nme}.stl',tolerance=.2);stl(f'/tmp/_{nme}.stl',col)
pl=vtk.vtkPlaneSource();pl.SetOrigin(12.5,45.6+P,832.1);pl.SetPoint1(75.5,45.6+P,832.1);pl.SetPoint2(12.5,29.6+P,832.1)
# 위에서 볼 때 앞이 아래: 그림 위 = 뒤
pl.SetOrigin(12.5,29.6+P,832.1);pl.SetPoint1(75.5,29.6+P,832.1);pl.SetPoint2(12.5,45.6+P,831.65)
rd=vtk.vtkPNGReader();rd.SetFileName('/tmp/lab_na.png');t=vtk.vtkTexture();t.SetInputConnection(rd.GetOutputPort());t.InterpolateOn();m=vtk.vtkPolyDataMapper();m.SetInputConnection(pl.GetOutputPort());a=vtk.vtkActor();a.SetMapper(m);a.SetTexture(t);a.GetProperty().LightingOff();R.AddActor(a)
W=vtk.vtkRenderWindow();W.SetOffScreenRendering(1);W.SetMultiSamples(8);W.SetSize(1400,1000);W.AddRenderer(R);C=R.GetActiveCamera()
C.SetPosition(150,-600,1450);C.SetFocalPoint(75,-75,828);C.SetViewUp(0,0,1);C.SetViewAngle(17);R.ResetCameraClippingRange();W.Render()
f=vtk.vtkWindowToImageFilter();f.SetInput(W);f.ReadFrontBufferOff();w=vtk.vtkPNGWriter();w.SetFileName(O+'/drawer_bleach.png');w.SetInputConnection(f.GetOutputPort());w.Write()
a=Image.open(O+'/drawer_bleach.png').convert('RGB');W2=Image.new('RGB',(1400,1290),'#F4F2EE');W2.paste(a,(0,0));d=ImageDraw.Draw(W2);f=ImageFont.truetype(os.path.expanduser('~/work/KR.otf'),24)
for x,t,p,z in((40,'북미 (63 x 16 mm)','na',(660,168)),(735,'영국·호주·뉴질랜드','en',(290,74)),(1050,'한국','kr',(210,53)),(1290,'유럽','x',(74,74))):
    i=Image.open(f'/tmp/lab_{p}.png');i=i.crop((0,0,480,480)) if p=='x' else i;d.text((x,1030),t,font=f,fill='#333');W2.paste(i.resize(z,Image.LANCZOS),(x,1070))
W2.save(O+'/drawer_bleach.png')
