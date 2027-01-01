"""드라이어를 14 앞으로 (벨트 20 이상), 액관 가로 구간은 비스듬히: 틈"""
from legs10 import *
sk=('capillary_cap','capillary_tube','drum_lifters_x3','filter_drier','pipe_liquid');dsh=S['drum_shell'][0]
dr=S['filter_drier'][0].translate(V(0,-14,0));liq=tube([(443,229.5,276),(460,229.5,276),(548,215.5,276),(560,215.5,286),(560,222,296),(560,233,296)],5)
A=tube([(560,328,296),(560,333,296),(560,343,286),(541,306,262),(541,306,92)],2);B=tube([(485,302,48),(485,302,240),(468,246,246),(458,216,262),(449,205,270),(442,198,270),(442,198,258)],14)
for n,b in(('드라이어',dr),('액관',liq),('입구 다리',A)): print(n,near(b,22,sk),'드럼',round(b.distance(dsh),1))
print('벨트',round(A.distance(S['drum_belt'][0]),1),'액관~증발기 다리 폼',round(liq.distance(B),1),'드라이어~입구 다리 세로',round(dr.distance(tube([(541,306,262),(541,306,92)],2)),1),'액관~압축기',round(liq.distance(S['compressor_R290'][0]),1))
