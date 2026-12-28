from s6_wide import *
L3=rail_poly(-1.3,S+1.3,D,[(-W1/2-B,S+W1/2+B)],TH)
def j3(z):
    SetNumThreads(1); d=.024; g0,g1=W1/2,S-W1/2
    r=[(XF0-D-TH,-1.3,XF0-D,S+1.3),(XF0-D,-W1/2-B,XF0-d,S+W1/2+B),(XF0-d,-W1/2-B,XF0,g0),(XF0-d,g1,XF0,S+W1/2+B)]
    return dict(z=z,**solve(r,1.87e6,z,h=.02,ho=2))
if __name__=='__main__':
    m=json.load(open('final_map.json')); t=lambda k,c,z:[d[c] for d in m if d['k']==k and abs(d['z']-z)<1e-6][0]
    o=[j3(z) for z in(0,.2,.45,.9,1.15,1.2,1.25)]
    for d in o:
        d['interp']={c:.4*t('T2',c,d['z'])+.6*t('L2',c,d['z']) for c in('Fx','Fz','M')}; print(d)
    json.dump(o,open('d24.json','w'),indent=1)
