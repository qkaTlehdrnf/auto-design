from mag3d import *
import json
r=[]
with TaskManager():
    for th,zh in((.4,.8),(.5,.8),(.6,.8),(.4,1.),(.5,1.),(.6,1.0)):
        for I in(1.7e6,1.9e6):
            d=solve2d(I,.05,th=th,zh=zh);r.append(dict(th=th,zh=zh,I=I,F=d['F'],it=d['it']));print(r[-1],flush=True)
    for g in (.045,.06): r.append(dict(th=.4,zh=.8,I=1.9e6,gap=g,F=solve2d(1.9e6,g)['F'])); print(r[-1])
json.dump(r,open('sweep2d.json','w'),indent=1)
