"""세탁기 W27 기준값 한 곳 (X 폭 0~686, Y 앞판 0 -> 뒤, Z 위; mm, kg, N). CAD·계산·동역학·FEA 가 모두 읽는다."""
import math
CAP_KR=25.0; W,H,D=686.0,990.0,795.0     # 본체 (문 돌출 34 따로)
RPM=1300.0; OM=RPM*2*math.pi/60
CX,CZ=343.0,530.0
R_DR,T_DR=287.0,0.7; Y_DF,Y_DB=100.0,640.0 # 드럼 안반지름, 벽, 앞·뒤 원판
Y_DE=Y_DB+26                              # 드럼 통 뒤 끝
R_DO=215.0                                # 드럼 앞 구멍
R_TB,T_TB=302.0,3.2; Y_TF,Y_TS,Y_TR=82.0,380.0,Y_DB+38
R_TO=212.0
CONE=40.0; Y_SEAL=(Y_DB+7,Y_DB+17.5)           # 드럼 뒤 원뿔 깊이: 앞 베어링을 드럼 쪽으로 당겨 간격 확보
BF=dict(name='6308-2RS',d=40,D=90,B=23,y0=Y_DB+18,C=41.0e3); BR=dict(name='6307-2RS',d=35,D=80,B=21,y0=Y_DB+92,C=33.5e3)
PUL_R,MP_R=152.5,13.5; RATIO=PUL_R/MP_R; Y_BELT=Y_DB+115
L_MOT=390.0; MOT=(CX+L_MOT*math.sin(math.radians(35)),CZ-L_MOT*math.cos(math.radians(35)))
K_SPR,N_SPR,F_DMP=7500.0,4,110.0          # 스프링 하나 N/m (4개), 댐퍼 하나 마찰 N (4개)
GAP_D,F_FREE=3.0,15.0                     # 빈 행정 댐퍼: ±3 mm 안에서는 15 N 만 (고속 때 바닥 힘을 줄임)
A_SP,Y_SP=40,(290.0,440.0); A_DM,Y_DM=(238,302),(230.0,520.0); DX_DM=130.0
R_LUG=R_TB+22; Z_HOOK=946.0; X_HOOK=315.0
V_DR=math.pi*(R_DR/100)**2*(Y_DB-Y_DF)/100
# 회전수별 허용 편심 (kg, 드럼 벽 자리) -> 넘으면 다시 풀기
OOB={1300:0.30,1000:0.50,600:0.80}
CWT_Y0,CWT_Y1,CWT_H=120.0,330.0,394.0       # 윗 추 앞·뒤, 축에서 위 끝
if __name__=='__main__': print('drum L',round(V_DR,1),'cuft',round(V_DR/28.317,2),'G',round(OM**2*R_DR/1000/9.81),'ratio',round(RATIO,2),'motor',MOT,'motor rpm',RPM*RATIO)
