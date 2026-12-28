import sys,json,time,motor_fem as f
from multiprocessing import Pool
C=dict(type='ipm',Ro=.047,Rb=.0251,Rr=.0245,Rsh=.007,yoke=.0065,tw=.0090,tip=.0018,so=.0028,mr=.0185,mw=.0195,mt=.0022,bar=.0015,Br=1.15,rhom=7500,L=.040)
D=dict(type='spm',Ro=.045,Rb=.0256,Rr=.025,Rsh=.005,yoke=.0055,tw=.0075,tip=.0018,so=.0028,mt=.007,Br=.40,rhom=4900,L=.040)
J={'comp_L35':(dict(C,L=.035),1.0,2700,45),'comp_L40':(C,1.0,2700,45),'comp_L45':(dict(C,L=.045),1.0,2700,45),'comp_L40_max':(C,1.5,3378,45),
   'drum_L35':(dict(D,L=.035),.70,1400,90),'drum_L45':(dict(D,L=.045),.70,1400,90),'drum_Al_L65':(dict(D,L=.065),.70,1400,90,'Al'),'drum_Al_L60':(dict(D,L=.060),.70,1400,90,'Al'),'comp_fine':(C,1.0,2700,45,'Cu',2.),'fan_L18':(dict(D,L=.018),.27,2655,55),'fan_L22':(dict(D,L=.022),.27,2655,55)}
if __name__=='__main__':
    k=sys.argv[1:]; R={}
    with Pool(4) as p:
        for n in k:
            M,T,rpm,Ke,*w=J[n]; r=f.evaluate(M,T,rpm,p,npos=4,Ke=Ke,wire=w[0] if w else 'Cu',fine=w[1] if len(w)>1 else 1.); R[n]={a:float(b) for a,b in r.items()}; json.dump(R[n],open(f'out/motor_{n}.json','w'),indent=0)
            print(n,{a:round(R[n][a],3) for a in('eff','Pcu','Pfe','ripple','J','N','Irms','Rll','wire','mfe','mcu','mmag','mrot','Bst')})
