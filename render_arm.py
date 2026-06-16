"""Render the 6-DOF robot arm to polished PNGs.
   - arm_hero.png   : clean product shot (white bg, soft light, contact shadow)
   - arm_iso.png    : engineering iso with axes/grid
   - arm_front.png / arm_side.png : orthographic engineering views
"""
import os, glob, struct
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

ROOT = r"D:\Upwork-demos\robot-arm-6dof"
CAD  = os.path.join(ROOT, "cad")

# ---- colour by part-name prefix (UR-style palette) -------------------------
def color_for(name):
    if name == "base":            return (0.20, 0.22, 0.25)   # dark cast iron
    if name.startswith("j"):      return (0.30, 0.41, 0.55)   # steel-blue joints
    if name.startswith("link"):   return (0.84, 0.86, 0.89)   # light alloy
    if name == "flange":          return (0.62, 0.55, 0.32)   # brass tool plate
    if name == "gripper":         return (0.78, 0.22, 0.18)   # accent red
    return (0.55, 0.57, 0.60)

LIGHT = np.array([0.45, 0.32, 0.83]); LIGHT = LIGHT / np.linalg.norm(LIGHT)

# ---- DH chain (same as robot_arm.py) for joint-axis annotation -------------
DH_ANN = [(89.16, 0, 90), (0, -425, 0), (0, -392.25, 0),
          (109.15, 0, 90), (94.65, 0, -90), (82.3, 0, 0)]
THETA_ANN = [25, -55, 75, -110, -90, 0]

def _dhm(th, d, a, al):
    th = np.radians(th); al = np.radians(al)
    cz, sz, ca, sa = np.cos(th), np.sin(th), np.cos(al), np.sin(al)
    return np.array([[cz, -sz*ca, sz*sa, a*cz],
                     [sz,  cz*ca, -cz*sa, a*sz],
                     [0,   sa,     ca,    d],
                     [0,   0,      0,     1.0]])

def joint_frames():
    T = np.eye(4); F = [T.copy()]
    for i in range(6):
        T = T @ _dhm(THETA_ANN[i], *DH_ANN[i]); F.append(T.copy())
    return F        # 4x4 frames; origin=F[i][:3,3], z-axis(joint axis)=F[i][:3,2]


def read_stl(path):
    with open(path, "rb") as f:
        f.read(80)
        n = struct.unpack("<I", f.read(4))[0]
        raw = f.read(n * 50)
    if n > 0 and len(raw) == n * 50:                       # binary
        d = np.frombuffer(raw, dtype=np.uint8).reshape(n, 50)
        return d[:, :48].copy().view("<f4").reshape(n, 12)[:, 3:12].reshape(n, 3, 3)
    verts = []                                              # ASCII fallback
    with open(path, "r", errors="ignore") as f:
        for line in f:
            s = line.split()
            if s and s[0] == "vertex":
                verts.append([float(s[1]), float(s[2]), float(s[3])])
    return np.array(verts, dtype=np.float32).reshape(-1, 3, 3)


def shade(tris, col):
    v0, v1, v2 = tris[:, 0], tris[:, 1], tris[:, 2]
    nrm = np.cross(v1 - v0, v2 - v0).astype(float)
    nrm /= (np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12)
    diff = np.clip(np.abs(nrm @ LIGHT), 0, 1)
    s = diff * 0.62 + 0.38                                  # ambient floor
    return np.clip(s[:, None] * np.array(col)[None, :], 0, 1)


# ---- load parts -------------------------------------------------------------
parts = {}
for f in sorted(glob.glob(os.path.join(CAD, "part_*.stl"))):
    name = os.path.basename(f)[5:-4]
    t = read_stl(f)
    if t.size:
        parts[name] = t

allv = np.concatenate([t.reshape(-1, 3) for t in parts.values()])
mn, mx = allv.min(0), allv.max(0)
ctr = (mn + mx) / 2.0
span = (mx - mn).max() / 2.0 * 1.05


def add_parts(ax):
    for name, tris in parts.items():
        pc = Poly3DCollection(tris, facecolors=shade(tris, color_for(name)),
                              edgecolor="none")
        pc.set_zsort("max")
        ax.add_collection3d(pc)


def ground_disk(ax):
    """soft elliptical contact shadow under the base (concentric, fading)."""
    th = np.linspace(0, 2*np.pi, 64)
    z = mn[2] - 0.6
    c = np.array([0.0, 0.0, z])
    for R, a in [(200, 0.04), (150, 0.07), (100, 0.11)]:
        ring = np.stack([R*np.cos(th), R*np.sin(th), np.full_like(th, z)], 1)
        tris = np.array([[c, ring[k], ring[k+1]] for k in range(len(th)-1)])
        pc = Poly3DCollection(tris, facecolors=(0, 0, 0, a), edgecolor="none")
        pc.set_zsort("min")
        ax.add_collection3d(pc)


def setlims(ax, m=0.05):
    dx, dy, dz = (mx - mn)
    ax.set_xlim(mn[0]-dx*m, mx[0]+dx*m)
    ax.set_ylim(mn[1]-dy*m, mx[1]+dy*m)
    ax.set_zlim(mn[2]-dz*m, mx[2]+dz*m)
    ax.set_box_aspect((dx, dy, dz))


# ---- 1. HERO product shot ---------------------------------------------------
def hero():
    fig = plt.figure(figsize=(9, 11), facecolor="white")
    ax = fig.add_subplot(111, projection="3d", facecolor="white")
    ground_disk(ax)
    add_parts(ax)
    setlims(ax)
    ax.view_init(elev=20, azim=-60)
    ax.set_axis_off()
    try: ax.set_proj_type("persp", focal_length=0.9)
    except Exception: pass
    plt.subplots_adjust(left=0, right=1, bottom=0, top=1)
    out = os.path.join(ROOT, "arm_hero.png")
    fig.savefig(out, dpi=200, facecolor="white"); plt.close(fig)
    print("saved", out)


# ---- 2/3/4. engineering views ----------------------------------------------
def eng(elev, azim, tag, title):
    fig = plt.figure(figsize=(9, 10), facecolor="white")
    ax = fig.add_subplot(111, projection="3d", facecolor="white")
    add_parts(ax)
    setlims(ax)
    ax.view_init(elev=elev, azim=azim)
    ax.set_xlabel("X [mm]", fontsize=9); ax.set_ylabel("Y [mm]", fontsize=9)
    ax.set_zlabel("Z [mm]", fontsize=9); ax.tick_params(labelsize=7)
    ax.set_title(title, fontsize=12, fontweight="bold", pad=6)
    plt.tight_layout()
    out = os.path.join(ROOT, "arm_%s.png" % tag)
    fig.savefig(out, dpi=160, facecolor="white"); plt.close(fig)
    print("saved", out)


# ---- 5. joint-axis annotated view ------------------------------------------
def annotated():
    fig = plt.figure(figsize=(9, 10), facecolor="white")
    ax = fig.add_subplot(111, projection="3d", facecolor="white")
    # faint solid for context (won't hide the skeleton drawn on top)
    for name, tris in parts.items():
        pc = Poly3DCollection(tris, facecolors=shade(tris, color_for(name)),
                              edgecolor="none", alpha=0.12)
        pc.set_zsort("max"); ax.add_collection3d(pc)

    F = joint_frames()
    O = np.array([f[:3, 3] for f in F])
    # kinematic skeleton: base -> J2 -> ... -> TCP
    ax.plot(O[:, 0], O[:, 1], O[:, 2], "-", color="0.25", lw=3, zorder=6)
    AX = 75.0                               # joint-axis indicator length
    for j in range(6):
        p, zax = O[j], F[j][:3, 2]
        ax.plot([p[0]-zax[0]*AX, p[0]+zax[0]*AX],
                [p[1]-zax[1]*AX, p[1]+zax[1]*AX],
                [p[2]-zax[2]*AX, p[2]+zax[2]*AX],
                color="green", lw=2.2, zorder=8)
        ax.scatter([p[0]], [p[1]], [p[2]], c="crimson", s=60,
                   depthshade=False, zorder=10, edgecolor="k", linewidth=0.5)
        ax.text(p[0], p[1], p[2] + 34, "J%d" % (j + 1),
                fontsize=13, fontweight="bold", color="crimson", zorder=20)
    ax.scatter([O[6, 0]], [O[6, 1]], [O[6, 2]], c="navy", s=48,
               depthshade=False, zorder=10)
    ax.text(O[6, 0], O[6, 1], O[6, 2] - 60, "TCP",
            fontsize=11, fontweight="bold", color="navy", zorder=20)
    # legend proxy
    ax.plot([], [], color="green", lw=2.2, label="joint rotation axis")
    ax.plot([], [], color="0.25", lw=3, label="link (DH a / d)")
    ax.legend(loc="upper right", fontsize=9)

    setlims(ax)
    ax.view_init(20, -60)
    ax.set_xlabel("X [mm]", fontsize=9); ax.set_ylabel("Y [mm]", fontsize=9)
    ax.set_zlabel("Z [mm]", fontsize=9); ax.tick_params(labelsize=7)
    ax.set_title("6-DOF Arm — kinematic skeleton, joint axes J1–J6 (UR5 DH)",
                 fontsize=12, fontweight="bold", pad=6)
    plt.tight_layout()
    out = os.path.join(ROOT, "arm_joints.png")
    fig.savefig(out, dpi=160, facecolor="white"); plt.close(fig)
    print("saved", out)


hero()
annotated()
eng(20, -60, "iso",   "6-DOF Robot Arm — Isometric (FreeCAD, DH-parametric)")
eng(3,  -90, "front", "6-DOF Robot Arm — Front View")
eng(3,    0, "side",  "6-DOF Robot Arm — Side View")
print("ALL DONE")
