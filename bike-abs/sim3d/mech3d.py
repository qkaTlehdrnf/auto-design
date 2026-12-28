"""3D 다물체 검증: CAD 형상(램프 톱니 메시)과 질량 특성을 MuJoCo에 넣고, 바퀴-차체 모델과 연결해 감지기 동작을 검증."""
import json, math, sys, os
import numpy as np
import mujoco

HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, 'props.json')))
mm = 1e-3

def build_xml(F_ax=5.4, mu_ramp=0.1, k_ax=2000.0, sear_pre=0.018, pin_gap=0.3, dt=2e-5,
              latch='v1'):
    # latch='v2': 2026-12-06 재설계 래치 (1단 피벗 (19, 68.5), 레버 바닥 66.5, 핀 끝 틈 0.1). 'v1' = 이전 형상
    sz, s_x1, s_hh, pin_top = (47.5, 33.5, 1.5, 45.9) if latch == 'v1' else (68.5, 36.5, 2.0, 66.4)
    s_x0 = 16.0 if latch == 'v1' else 19.0
    fw = P['flywheel_group']; sh = P['rotating_shaft_group']
    ref_ax = -F_ax / k_ax
    k_sear = 0.5
    ref_sear = -sear_pre / k_sear
    meshes = ''.join(f'<mesh name="{n}_{k}" file="{HERE}/model/{n}_{k}.stl" scale="{mm} {mm} {mm}"/>'
                     for n in ('drive_slope', 'drive_stop', 'follow') for k in range(3))
    drive_geoms = ''.join(f'<geom type="mesh" mesh="drive_slope_{k}" contype="1" conaffinity="0" friction="{mu_ramp} 0.005 0.0001" rgba="1 .55 .15 1"/>'
                          f'<geom type="mesh" mesh="drive_stop_{k}" contype="1" conaffinity="0" friction="{mu_ramp} 0.005 0.0001" rgba="1 .4 .1 1"/>' for k in range(3))
    follow_geoms = ''.join(f'<geom type="mesh" mesh="follow_{k}" contype="0" conaffinity="1" friction="{mu_ramp} 0.005 0.0001" rgba=".9 .6 .2 1"/>' for k in range(3))
    pin_z0 = (28.0 + pin_gap) * mm
    return f"""
<mujoco model="bike_abs_detector">
  <compiler angle="radian" autolimits="true"/>
  <option timestep="{dt}" gravity="0 0 0" integrator="implicitfast" cone="elliptic" impratio="5"><flag filterparent="disable"/></option>
  <default><geom solref="0.0001 1" solimp="0.95 0.99 0.00001" margin="0.00002"/><joint solreflimit="0.0002 1" solimplimit="0.95 0.99 0.00001"/></default>
  <asset>{meshes}</asset>
  <worldbody>
    <body name="wheel" pos="0 0 0">
      <joint name="wheel" type="hinge" axis="0 0 1" damping="0.0005"/>
      <inertial pos="0 0 0" mass="1.25" diaginertia="0.07 0.07 {0.12 + P['drive_ring_alu']['Izz']}"/>
      <geom type="cylinder" size="0.08 0.0009" contype="0" conaffinity="0" rgba=".6 .6 .6 1"/>
    </body>
    <body name="shaft" pos="0.110 0 0">
      <joint name="shaft" type="hinge" axis="0 0 1" damping="1e-7"/>
      <inertial pos="0 0 {sh['com'][2]*mm}" mass="{sh['mass']}" diaginertia="{sh['Izz']} {sh['Izz']} {sh['Izz']}"/>
      {drive_geoms}
      <body name="flywheel" pos="0 0 0">
        <joint name="fw_rel" type="hinge" axis="0 0 1" damping="1e-7"/>
        <joint name="fw_lift" type="slide" axis="0 0 1" stiffness="{k_ax}" springref="{ref_ax}" range="-0.0005 0.0025" damping="0.01"/>
        <inertial pos="0 0 {fw['com'][2]*mm}" mass="{fw['mass']}" diaginertia="{fw['Izz']*0.55} {fw['Izz']*0.55} {fw['Izz']}"/>
        {follow_geoms}
        <geom name="fw_top" type="cylinder" size="0.030 0.005" pos="0 0 0.023" contype="0" conaffinity="8" friction="0.05 0.005 0.0001" rgba=".27 .51 .71 1"/>
      </body>
    </body>
    <body name="pin" pos="0.138 0 0">
      <joint name="pin" type="slide" axis="0 0 1" range="0 0.004" stiffness="200" springref="-0.001" damping="0.02"/>
      <inertial pos="0 0 0.037" mass="{P['trigger_pin']['mass'] * (1.0 if latch == 'v1' else 2.15)}" diaginertia="1e-8 1e-8 1e-9"/>
      <geom name="pin" type="capsule" fromto="0 0 {pin_z0 + 0.0015} 0 0 {pin_top*mm - 0.0015}" size="0.0015" contype="8" conaffinity="0" friction="0.05 0.005 0.0001" rgba=".85 .2 .2 1"/>
    </body>
    <body name="sear1" pos="{0.110 + 0.019} 0 {sz*mm}">
      <joint name="sear1" type="hinge" axis="0 -1 0" range="0 0.3" stiffness="{k_sear}" springref="{ref_sear}" damping="0.00002"/>
      <inertial pos="{(25.77-19)*mm} 0 0" mass="{P['sear1']['mass']}" diaginertia="1e-9 4e-8 4e-8"/>
      <geom name="sear1" type="box" pos="{(s_x0+s_x1)/2*mm - 0.019} 0 0" size="{(s_x1-s_x0)/2*mm} 0.002 {s_hh*mm}" contype="0" conaffinity="8" friction="0.1 0.005 0.0001" rgba=".85 .2 .2 1"/>
    </body>
  </worldbody>
  <equality><joint joint1="shaft" joint2="wheel" polycoef="0 -10 0 0 0" solref="0.0002 1"/></equality>
</mujoco>"""

# ---------- 차체/타이어 (1D 해석과 동일) ----------
g = 9.81; M = 85.0; L = 1.05; Lr = 0.42; h = 1.0; R = 0.34
SURF = {"dry": 0.90, "wet": 0.60, "gravel": 0.40, "ice": 0.15}
def mu_t(s, D):
    B, C, E = 10.0, 1.9, 0.97; x = B * s
    return D * math.sin(C * math.atan(x - E * (x - math.atan(x))))

def run(surface='wet', v0_kmh=25.0, Tmax=250.0, grab=0.15, t_end=3.0, knee=0.03, tau_app=0.25, tau_rel=0.003,
        stroke=4e-3, liftoff=3e-3, trip_angle=0.025, record_every=50, airborne=None, stationary=False, abs_on=True, wheel_pos='front', Tfront=0.0, **xml_kw):
    m = mujoco.MjModel.from_xml_string(build_xml(**xml_kw)); d = mujoco.MjData(m)
    jid = {n: m.joint(n).id for n in ('wheel', 'shaft', 'fw_rel', 'fw_lift', 'pin', 'sear1')}
    dof = {n: m.jnt_dofadr[j] for n, j in jid.items()}
    qa = {n: m.jnt_qposadr[j] for n, j in jid.items()}
    D = SURF[surface]
    v = 0.0 if stationary else v0_kmh / 3.6
    w0 = v / R
    # 정착: 브레이크로 바퀴를 잠시 묶어 플라이휠을 램프에 앉힌 뒤 기준 높이를 기록하고 회전 시작
    m.dof_frictionloss[dof['wheel']] = 100
    for _ in range(5000): mujoco.mj_step(m, d)
    d.qvel[:] = 0
    for _ in range(2000): mujoco.mj_step(m, d)
    base_lift = float(d.qpos[qa['fw_lift']])
    d.time = 0.0
    d.qvel[dof['wheel']] = w0; d.qvel[dof['shaft']] = -10 * w0
    d.qvel[dof['fw_rel']] = 0.0
    mujoco.mj_forward(m, d)
    # 정착: 회전 없이 스프링이 플라이휠을 램프에 앉히도록
    x_a = 0.0; latched = True; recovering = False
    trips = 0; t_lock_onset = None; delays = []; cur_lock = 0; max_lock = 0
    rec = []; dt = m.opt.timestep; n = 0; x = 0.0
    max_lift = 0; max_pin_force = 0; flip = False
    while d.time < t_end and (v > 0.05 or stationary):
        t = d.time
        Tcmd = Tmax * min(1.0, t / grab)
        w = d.qvel[dof['wheel']]
        # 타이어
        Ff = 0.0
        if v > 0.05:
            slip = max(0.0, min(1.0, (v - w * R) / max(v, 0.1)))
            mt = mu_t(slip, D)
            if wheel_pos == 'front':
                den = 1 - mt * h / L
                Nw = M * g * Lr / L / den if den > 0 else M * g
                Nw = min(Nw, M * g)
            else:
                # 뒷바퀴: 앞브레이크(잠기지 않는 정상 제동)가 함께 걸리면 뒷바퀴 하중이 더 빠진다
                Lf_ = L - Lr
                Ff = 0.0
                for _ in range(3):
                    Nw = (M * g * Lf_ / L - (mt * Nw if _ else 0.0) * h / L - Ff * h / L) if _ else M * g * Lf_ / L
                    Nw = max(Nw, 0.0)
                    Ff = min(Tfront * min(1.0, t / grab) / R, D * (M * g - Nw))
                Nw = max(0.0, (M * g * Lf_ / L - Ff * h / L) / (1 + mt * h / L))
            if airborne and airborne[0] <= t < airborne[1]:
                Nw = 0.0
            Fx = mt * Nw
        else:
            slip = 0.0; Fx = 0.0
        d.qfrc_applied[dof['wheel']] = Fx * R
        # 래치 / 앵커 / 브레이크
        sear = d.qpos[qa['sear1']]; lift = d.qpos[qa['fw_lift']] - base_lift
        if abs_on:
            if latched and sear > trip_angle:
                latched = False; trips += 1
                if t_lock_onset is not None: delays.append(t - t_lock_onset)
            if not latched:
                x_a += (stroke - x_a) * dt / tau_rel
                if sear < 0.005 and lift < 5e-5:
                    latched = True; recovering = True; x_a = min(x_a, liftoff * (1 - knee))
            elif recovering:
                x_a += (0.0 - x_a) * dt / tau_app
                if x_a < 1e-5: recovering = False
        Tb = Tcmd * max(0.0, min(1.0, 1 - x_a / liftoff))
        m.dof_frictionloss[dof['wheel']] = Tb
        # 잠김 시작 시점(타이어 슬립 30% 초과) 기록
        if slip > 0.3 and t_lock_onset is None: t_lock_onset = t
        if slip < 0.1: t_lock_onset = None
        if slip > 0.8:
            cur_lock += dt; max_lock = max(max_lock, cur_lock)
        else:
            cur_lock = 0
        mujoco.mj_step(m, d)
        v = max(0.0, v - (Fx + Ff) / M * dt); x += v * dt
        max_lift = max(max_lift, lift)
        if n % record_every == 0:
            rec.append(dict(t=round(t, 5), v=v * 3.6, wheel=w * R * 3.6, fw_rel=float(d.qpos[qa['fw_rel']]),
                            lift_mm=float(lift * 1e3), pin_mm=float(d.qpos[qa['pin']] * 1e3), sear=float(sear),
                            Tb=Tb, latched=latched, slip=slip, wheel_ang=float(d.qpos[qa['wheel']]),
                            shaft_ang=float(d.qpos[qa['shaft']]), xa_mm=x_a * 1e3))
        n += 1
    return dict(surface=surface, dist=round(x, 2), time=round(d.time, 3), trips=trips, max_lock=round(max_lock, 3),
                max_lift_mm=round(max_lift * 1e3, 3), delays_ms=[round(q * 1e3, 1) for q in delays[:10]], rec=rec)

if __name__ == '__main__':
    r = run('wet', t_end=0.6)
    print({k: v for k, v in r.items() if k != 'rec'})
    for q in r['rec'][::40][:40]: print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in q.items()})
