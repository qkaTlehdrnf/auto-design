from s5_final_map import *
if __name__=='__main__':
    q=[(k,z,0.,0.,.025,3) for k in 'TL' for z in(-.8,-.7,-.6,-.5)]+[('A',z,0,0,.025,3) for z in(-.3,0,.3,.6,.9,1.2)]
    with Pool(2) as p: r=p.map(j,q)
    o=json.load(open('final_map.json'));json.dump(o+r,open('final_map.json','w'))
    for d in r: print(d['k'],d['z'],round(d['Fx'],3),round(d['Fz'],3),round(d['M'],3))
