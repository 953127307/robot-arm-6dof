# ============================================================================
#  6-DOF collaborative robot arm  —  CAD assembly generated with FreeCAD's
#  Python API from the UR5 Denavit-Hartenberg (DH) parameters.
#
#  The forward-kinematics chain places every joint axis exactly; each link is
#  a tube running from one joint centre to the next, so the assembly is
#  geometrically continuous (no floating parts).  Change THETA to re-pose the
#  arm, or the DH table to model a different manipulator.
#
#  Run headless:  FreeCADCmd.exe robot_arm.py
#  Outputs:       cad/robot_arm.step   +   cad/part_*.stl
# ============================================================================
import os, math
import Part
import FreeCAD as App
from FreeCAD import Vector, Rotation, Placement

OUT = r"D:\Upwork-demos\robot-arm-6dof"
CAD = os.path.join(OUT, "cad")
os.makedirs(CAD, exist_ok=True)

# ---- UR5 Denavit-Hartenberg parameters  (d, a in mm ; alpha in deg) --------
DH = [
    ( 89.16,    0.00,   90.0),   # joint 1  (base yaw)
    (  0.00, -425.00,    0.0),   # joint 2  (shoulder)
    (  0.00, -392.25,    0.0),   # joint 3  (elbow)
    (109.15,    0.00,   90.0),   # joint 4  (wrist 1)
    ( 94.65,    0.00,  -90.0),   # joint 5  (wrist 2)
    ( 82.30,    0.00,    0.0),   # joint 6  (wrist 3 / tool)
]
# ---- showcase pose (joint angles, deg) -------------------------------------
THETA = [25.0, -55.0, 75.0, -110.0, -90.0, 0.0]

# ---- per-joint visual sizing (mm) ------------------------------------------
J_R = [70, 66, 54, 44, 40, 34]      # joint housing radius
J_H = [60, 150, 128, 96, 86, 60]    # joint housing length (along its axis)
L_R = [None, 50, 42, 38, 35, 32]    # link tube radius (link i connects Ji-1->Ji)


# ---- DH -> FreeCAD Placement ------------------------------------------------
def dh(theta, d, a, alpha):
    Rz = Placement(Vector(), Rotation(Vector(0, 0, 1), theta))
    Tz = Placement(Vector(0, 0, d), Rotation())
    Tx = Placement(Vector(a, 0, 0), Rotation())
    Rx = Placement(Vector(), Rotation(Vector(1, 0, 0), alpha))
    return Rz.multiply(Tz).multiply(Tx).multiply(Rx)

frames = [Placement()]                 # frames[0] = base frame (identity)
T = Placement()
for i, (d, a, al) in enumerate(DH):
    T = T.multiply(dh(THETA[i], d, a, al))
    frames.append(T)                   # frames[i+1] after joint i+1

# joint i axis  = z-axis of frames[i-1], through frames[i-1].Base
# link  i       = frames[i-1].Base  ->  frames[i].Base
def origin(i):
    return frames[i].Base

parts = {}


# ---- joint housing: barrel + two end collars, centred on a frame's z-axis --
def joint_housing(R, H, frame):
    barrel = Part.makeCylinder(R, H, Vector(0, 0, -H / 2.0), Vector(0, 0, 1))
    cw, ct = R * 1.12, 8.0                                   # collar ring
    c1 = Part.makeCylinder(cw, ct, Vector(0, 0, -H / 2.0), Vector(0, 0, 1))
    c2 = Part.makeCylinder(cw, ct, Vector(0, 0,  H / 2.0 - ct), Vector(0, 0, 1))
    sh = barrel.fuse(c1).fuse(c2)
    return sh.transformGeometry(frame.toMatrix())


# ---- link tube between two world points, plunged into both joint shells ----
def link_tube(A, B, r, ov=14.0):
    d = B.sub(A)
    L = d.Length
    if L < 1e-6:
        return None
    u = d.normalize()
    return Part.makeCylinder(r, L + 2 * ov, A.sub(u.multiply(ov)), u)


# ============================================================================
#  BASE  (foot disk + cone transition + J1 turntable)
# ============================================================================
foot = Part.makeCylinder(130, 18, Vector(0, 0, 0))
for k in range(4):
    ang = math.radians(45 + k * 90)
    foot = foot.cut(Part.makeCylinder(
        7, 30, Vector(105 * math.cos(ang), 105 * math.sin(ang), -1)))
cone = Part.makeCone(108, 74, 30, Vector(0, 0, 18))
pillar = Part.makeCylinder(72, 18, Vector(0, 0, 48))
parts["base"] = foot.fuse(cone).fuse(pillar)

# J1 turntable shell (rotates about world Z, sits under the shoulder)
parts["j1"] = joint_housing(J_R[0], J_H[0],
                            Placement(Vector(0, 0, 78), Rotation()))

# ============================================================================
#  JOINT HOUSINGS  J2..J6   (J1 handled above as turntable)
# ============================================================================
for j in range(1, 6):                       # joints 2..6  -> frames[1..5]
    parts["j%d" % (j + 1)] = joint_housing(J_R[j], J_H[j], frames[j])

# ============================================================================
#  LINKS  (link i : origin(i-1) -> origin(i))
# ============================================================================
for i in range(2, 7):                       # link2..link6
    tube = link_tube(origin(i - 1), origin(i), L_R[i - 1])
    if tube is not None:
        parts["link%d" % i] = tube

# ============================================================================
#  TOOL FLANGE + 2-FINGER GRIPPER  (built in frames[6], the tool frame)
# ============================================================================
Ftool = frames[6]

flange = Part.makeCylinder(34, 14, Vector(0, 0, 0))
for k in range(6):                          # ISO 9409 style bolt circle
    a = math.radians(k * 60)
    flange = flange.cut(Part.makeCylinder(
        3, 16, Vector(25 * math.cos(a), 25 * math.sin(a), -1)))
parts["flange"] = flange.transformGeometry(Ftool.toMatrix())

grip = Part.makeBox(64, 40, 26, Vector(-32, -20, 14))     # gripper body
knuckle = Part.makeCylinder(13, 40, Vector(0, -20, 40), Vector(0, 1, 0))
grip = grip.fuse(knuckle)
for sx in (-1, 1):                                          # two fingers
    fin = Part.makeBox(12, 24, 60, Vector(sx * 26 - 6, -12, 40))
    fin = fin.cut(Part.makeBox(7, 13, 46, Vector(sx * 26 - 3.5, -6, 54)))
    grip = grip.fuse(fin)
parts["gripper"] = grip.transformGeometry(Ftool.toMatrix())


# ============================================================================
#  EXPORT
# ============================================================================
comp = Part.makeCompound(list(parts.values()))
step = os.path.join(CAD, "robot_arm.step")
comp.exportStep(step)
print("STEP -> %s  (%d parts)" % (step, len(parts)))

for name, sh in parts.items():
    sh.exportStl(os.path.join(CAD, "part_%s.stl" % name))

bb = comp.BoundBox
tcp = origin(6)
print("assembly bbox  : %.0f x %.0f x %.0f mm" % (bb.XLength, bb.YLength, bb.ZLength))
print("tool centre pt : (%.0f, %.0f, %.0f) mm" % (tcp.x, tcp.y, tcp.z))
print("parts: %s" % ", ".join(parts.keys()))
print("DONE")
