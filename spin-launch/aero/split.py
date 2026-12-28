import csv,sys,numpy as np
S=np.pi*.16
def split(n):
    r=list(csv.DictReader(open(f'/home/user/w/aero/{n}/surface.csv')));g=lambda k:np.array([float(a[k]) for a in r]);x,y,cp,cf=g('x'),g('y'),g('Pressure_Coefficient'),g('Skin_Friction_Coefficient_x');o=np.argsort(x);x,y,cp,cf=x[o],y[o],cp[o],cf[o]
    dA=np.pi*np.diff(y**2); xm=(x[1:]+x[:-1])/2; pm=(cp[1:]+cp[:-1])/2; fr=2*np.pi*(y[1:]+y[:-1])/2*np.diff(x)*(cf[1:]+cf[:-1])/2
    c=lambda a,b:(xm>a)&(xm<b); return dict(nose=(pm*dA)[c(-1,.05)].sum()/S,cone=(pm*dA)[c(.05,2.75)].sum()/S,aft=(pm*dA)[c(2.75,99)].sum()/S,friction=fr.sum()/S,cp_cone_2p4=float(np.interp(2.4,x,cp)),q_cone=float(np.interp(1.5,x,g('Heat_Flux')[o])),q_cyl=float(np.interp(6,x,g('Heat_Flux')[o])),q0=float(g('Heat_Flux')[o][0]),yplus=float(np.median(g('Y_Plus'))))
if __name__=='__main__':
    for n in sys.argv[1:]: print(n,{k:round(v,5) for k,v in split(n).items()})
