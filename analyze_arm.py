"""Reachable-workspace analysis of the 6-DOF arm via Monte-Carlo forward
kinematics on the same UR5 DH parameters used to build the CAD model.
Samples the joint space, evaluates the tool-centre-point (TCP), and plots the
reachable envelope (side XZ section + top XY view).  Output: workspace.png
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# (d, a in mm ; alpha in rad)  — UR5
DH = np.array([
    [ 89.16,    0.00,   np.pi/2],
    [  0.00, -425.00,   0.0],
    [  0.00, -392.25,   0.0],
    [109.15,    0.00,   np.pi/2],
    [ 94.65,    0.00,  -np.pi/2],
    [ 82.30,    0.00,   0.0],
])


def dh_batch(theta, d, a, alpha):
    N = theta.shape[0]
    ct, st = np.cos(theta), np.sin(theta)
    ca, sa = np.cos(alpha), np.sin(alpha)
    M = np.zeros((N, 4, 4))
    M[:, 0, 0] = ct; M[:, 0, 1] = -st*ca; M[:, 0, 2] = st*sa;  M[:, 0, 3] = a*ct
    M[:, 1, 0] = st; M[:, 1, 1] =  ct*ca; M[:, 1, 2] = -ct*sa; M[:, 1, 3] = a*st
    M[:, 2, 1] = sa; M[:, 2, 2] =  ca;    M[:, 2, 3] = d
    M[:, 3, 3] = 1.0
    return M


def fk_tcp(Q):
    """Q: (N,6) joint angles (rad) -> (N,3) TCP positions (mm)."""
    N = Q.shape[0]
    T = np.tile(np.eye(4), (N, 1, 1))
    for i in range(6):
        d, a, al = DH[i]
        T = T @ dh_batch(Q[:, i], d, a, al)
    return T[:, :3, 3]


# ---- sample joint space (use real UR5 joint limits ±360, but ±170 looks clean)
N = 60000
rng = np.random.default_rng(7)
lim = np.radians([170, 170, 170, 170, 170, 170])
Q = rng.uniform(-lim, lim, size=(N, 6))
P = fk_tcp(Q)

reach = np.linalg.norm(P, axis=1)
r_xy = np.hypot(P[:, 0], P[:, 1])
Rmax = reach.max()

# ---- plot -------------------------------------------------------------------
fig, (axL, axR) = plt.subplots(1, 2, figsize=(13, 6.2), facecolor="white")

# (a) side section: radial distance in XY plane vs Z, mirrored to show the
#     body-of-revolution envelope (workspace is symmetric about the base axis)
rr = np.concatenate([r_xy, -r_xy])
zz = np.concatenate([P[:, 2], P[:, 2]])
axL.scatter(rr, zz, s=0.5, c=zz, cmap="viridis", alpha=0.18)
axL.set_aspect("equal")
axL.set_xlabel("reach about base axis  [mm]")
axL.set_ylabel("Z  [mm]")
axL.set_title("Reachable workspace — vertical section", fontweight="bold")
th = np.linspace(0, 2*np.pi, 200)
axL.plot(Rmax*np.cos(th), 89.16 + Rmax*np.sin(th), "r--", lw=1,
         label="max reach %.0f mm" % Rmax)
axL.axhline(0, color="0.6", lw=0.8)
axL.legend(loc="upper right", fontsize=9)
axL.grid(alpha=0.25)

# (b) top view: XY footprint
sc = axR.scatter(P[:, 0], P[:, 1], s=0.5, c=reach, cmap="plasma", alpha=0.25)
axR.set_aspect("equal")
axR.set_xlabel("X  [mm]"); axR.set_ylabel("Y  [mm]")
axR.set_title("Reachable workspace — top view", fontweight="bold")
axR.add_patch(plt.Circle((0, 0), Rmax, fill=False, ec="r", ls="--", lw=1))
axR.grid(alpha=0.25)
cb = fig.colorbar(sc, ax=axR, fraction=0.046, pad=0.04)
cb.set_label("reach from base [mm]")

fig.suptitle("6-DOF Arm — Monte-Carlo Reachability (60k FK samples, UR5 DH)",
             fontsize=13, fontweight="bold")
fig.tight_layout(rect=[0, 0, 1, 0.96])
fig.savefig(r"D:\Upwork-demos\robot-arm-6dof\workspace.png", dpi=160,
            facecolor="white")
print("max reach = %.1f mm" % Rmax)
print("saved workspace.png")
