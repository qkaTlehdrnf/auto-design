"""비점성 3D 반모델(받음각)로 수직력과 압력중심: python euler3d.py 이름 배율 AOA [D L]"""
import sys,os,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'/mnt/project-files/spin-launch/flight')
from mesh import write3d
from ascent import atm
SU2='/home/user/w/aero/su2/bin/SU2_CFD'
name,k,aoa=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); fl=(float(sys.argv[4]),float(sys.argv[5])) if len(sys.argv)>5 else None
h,v=(600.,2100.) if not os.environ.get('IGN') else (17700.,1835.); rho,a=atm(h); T=a*a/1.4/287.058
d=f'/home/user/w/aero/{name}'; os.makedirs(d,exist_ok=True); os.chdir(d)
print(name,write3d('m.su2',int(90*k),int(40*k),int(16*k),fl),flush=True)
def cfg(first,it): return f"""SOLVER= EULER
MATH_PROBLEM= DIRECT
RESTART_SOL= {'NO' if first else 'YES'}
MACH_NUMBER= {v/a}
AOA= {aoa}
FREESTREAM_PRESSURE= {rho*287.058*T}
FREESTREAM_TEMPERATURE= {T}
REF_AREA= 0.5026548
REF_LENGTH= 0.8
REF_ORIGIN_MOMENT_X= 0
REF_ORIGIN_MOMENT_Y= 0
REF_ORIGIN_MOMENT_Z= 0
MARKER_EULER= ( body )
MARKER_SYM= ( sym )
MARKER_FAR= ( far )
MARKER_OUTLET= ( out, {rho*287.058*T} )
MARKER_PLOTTING= ( body )
MARKER_MONITORING= ( body )
NUM_METHOD_GRAD= GREEN_GAUSS
CONV_NUM_METHOD_FLOW= ROE
ENTROPY_FIX_COEFF= 0.2
MUSCL_FLOW= {'NO' if first else 'YES'}
SLOPE_LIMITER_FLOW= VENKATAKRISHNAN_WANG
VENKAT_LIMITER_COEFF= 0.05
TIME_DISCRE_FLOW= EULER_IMPLICIT
CFL_NUMBER= 2
CFL_ADAPT= YES
CFL_ADAPT_PARAM= ( 0.5, 1.05, 1, {40 if first else 12}, 1e-3, 0)
LINEAR_SOLVER= FGMRES
LINEAR_SOLVER_PREC= ILU
LINEAR_SOLVER_ERROR= 1E-2
LINEAR_SOLVER_ITER= 4
ITER= {it}
CONV_FIELD= RMS_DENSITY
CONV_RESIDUAL_MINVAL= -9
MESH_FILENAME= m.su2
SOLUTION_FILENAME= restart.dat
RESTART_FILENAME= restart.dat
SCREEN_WRT_FREQ_INNER= 50
SCREEN_OUTPUT= (INNER_ITER, WALL_TIME, RMS_DENSITY, DRAG, LIFT, MOMENT_Y, AVG_CFL)
HISTORY_OUTPUT= (ITER, RMS_RES, AERO_COEFF)
OUTPUT_FILES= (RESTART, SURFACE_CSV)
OUTPUT_WRT_FREQ= 100000
"""
for i,(f,it) in enumerate([(True,250),(False,int(os.environ.get('N2',700)))]):
    if i==0 and os.environ.get('SKIP1'): continue   # 있는 1차 해에서 이어감
    open(f'c{i}.cfg','w').write(cfg(f,it)); r=subprocess.run([SU2,'-t','1',f'c{i}.cfg'],capture_output=True,text=True); open(f'log{i}.txt','w').write(r.stdout+r.stderr)
