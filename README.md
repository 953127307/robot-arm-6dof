# 6-DOF Robot Arm — Parametric CAD + Forward Kinematics

A 6-axis collaborative-robot arm whose **entire CAD assembly is generated from
its Denavit–Hartenberg (DH) parameters** with the FreeCAD Python API, plus a
Monte-Carlo **forward-kinematics workspace analysis**. Change the joint angles
or the DH table and the whole model (and every figure) regenerates — no manual
re-modelling.

This is a portfolio demo for **control / robotics / mechatronics freelance
work**: it shows I can take a kinematic spec and produce both a clean,
manufacturable CAD assembly (STEP) *and* the analysis that engineers actually
need around it.

![hero](arm_hero.png)

---

## Why this is more than "a CAD drawing"

| | |
|---|---|
| **DH-driven geometry** | Joint poses come from a forward-kinematics chain built on the UR5 DH table. The links are tubes drawn centre-to-centre between consecutive joint axes, so the assembly is *guaranteed* continuous — no floating parts. |
| **Re-posable & re-parametrizable** | `THETA` re-poses the arm; the `DH` table retargets it to any serial manipulator. Everything downstream (STEP + 6 figures) rebuilds from one script run. |
| **Workspace analysis** | 60 000-sample Monte-Carlo FK over the joint limits → reachable-envelope plots (vertical section + top view), max reach ≈ **1037 mm**. |
| **Standard CAD output** | One `robot_arm.step` assembly (imports into SolidWorks / Fusion / Inventor / Simscape Multibody) + per-part STL. |

---

## Kinematics

Joint axes J1–J6 and the link skeleton, drawn from the same DH chain used for
the geometry. Note J2/J3/J4 axes are parallel (green) and J5 is orthogonal —
the classic UR wrist configuration.

![joints](arm_joints.png)

**UR5 DH parameters** (standard convention):

| Joint | θ (pose) | d [mm] | a [mm] | α [°] |
|:--:|:--:|:--:|:--:|:--:|
| 1 |  25° |  89.16 |    0.00 |  90 |
| 2 | −55° |   0.00 | −425.00 |   0 |
| 3 |  75° |   0.00 | −392.25 |   0 |
| 4 |−110° | 109.15 |    0.00 |  90 |
| 5 | −90° |  94.65 |    0.00 | −90 |
| 6 |   0° |  82.30 |    0.00 |   0 |

## Reachable workspace

60k random joint configurations evaluated through the FK chain; TCP positions
projected to a vertical section (revolved about the base axis) and a top view.

![workspace](workspace.png)

---

## Repository layout

```
robot-arm-6dof/
├── robot_arm.py      # build the assembly from DH params (FreeCAD, headless)
├── render_arm.py     # render hero / joints / iso / front / side PNGs
├── analyze_arm.py    # Monte-Carlo FK reachable-workspace plots (NumPy)
├── cad/
│   ├── robot_arm.step    # the assembly (STEP AP214)
│   └── part_*.stl        # 14 individual parts
├── arm_hero.png  arm_joints.png  workspace.png
└── arm_iso.png   arm_front.png   arm_side.png
```

## Reproduce

```bash
# 1) build the CAD assembly (STEP + STL)  — needs FreeCAD 1.x
FreeCADCmd robot_arm.py

# 2) render the figures  — needs Python + numpy + matplotlib
python render_arm.py

# 3) workspace analysis
python analyze_arm.py
```

## Toolchain

FreeCAD 1.1 (Part workbench, Python API) · Python 3.12 · NumPy · Matplotlib.
All open-source and free for commercial use.

---

*Built by a Control Science & Engineering PhD. Available for control-systems,
simulation, motor-control, estimation and robotics work — CAD-to-control,
end to end.*
