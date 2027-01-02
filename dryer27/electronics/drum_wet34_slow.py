import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(compile(open("drum_wet34_sim.py").read().replace("__file__","'/mnt/project-files/dryer27/electronics/x.py'"),"s","exec"))
def raw(i):
    d=json.load(open(H+f"run23_{i}.json")); return d["name"],[(float(e["t"]),float(e["Xm"])) for e in d["log"]]
n,X=load(0)
for k in(1.,1.2,1.3,1.4,1.5,1.7,2.): print("마르는 시각 x",k," / ".join("%+.1f"%((run([(t*k,x) for t,x in X],17.,2.65,1.65/.88,a,b)[0]*.97-.03-1)*100) for a,b in((15,.9),(25,.9),(40,1.1))))
