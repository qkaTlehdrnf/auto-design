"""위성 공통 치수와 가정 (단위 m, kg, W, K). 몸체축: X=태양 쪽(궤도면 법선), Y=진행 방향 축, Z=지구-천정 축"""
import numpy as np
SB=5.670374e-8; S0=1361.0; MU=3.986004e14; RE=6378.137e3; J2=1.08263e-3
ALT=600e3
# 태양전지 날개 4장: 두루마리 전개, x=0 평면
WG_W=5.0; WG_L=24.0; WG_Y0=0.25; WG_Z0=1.6
A_ARR=4*WG_W*WG_L
ETA_CELL=0.307; PACK=0.90; TC=-0.0023; DEG5=0.88; ALPHA_CELL=0.90; EPS_F=0.85; EPS_B=0.85
F_MISC=0.95           # 배선, 불일치, 커버글라스
ETA_CONV=0.965        # 160V -> 54V 변환과 분배
# 방열판 날개 2장: z=0 평면, 양면 방사, x -7..-1
RD_X0=-7.0; RD_X1=-1.0; RD_Y0=1.6; RD_L=18.0
A_RAD=2*(RD_X1-RD_X0)*RD_L
EPS_R=0.90; ALPHA_R=0.18  # AZ-93 비행값 0.16 + 오염 여유
# 몸통 상자
BUS=2.4; BUS_X0=-7.6; BUS_X1=-0.3
# 연산부: GB300 NVL72급
P_TDP=132e3; P_PEAK=155e3; P_HIB=12e3; P_BUS=3.0e3; P_PUMP=1.5e3
T_IN_MAX=45.0         # 랙 입구 냉각수 한계 (C)
