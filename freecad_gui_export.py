# Run INSIDE the FreeCAD GUI Python console:
#   exec(open(r'D:\Upwork-demos\robot-arm-6dof\freecad_gui_export.py').read())
# Rebuilds the arm parts, colours them, sets a nice custom isometric camera,
# and saves a high-res white-background PNG using FreeCAD's native renderer.
import sys, os
sys.path.insert(0, r'D:\Upwork-demos\robot-arm-6dof')
import robot_arm                                  # builds robot_arm.parts
import FreeCAD as App, FreeCADGui as Gui
from pivy import coin


def col(name):
    if name == 'base':            return (0.20, 0.22, 0.25)
    if name.startswith('link'):   return (0.84, 0.86, 0.89)
    if name.startswith('j'):      return (0.30, 0.41, 0.55)
    if name == 'flange':          return (0.62, 0.55, 0.32)
    if name == 'gripper':         return (0.78, 0.22, 0.18)
    return (0.55, 0.57, 0.60)


# close any previous showcase document so re-runs stay clean
for dn in list(App.listDocuments().keys()):
    if dn.startswith('robot_arm_show'):
        App.closeDocument(dn)

doc = App.newDocument('robot_arm_show')
for name, shape in robot_arm.parts.items():
    o = doc.addObject('Part::Feature', name)
    o.Shape = shape
    o.ViewObject.ShapeColor = col(name)
doc.recompute()

# assembly bounding-box centre (camera target)
bb = App.BoundBox()
for shape in robot_arm.parts.values():
    bb.add(shape.BoundBox)
cx, cy, cz = bb.Center.x, bb.Center.y, bb.Center.z

v = Gui.activeDocument().activeView()
try:
    v.setCameraType('Orthographic')
except Exception:
    pass

# custom camera: look from +X / -Y / +Z (base lower-right, arm reaching up-left)
cam = v.getCameraNode()
d = 3000.0
cam.position.setValue(cx + d * 0.85, cy - d * 1.00, cz + d * 0.55)
cam.pointAt(coin.SbVec3f(cx, cy, cz), coin.SbVec3f(0, 0, 1))
Gui.SendMsgToActiveView('ViewFit')

out = r'D:\Upwork-demos\robot-arm-6dof\arm_freecad_iso.png'
v.saveImage(out, 2400, 1800, 'White')
print('SAVED', out)
print('GUI EXPORT DONE')
