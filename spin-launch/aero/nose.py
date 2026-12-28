import csv,sys,numpy as np
for n in sys.argv[1:]:
    r=list(csv.DictReader(open(f'/home/user/w/aero/{n}/surface.csv')));g=lambda k:np.array([float(a[k]) for a in r]);x=g('x');o=np.argsort(x);o=o[x[o]<.3]
    print(n,[(round(x[i],4),round(g('Pressure_Coefficient')[i],3)) for i in o[::3]])
