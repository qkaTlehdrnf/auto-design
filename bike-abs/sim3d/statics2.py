import mujoco, numpy as np
from mech3d import build_xml
def settle(m,T,steps=15000):
    w=m.joint('wheel').id; f=m.joint('fw_rel').id; l=m.joint('fw_lift').id
    d=mujoco.MjData(m); m.dof_frictionloss[m.jnt_dofadr[w]]=100
    for i in range(steps):
        d.qfrc_applied[m.jnt_dofadr[f]]=T; mujoco.mj_step(m,d)
    return d.qpos[m.jnt_qposadr[l]]*1e3
for F in (3.6,5.0,6.0,7.0):
    m=mujoco.MjModel.from_xml_string(build_xml(F_ax=F))
    base=settle(m,0.0)
    br=None
    for Tn in range(5,60,1):
        if settle(m,-Tn*1e-3)-base>0.02: br=Tn; break
    print(f"F_ax={F} N  baseline lift {base:.3f} mm  breakaway ~{br} N*mm")
