exec(open('lock.py').read().split("O={}")[0])
import numpy as np
for nm,s,y0,y1 in(('고리',C,512,515),('기둥 앞벽',P,515,518.2)):
    print(nm)
    for z in range(168,40,-6):
        print('%4d '%z+''.join('#' if s.intersect(cyl(x,z,.7,y0+.5,y1-.5)).Volume()>.5 else '.' for x in range(484,600,3)))
