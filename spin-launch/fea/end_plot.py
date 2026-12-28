import sys; sys.path.insert(0,'/mnt/project-files/spin-launch/fea')
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.tri as T
from matplotlib import font_manager as fm
fm.fontManager.addfont('/usr/share/fonts/truetype/nanum/NanumGothic.ttf'); plt.rcParams.update({'font.family':'NanumGothic','axes.unicode_minus':False})
from end_turn2d import run
r,(X,E,s,cond)=run(8.)
f,a=plt.subplots(figsize=(11,5)); t=T.Triangulation(X[:,0],X[:,1],E[:,:3]); m=a.tripcolor(t,facecolors=s,cmap='turbo',vmin=0,vmax=300); a.set_xlim(2600,4010); a.set_aspect('equal')
a.set_xlabel('진행 방향 Y (mm)'); a.set_ylabel('Z (mm)'); f.colorbar(m,label='Ti 판 응력 (MPa)',shrink=.8); a.set_title('코일 끝 반원 돌림: 5.5 MN로 밀 때 앞뒤 판 응력, 최대 %d MPa'%r['plate']); f.tight_layout(); f.savefig('/mnt/project-files/spin-launch/fea/end_turn_vm.png',dpi=130)
