"""세탁기 W10 기준값 한 곳 (X 폭 0~600, Y 앞 0 -> 뒤, Z 위; mm, kg, N). CAD·계산·동역학·FEA 가 모두 이 파일을 읽는다."""
import math
CAP=10.0; W,H,D=600.0,850.0,600.0        # 본체 (문 돌출 따로)
RPM=1400.0; OM=RPM*2*math.pi/60
CX,CZ=300.0,440.0                        # 드럼 축
R_DR,T_DR=247.0,0.6; Y_DF,Y_DB=96.0,451.0 # 드럼 안반지름, 벽, 앞, 뒤 원판
Y_DE=473.0                               # 드럼 통 뒤 끝 (스파이더 나사 자리)
R_DO=175.0                               # 드럼 앞 구멍
R_TB,T_TB=262.0,3.0; Y_TF,Y_TS,Y_TR=82.0,280.0,479.0   # 수조 안반지름, 살, 앞벽 바깥, 갈림면, 뒷벽 안(둘레)
R_TO=172.0
BF=dict(name='6306-2RS',d=30,D=72,B=19,y0=474.0,C=29.6e3); BR=dict(name='6306-2RS',d=30,D=72,B=19,y0=531.0,C=29.6e3)
Y_SEAL=(464.0,473.5)
PUL_R,MP_R,RATIO=141.75,13.5,10.5; Y_BELT=561.0
MOT=(CX+335*math.sin(math.radians(35)),CZ-335*math.cos(math.radians(35)))
K_SPR,F_DMP=8000.0,90.0                   # 스프링 하나 N/m, 댐퍼 하나 마찰 N
V_DR=math.pi*(R_DR/100)**2*(Y_DB-Y_DF)/100
OOB={'1400 앞쪽':0.20,'1400 가운데·뒤':0.35,'공진 지나가기 (100 rpm 에서 판정)':0.40}        # 회전수별 허용 편심 (kg, 드럼 벽) -> 넘으면 다시 풀기
Y_SP=262.0; Y_DM=(150.0,400.0); GAP_D,F_LOW=0.003,8.0   # 스프링·댐퍼 자리, 댐퍼 헐거운 구간 ±m 과 그때 마찰 N
if __name__=='__main__': print('drum L',round(V_DR,1),'cuft',round(V_DR/28.317,2),'L/kg',round(V_DR/CAP,2),'G',round(OM**2*R_DR/1000/9.81),'motor',MOT)
