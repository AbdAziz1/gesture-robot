import math
import numpy as np
MM = 0.001
RAD = math.pi / 180.0
A0, A2, A3 = (114.0, 120.0, 100.0)
GRIPPER_OFFSET = 100.0
LIMITS = [[-135.0, 135.0], [0.0, 180.0], [-110.0, 110.0]]
HOME = [0.0, 0.0, 0.0]
GEAR = 180.0 / math.pi
T = 0.35
CUBE = 0.015
GRIP_OPEN, GRIP_CLOSE = (0.0, 0.028)
TABLE_HX, TABLE_HY = (0.378, 0.315)
CUBE_START = (0.2, 0.0)
BIN_POS = (0.15, 0.17)
BIN_HALF = (0.065, 0.05)
BIN_WALL, BIN_H, BIN_FLOOR = (0.006, 0.04, 0.004)
START_TCP = (0.21, 0.0, T + 0.1)
DARK, GREEN, METAL = ((56, 71, 66), (105, 159, 126), (189, 202, 187))
BLUE_BIN = (0.1, 0.35, 0.95)
RED_CUBE = (0.9, 0.1, 0.1)
JNAMES = ('J1_base', 'J2_shoulder', 'J3_elbow')

def frustum(h, r1, r2, sides):
    v = [[0, 0, 0], [0, 0, h]]
    for rr, zz in ((r1, 0), (r2, h)):
        for i in range(sides):
            a = 2 * math.pi * i / sides
            v.append([rr * math.cos(a), rr * math.sin(a), zz])
    f = []
    for i in range(sides):
        j = (i + 1) % sides
        A, A2_, B, B2 = (2 + i, 2 + j, 2 + sides + i, 2 + sides + j)
        f += [[A, A2_, B2], [A, B2, B], [0, A2_, A], [1, B, B2]]
    return (np.array(v), np.array(f))

def _f(vals):
    return ' '.join((f'{v:.6g}' for v in np.asarray(vals).ravel()))

def _rgb(c):
    return f'{c[0] / 255:.3f} {c[1] / 255:.3f} {c[2] / 255:.3f} 1'

def build_xml():
    meshes = {}

    def fr(h, r1, r2, sides, mat, pos, along='z'):
        key = (h * MM, r1 * MM, r2 * MM, sides)
        name = meshes.setdefault(key, f'cone{len(meshes)}')
        eul = f' euler="0 {math.pi / 2:.8f} 0"' if along == 'x' else ''
        return f'<geom type="mesh" mesh="{name}" material="{mat}" pos="{_f(np.array(pos) * MM)}"{eul}/>'

    def housing(r):
        s = f'<geom type="cylinder" fromto="0 {-17 * MM:.6g} 0 0 {17 * MM:.6g} 0" size="{r * MM:.6g}" material="dark"/>\n'
        for sd in (-1, 1):
            s += f'          <geom type="cylinder" fromto="0 {sd * 17 * MM:.6g} 0 0 {sd * 19 * MM:.6g} 0" size="{r * 0.65 * MM:.6g}" material="green"/>\n'
        return s
    off = GRIPPER_OFFSET * MM
    body = max(14.0, min(46.0, GRIPPER_OFFSET)) * MM
    tool = ''
    if off > body:
        tool += f'<geom type="cylinder" fromto="{-off:.5f} 0 0 {-body:.5f} 0 0" size="{6 * MM:.4f}" material="metal"/>\n'
    tool += f'              <geom type="box" pos="{-body * 0.715:.5f} 0 0" size="{body * 0.285:.5f} {8 * MM:.4f} {6 * MM:.4f}" material="green"/>\n'
    tool += f'              <geom type="box" pos="{-body * 0.355:.5f} 0 0" size="{body * 0.075:.5f} {11 * MM:.4f} {5 * MM:.4f}" material="dark"/>\n'
    fingers = ''
    fl = body * 0.28
    for nm, sd in (('fingerL', 1), ('fingerR', -1)):
        jn = 'fL' if sd > 0 else 'fR'
        fingers += f'\n              <body name="{nm}" pos="0 {sd * 0.032} 0" gravcomp="1">\n                <inertial pos="0 0 0" mass="0.01" diaginertia="1e-6 1e-6 1e-6"/>\n                <joint name="{jn}" type="slide" axis="0 {-sd} 0" range="0 0.014" damping="2"/>\n                <geom name="pad_{jn}" type="box" pos="{-fl / 2 + 0.002:.5f} 0 0" size="{fl / 2 + 0.002:.5f} 0.006 0.010" material="metal" contype="1" conaffinity="1" friction="2.0 0.05 0.002"/>\n                <geom type="box" pos="{-fl * 0.3:.5f} {-sd * 0.0045} 0" size="{fl * 0.3 + 0.002:.5f} 0.0015 0.010" material="dark"/>\n              </body>'
    I = '<inertial pos="0 0 0" mass="0.2" diaginertia="1e-3 1e-3 1e-3"/>'
    lo = [[math.radians(a), math.radians(b)] for a, b in LIMITS]
    arm = f'''\n    <body name="base" pos="0 0 {T}">\n      <inertial pos="0 0 0" mass="1" diaginertia="1e-2 1e-2 1e-2"/>\n      {fr(13, 32, 32, 24, 'dark', [0, 0, 0])}\n      {fr(33, 28, 25, 24, 'green', [0, 0, 13])}\n      {fr(7, 26, 26, 24, 'dark', [0, 0, 46])}\n      <body name="link1" gravcomp="1">\n        {I}\n        <joint name="J1_base" type="hinge" axis="0 0 1" range="{lo[0][0]:.5f} {lo[0][1]:.5f}"/>\n        {fr(A0 - 53, 21, 14, 24, 'metal', [0, 0, 53])}\n        <body name="link2" pos="0 0 {A0 * MM:.6g}" gravcomp="1">\n          {I}\n          <joint name="J2_shoulder" type="hinge" axis="0 -1 0" range="{lo[1][0]:.5f} {lo[1][1]:.5f}"/>\n          {housing(17)}          {fr(A2, 15, 12, 8, 'green', [0, 0, 0], 'x')}\n          <body name="link3" pos="{A2 * MM:.6g} 0 0" gravcomp="1">\n            {I}\n            <joint name="J3_elbow" type="hinge" axis="0 -1 0" range="{lo[2][0]:.5f} {lo[2][1]:.5f}"/>\n          {housing(14)}          {fr(A3, 12, 6, 8, 'metal', [0, 0, 0], 'x')}\n            <body name="tool" pos="{A3 * MM:.6g} 0 0" gravcomp="1">\n              <inertial pos="0 0 0" mass="0.02" diaginertia="1e-5 1e-5 1e-5"/>\n              <body name="tcp" pos="{off:.6g} 0 0" gravcomp="1">\n                <inertial pos="0 0 0" mass="0.02" diaginertia="1e-5 1e-5 1e-5"/>\n                {tool}\n                <site name="tip" size="0.004" rgba="1 1 1 0"/>{fingers}\n              </body>\n            </body>\n          </body>\n        </body>\n      </body>\n    </body>'''
    asset_meshes = '\n    '.join((f'<mesh name="{n}" vertex="{_f(frustum(*k)[0])}" face="{_f(frustum(*k)[1])}"/>' for k, n in meshes.items()))
    bx, by = BIN_POS
    hx, hy = BIN_HALF
    w, bh = (BIN_WALL, BIN_H)
    bc = f'{BLUE_BIN[0]} {BLUE_BIN[1]} {BLUE_BIN[2]} 1'
    walls = ''
    for dx, dy, sx, sy in [(hx - w, 0, w, hy), (-(hx - w), 0, w, hy), (0, hy - w, hx, w), (0, -(hy - w), hx, w)]:
        walls += f'      <geom type="box" pos="{dx} {dy} {BIN_FLOOR + bh / 2}" size="{sx} {sy} {bh / 2}" rgba="{bc}" contype="1" conaffinity="1" friction="1 0.01 0.001"/>\n'
    x = f'\n<mujoco model="Robot Arm Teleop">\n  <compiler angle="radian"/>\n  <option timestep="0.002" gravity="0 0 -9.81"/>\n  <visual>\n    <global offwidth="1600" offheight="900"/>\n    <headlight ambient="0.32 0.32 0.32" diffuse="0.28 0.28 0.28" specular="0.05 0.05 0.05"/>\n    <rgba haze="0.95 0.96 0.95 1"/>\n    <quality shadowsize="4096"/>\n    <map znear="0.005" zfar="30"/>\n  </visual>\n  <asset>\n    <texture name="sky" type="skybox" builtin="gradient" rgb1="0.99 0.99 0.99" rgb2="0.86 0.90 0.90" width="512" height="3072"/>\n    <texture name="grid" type="2d" builtin="checker" rgb1="0.86 0.88 0.85" rgb2="0.82 0.85 0.81" width="512" height="512"\n             mark="edge" markrgb="0.66 0.72 0.66"/>\n    <material name="floor" texture="grid" texrepeat="10 10" reflectance="0.0" specular="0"/>\n    <material name="dark"  rgba="{_rgb(DARK)}"  specular="0.3" shininess="0.3"/>\n    <material name="green" rgba="{_rgb(GREEN)}" specular="0.3" shininess="0.3"/>\n    <material name="metal" rgba="{_rgb(METAL)}" specular="0.5" shininess="0.5"/>\n    {asset_meshes}\n  </asset>\n  <default>\n    <geom contype="0" conaffinity="0"/>\n    <joint armature="0.05" damping="0.6"/>\n  </default>\n  <worldbody>\n    <light pos="0.3 -0.5 2.0" dir="-0.15 0.25 -1" directional="true" castshadow="false" diffuse="0.38 0.38 0.36" specular="0.06 0.06 0.06"/>\n    <geom name="floor" type="plane" size="4 4 0.1" material="floor" contype="1" conaffinity="1"/>\n\n    <body name="table">\n      <geom name="table_top" type="box" pos="0 0 {T - 0.015}" size="{TABLE_HX} {TABLE_HY} 0.015" rgba="0.78 0.80 0.83 1" contype="1" conaffinity="1" friction="1 0.01 0.001"/>\n'
    for lx in (TABLE_HX - 0.04, -(TABLE_HX - 0.04)):
        for ly in (TABLE_HY - 0.04, -(TABLE_HY - 0.04)):
            x += f'      <geom type="box" pos="{lx} {ly} {(T - 0.03) / 2}" size="0.03 0.03 {(T - 0.03) / 2}" rgba="0.55 0.56 0.60 1"/>\n'
    x += '    </body>\n'
    x += f'\n    <body name="bin" pos="{bx} {by} {T}">\n      <geom type="box" pos="0 0 {BIN_FLOOR / 2}" size="{hx} {hy} {BIN_FLOOR / 2}" rgba="{bc}" contype="1" conaffinity="1" friction="1 0.01 0.001"/>\n{walls}    </body>\n\n    <body name="cube" pos="{CUBE_START[0]} {CUBE_START[1]} {T + CUBE}">\n      <freejoint name="cube_j"/>\n      <geom name="cube_geom" type="box" size="{CUBE} {CUBE} {CUBE}" rgba="{RED_CUBE[0]} {RED_CUBE[1]} {RED_CUBE[2]} 1" contype="1" conaffinity="1" friction="1.5 0.02 0.002" mass="0.03"/>\n    </body>\n'
    x += arm
    x += f'\n  </worldbody>\n  <equality>\n    <joint joint1="fR" joint2="fL" polycoef="0 1 0 0 0"/>\n  </equality>\n  <tendon>\n    <fixed name="grip"><joint joint="fL" coef="1"/><joint joint="fR" coef="1"/></fixed>\n  </tendon>\n  <actuator>\n    <position name="J1_base_deg"     joint="J1_base"     kp="{60 / GEAR ** 2:.6f}" kv="{6 / GEAR ** 2:.6f}" gear="{GEAR:.5f}" ctrlrange="{LIMITS[0][0]} {LIMITS[0][1]}"/>\n    <position name="J2_shoulder_deg" joint="J2_shoulder" kp="{60 / GEAR ** 2:.6f}" kv="{6 / GEAR ** 2:.6f}" gear="{GEAR:.5f}" ctrlrange="{LIMITS[1][0]} {LIMITS[1][1]}"/>\n    <position name="J3_elbow_deg"    joint="J3_elbow"    kp="{50 / GEAR ** 2:.6f}" kv="{5 / GEAR ** 2:.6f}" gear="{GEAR:.5f}" ctrlrange="{LIMITS[2][0]} {LIMITS[2][1]}"/>\n    <position name="gripper_m"       tendon="grip"       kp="300" kv="20" ctrlrange="0 0.028"/>\n  </actuator>\n</mujoco>\n'
    return x
