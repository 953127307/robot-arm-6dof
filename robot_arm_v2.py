# 6-DOF Robot Arm - articulated pose (q2=65 deg shoulder, q3=-110 deg elbow)
# Run: FreeCADCmd.exe robot_arm_v2.py
import os, math
import Part
import FreeCAD as App
from FreeCAD import Vector, Rotation, Placement

OUT = r"D:\Upwork-demos\robot-arm-6dof"
CAD = os.path.join(OUT, "cad")
os.makedirs(CAD, exist_ok=True)

parts = {}

# Joint angles
Q2 = 65.0   # shoulder (degrees from vertical, tilting forward +X)
Q3 = -110.0 # elbow relative to upper arm  =>  net = Q2+Q3 = -45 deg
NET = Q2 + Q3

R_q2  = Rotation(Vector(0, 1, 0), Q2)
R_net = Rotation(Vector(0, 1, 0), NET)

def fk(origin, rot, local_z):
    return origin + rot.multVec(Vector(0, 0, local_z))

def apply_pl(shape, pos, rot):
    return shape.transformGeometry(Placement(pos, rot).toMatrix())

def hollow_cyl(R, r, L, z0=0):
    o = Part.makeCylinder(R, L, Vector(0, 0, z0))
    i = Part.makeCylinder(r, L + 2, Vector(0, 0, z0 - 1))
    return o.cut(i)

def rect_tube(W, D, H, t, z0=0):
    o = Part.makeBox(W, D, H, Vector(-W/2, -D/2, z0))
    i = Part.makeBox(W-2*t, D-2*t, H+2, Vector(-(W-2*t)/2, -(D-2*t)/2, z0-1))
    return o.cut(i)

# ── FIXED PARTS (world frame) ────────────────────────────────────────────────

# Base plate 400x400x25, 4 anchor holes
base = Part.makeBox(400, 400, 25, Vector(-200, -200, 0))
for sx in (-1,1):
    for sy in (-1,1):
        base = base.cut(Part.makeCylinder(6, 30, Vector(sx*165, sy*165, -1)))
parts["base"] = base

# J1 turntable housing (Z=25..85)
j1 = Part.makeCylinder(75, 60, Vector(0, 0, 25))
j1 = j1.cut(Part.makeCylinder(26, 65, Vector(0, 0, 24)))
parts["j1_housing"] = j1

# J1 stepper motor block (side-mounted)
j1m = Part.makeBox(56, 56, 76, Vector(80, -28, 28))
j1m = j1m.fuse(Part.makeCylinder(5, 20, Vector(80, 0, 95), Vector(-1, 0, 0)))
parts["j1_motor"] = j1m

# Lower structural column  Z=85..205  (120 mm)
col = rect_tube(88, 88, 120, 7, z0=85)
parts["lower_column"] = col

# J2 fixed bearing housing (bolted to column top, Z=205..230)
j2h = Part.makeCylinder(55, 25, Vector(0, 0, 205))
j2h = j2h.cut(Part.makeCylinder(22, 30, Vector(0, -1, 205), Vector(0, 1, 0)))
# two side flanges
for sy in (-1,1):
    fl = Part.makeBox(20, 20, 25, Vector(-10, sy*55, 205))
    fl = fl.cut(Part.makeCylinder(4, 30, Vector(0, sy*65, 204), Vector(0,0,1)))
    j2h = j2h.fuse(fl)
parts["j2_bearing"] = j2h

# ── MOVING GROUP A: rotates about J2 (q2=65°) ───────────────────────────────
# Built in local frame (local Z = arm direction)

P_j2 = Vector(0, 0, 205)
UA_LEN = 250

# J2 yoke (connects bearing to upper arm)
yoke_w, yoke_span = 30, 80
yoke_a = Part.makeBox(yoke_w, 75, 20, Vector(-yoke_w/2, yoke_span, 0))
yoke_b = Part.makeBox(yoke_w, 75, 20, Vector(-yoke_w/2, -yoke_span-75, 0))
yoke_x = Part.makeBox(yoke_w, 2*yoke_span, 14, Vector(-yoke_w/2, -yoke_span, 3))
j2_yoke_local = yoke_a.fuse(yoke_b).fuse(yoke_x)
parts["j2_yoke"] = apply_pl(j2_yoke_local, P_j2, R_q2)

# J2 motor block (local: sits beside the yoke along +X)
j2m_local = Part.makeBox(56, 56, 56, Vector(35, -28, -10))
j2m_local = j2m_local.fuse(Part.makeCylinder(5, 18, Vector(91, 0, 18), Vector(1,0,0)))
parts["j2_motor"] = apply_pl(j2m_local, P_j2, R_q2)

# Upper arm link (hollow rect tube, local 0..UA_LEN along Z)
ua_local = rect_tube(70, 60, UA_LEN, 7)
# end flanges
for zf in (0, UA_LEN):
    fl = Part.makeBox(80, 70, 8, Vector(-40, -35, zf - (8 if zf>0 else 0)))
    ua_local = ua_local.fuse(fl)
parts["upper_arm"] = apply_pl(ua_local, P_j2, R_q2)

# ── J3 elbow, local origin = end of upper arm ────────────────────────────────
P_j3 = fk(P_j2, R_q2, UA_LEN)
J3_HOUSING = 65

# J3 bearing ring
j3h_local = Part.makeCylinder(48, 22)
j3h_local = j3h_local.cut(Part.makeCylinder(20, 26, Vector(0,-1,11), Vector(0,1,0)))
parts["j3_bearing"] = apply_pl(j3h_local, P_j3, R_q2)

# J3 motor (local, beside J3 housing along +X)
j3m_local = Part.makeBox(50, 50, 50, Vector(50, -25, -14))
parts["j3_motor"] = apply_pl(j3m_local, P_j3, R_q2)

# J3 yoke (local, from J3 housing along the forearm direction)
j3y_a = Part.makeBox(26, 68, J3_HOUSING, Vector(-13, 65, 0))
j3y_b = Part.makeBox(26, 68, J3_HOUSING, Vector(-13, -133, 0))
j3y_x = Part.makeBox(26, 130, 22, Vector(-13, -65, 22))
j3_yoke_local = j3y_a.fuse(j3y_b).fuse(j3y_x)
parts["j3_yoke"] = apply_pl(j3_yoke_local, P_j3, R_net)

# ── MOVING GROUP B: forearm + wrist, rotates at net angle ────────────────────
FA_LEN = 185
P_fa = fk(P_j3, R_net, J3_HOUSING)

# Forearm (hollow circular tube, local 0..FA_LEN)
fa_local = hollow_cyl(30, 20, FA_LEN)
parts["forearm"] = apply_pl(fa_local, P_fa, R_net)

# ── WRIST MODULE (J4 yaw + J5 pitch + J6 roll) ───────────────────────────────
P_wrist = fk(P_fa, R_net, FA_LEN)
WRIST_LEN = 82

# J4 ring (yaw)
j4_local = hollow_cyl(38, 16, 28)
parts["wrist_j4"] = apply_pl(j4_local, P_wrist, R_net)

# J5 cross housing (pitch)
P_j5 = fk(P_wrist, R_net, 28)
j5_local = Part.makeCylinder(30, 26, Vector(0,0,0))
j5_local = j5_local.cut(Part.makeCylinder(12, 32, Vector(0,-17,13), Vector(0,1,0)))
j5m_local = Part.makeBox(36, 36, 36, Vector(30, -18, -5))
parts["wrist_j5"] = apply_pl(j5_local, P_j5, R_net)
parts["wrist_j5_motor"] = apply_pl(j5m_local, P_j5, R_net)

# J6 flange with 6-hole bolt circle
P_j6 = fk(P_j5, R_net, 26)
j6_local = Part.makeCylinder(26, 16)
for i in range(6):
    a = math.radians(i * 60)
    j6_local = j6_local.cut(
        Part.makeCylinder(3, 20, Vector(18*math.cos(a), 18*math.sin(a), -1)))
parts["wrist_j6"] = apply_pl(j6_local, P_j6, R_net)

# ── END EFFECTOR (2-finger gripper) ─────────────────────────────────────────
P_ee = fk(P_j6, R_net, 16)
ee_hub = Part.makeCylinder(20, 20)
for sy in (-1, 1):
    fin = Part.makeBox(9, 22, 52, Vector(-4.5, sy*20, 0))
    fin = fin.cut(Part.makeBox(5, 11, 52, Vector(-2.5, sy*25, 0)))
    ee_hub = ee_hub.fuse(fin)
parts["end_effector"] = apply_pl(ee_hub, P_ee, R_net)

# ── EXPORT ───────────────────────────────────────────────────────────────────
comp = Part.makeCompound(list(parts.values()))
step_path = os.path.join(CAD, "robot_arm.step")
comp.exportStep(step_path)
print("STEP -> %s  (%d parts)" % (step_path, len(parts)))

for name, sh in parts.items():
    sh.exportStl(os.path.join(CAD, "part_%s.stl" % name))

bb = comp.BoundBox
print("BBox: %.0fx%.0fx%.0f mm (XYZ)" % (bb.XLength, bb.YLength, bb.ZLength))
print("DONE")
