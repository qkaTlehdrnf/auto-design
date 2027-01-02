"""탈수 시작 (90 → 600 rpm, 편심 0.40 kg 앞, 젖은 빨래 2 kg) 의 계산 결과 동영상. 움직임 실제 크기. 드럼 회전은 계산 각도를 1/6 로 늦춰 보임."""
import numpy as np,pyvista as pv,subprocess,os,dyn
from render import mesh,J,H0
o,G,R=dyn.case(.4,.116,600,2); n=len(o); D=o[:,13:].reshape(n,-1,3)*1000; P0=dyn.PTS*1000; rpm=o[:,0]*60/6.28319; ph=np.cumsum(o[:,0])*1e-3
def rig(d):
    A=P0-P0.mean(0);B=P0+d;c=B.mean(0);U,_,Vt=np.linalg.svd(A.T@(B-c));Q=Vt.T@np.diag([1,1,np.linalg.det(Vt.T@U.T)])@U.T; T=np.eye(4);T[:3,:3]=Q;T[:3,3]=c-Q@P0.mean(0);return T
p=pv.Plotter(off_screen=True,window_size=(1000,900)); p.set_background('#F4F5F7'); p.remove_all_lights()
for lp,li in (((-2500,-2500,2600),.62),((2600,-2200,1500),.42),((0,-2600,600),.3)): p.add_light(pv.Light(position=lp,focal_point=(300,300,420),intensity=li,light_type='scene light'))
A=[];H={'front_panel','top_panel','side_panel_L','door_gasket','tub_front','cw_front_L','cw_front_R'}
for k,v in J.items():
    if v['g'] in 'DT' or k in H or 'band' in k or 'drawer' in k or 'disp' in k or k=='ui_carrier' : continue
    a=p.add_mesh(mesh(k,.8),color=v['color'],smooth_shading=True,split_sharp_edges=True,ambient=.28,diffuse=.8); A.append((a,v['g'],k))
ft=mesh('tub_front',.8).clip(normal=(0,1,0),origin=(0,150,0),invert=False); A.append((p.add_mesh(ft,color=J['tub_front']['color'],smooth_shading=True,split_sharp_edges=True,ambient=.28,diffuse=.8),'M','tf'))
ub=pv.Cylinder(center=(300+225,116,440),direction=(0,1,0),radius=22,height=50); A.append((p.add_mesh(ub,color='#D4502A'),'R','ub'))
p.camera_position=[(-250,-1500,900),(300,250,430),(0,0,1)]; p.camera.zoom(1.15); os.makedirs('/tmp/fr',exist_ok=True)
t0,t1=6.0,20.0; N=168
for i in range(N):
    q=int((t0+(t1-t0)*i/N)*1000); T=rig(D[q]); a=ph[q]/6; c,s=np.cos(a),np.sin(a)
    S=np.eye(4); S[0,0]=c;S[0,2]=s;S[2,0]=-s;S[2,2]=c; C=np.eye(4);C[:3,3]=(300,0,440);Ci=np.eye(4);Ci[:3,3]=(-300,0,-440); RR=T@C@S@Ci
    for ac,g,k in A:
        if g in 'RP' and g=='R': ac.user_matrix=RR
        elif g in 'MB': ac.user_matrix=T
    p.add_text(f'{rpm[q]:.0f} rpm',position=(20,840),font_size=18,name='t'); p.screenshot(f'/tmp/fr/{i:04d}.png')
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','12','-i','/tmp/fr/%04d.png','-pix_fmt','yuv420p','-crf','23',H0+'/img/spinup.mp4'],check=True)
