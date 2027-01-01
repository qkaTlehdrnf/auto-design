exec(open('/root/mfg/check/d2_1228/lock.py').read().split("print('물통")[0])
for n in('drive_bracket','drum_motor','drum_motor_pulley','idler_pulley','idler_arm','drum_motor_cradle'): print(n,bb(L(n)),round(L(n).Volume()*7.85e-6,3))
for f in sorted(L('drive_bracket').Faces(),key=lambda f:-f.Area())[:14]: b=f.BoundingBox(); print(f.geomType(),round(f.Area()),[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
