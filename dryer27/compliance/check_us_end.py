"""미국 시험 (D2) 끝 함수율을 완전 건조 기준으로. 모의의 X 는 표준 상태 무게 (뼈마름 3.833 kg x 1.07 = 4.10) 기준. 쓰기: python3 -B check_us_end.py 0|1 [끝 % 완전 건조 기준]"""
import sys;sys.dont_write_bytecode=True
sys.path.insert(0,'/mnt/project-files/dryer27/perf')
import run3,run9b as b
e=float(sys.argv[2]) if len(sys.argv)>2 else 1.0
L=dict(tin_lim=60.,tin_tgt=59.);F=b.c(FpC=1.5,Q=340.,fanW=130.);X=(1+e/100)/1.07-1
r=run3.dry(**dict(b.U,Xend=X,sk=dict(b.S0 if sys.argv[1]=='0' else b.SB,**L),cfg=F))
m=float(r['moist'])/100
print('센서',['맞음','+1.5'][int(sys.argv[1])],'목표 %.1f %% (X %.4f)'%(e,X),{k:r[k] for k in('time_min','kWh','moist','max_Tc','max_in','trips')},'완전 건조 기준 끝 %.2f %%'%(((1+m)*1.07-1)*100),flush=True)
