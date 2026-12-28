"""SU2 8.1 축대칭 RANS(SA) 실행기: python cfd.py 이름 조건 격자배율 [치마지름 치마길이]"""
import sys,os,subprocess,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,'/mnt/project-files/spin-launch/flight')
from mesh import write2d
from ascent import atm
SU2=os.environ.get('SU2','/home/user/w/aero/su2/bin/SU2_CFD')
NB=bool(os.environ.get('NOBASE'))
CASE=dict(exit=(600.,2100.,1.0e-6,600.),ign=(17700.,1835.,4e-6,700.))
def cfg(M,p,T,Tw,mesh,re,first,it,restart,cfl):
    iso=f"( body, {Tw} )" if NB else f"( body, {Tw}, base, {Tw} )"; bb="( body )" if NB else "( body, base )"
    fl_="ROE\nENTROPY_FIX_COEFF= 0.2" if NB else "AUSM"   # 바닥(진공 가까움)은 AUSM만 버팀, 앞끝은 Roe가 깨끗함
    return f"""SOLVER= RANS
KIND_TURB_MODEL= SA
MATH_PROBLEM= DIRECT
AXISYMMETRIC= YES
RESTART_SOL= {'YES' if restart else 'NO'}
MACH_NUMBER= {M}
AOA= 0
FREESTREAM_PRESSURE= {p}
FREESTREAM_TEMPERATURE= {T}
INIT_OPTION= TD_CONDITIONS
FREESTREAM_OPTION= TEMPERATURE_FS
REYNOLDS_NUMBER= {re}
REYNOLDS_LENGTH= 10
REF_DIMENSIONALIZATION= DIMENSIONAL
FLUID_MODEL= STANDARD_AIR
VISCOSITY_MODEL= SUTHERLAND
CONDUCTIVITY_MODEL= CONSTANT_PRANDTL
REF_AREA= 0.5026548
REF_LENGTH= 0.8
MARKER_ISOTHERMAL= {iso}
MARKER_SYM= ( axis )
MARKER_FAR= ( far )
MARKER_OUTLET= ( out, {p} )
MARKER_PLOTTING= {bb}
MARKER_MONITORING= {bb}
NUM_METHOD_GRAD= GREEN_GAUSS
CONV_NUM_METHOD_FLOW= {fl_}
MUSCL_FLOW= {'NO' if first else 'YES'}
SLOPE_LIMITER_FLOW= VENKATAKRISHNAN_WANG
VENKAT_LIMITER_COEFF= 0.05
CONV_NUM_METHOD_TURB= SCALAR_UPWIND
MUSCL_TURB= NO
TIME_DISCRE_FLOW= EULER_IMPLICIT
TIME_DISCRE_TURB= EULER_IMPLICIT
CFL_NUMBER= {cfl}
CFL_ADAPT= YES
CFL_ADAPT_PARAM= ( 0.5, 1.05, 0.5, {25 if first else 10}, 1e-3, 0)
LINEAR_SOLVER= FGMRES
LINEAR_SOLVER_PREC= ILU
LINEAR_SOLVER_ERROR= 1E-3
LINEAR_SOLVER_ITER= 6
ITER= {it}
CONV_FIELD= DRAG
CONV_CAUCHY_ELEMS= 300
CONV_CAUCHY_EPS= 3E-6
CONV_STARTITER= 800
MESH_FILENAME= {mesh}
SOLUTION_FILENAME= restart.dat
RESTART_FILENAME= restart.dat
SCREEN_WRT_FREQ_INNER= 100
SCREEN_OUTPUT= (INNER_ITER, WALL_TIME, RMS_DENSITY, RMS_NU_TILDE, DRAG, AVG_CFL)
HISTORY_OUTPUT= (ITER, RMS_RES, AERO_COEFF, AERO_COEFF_SURF)
OUTPUT_FILES= (RESTART, PARAVIEW, SURFACE_CSV)
OUTPUT_WRT_FREQ= 100000
VOLUME_OUTPUT= (COORDINATES, SOLUTION, PRIMITIVE)
"""
if __name__=='__main__':
    name,c,k=sys.argv[1],sys.argv[2],float(sys.argv[3]); fl=(float(sys.argv[4]),float(sys.argv[5])) if len(sys.argv)>5 else None
    h,v,y1,Tw=CASE[c]; rho,a=atm(h); T=a*a/1.4/287.058; p=rho*287.058*T; mu=1.716e-5*(T/273.15)**1.5*(273.15+110.4)/(T+110.4); Re=rho*v*10/mu
    d=f'/home/user/w/aero/{name}'; os.makedirs(d,exist_ok=True); os.chdir(d)
    n=write2d('m.su2',int(200*k),int(76*k),y1/k,int(64*k),int(56*k),fl,wake=not NB); print(name,'cells',n,'M',v/a,'Re',Re,flush=True)
    for i,(first,it,cfl) in enumerate([(True,int(os.environ.get('N1',1500)),1.),(False,int(os.environ.get('N2',6000)),3.)]):
        open(f'c{i}.cfg','w').write(cfg(v/a,p,T,Tw,'m.su2',Re,first,it,i>0,cfl))
        r=subprocess.run([SU2,'-t','1',f'c{i}.cfg'],capture_output=True,text=True); open(f'log{i}.txt','w').write(r.stdout+r.stderr); print(r.stdout[-900:],flush=True)
