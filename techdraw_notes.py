# Add a NOTES block to the page, then export.
#   exec(open(r'D:\Upwork-demos\robot-arm-6dof\techdraw_notes.py').read())
import time
import FreeCAD as App, FreeCADGui as Gui
import TechDrawGui

d    = App.getDocument('robot_arm_show')
page = d.getObject('RA_Page')

old = d.getObject('RA_Notes')
if old:
    d.removeObject('RA_Notes')

note = d.addObject('TechDraw::DrawViewAnnotation', 'RA_Notes')
page.addView(note)
note.Text = [
    'NOTES',
    '1.  6-DOF serial manipulator, UR5 DH kinematics.',
    '2.  Pose shown:  theta = [25, -55, 75, -110, -90, 0] deg.',
    '3.  Max reach 1037 mm.  Envelope shown 763 x 566 x 498 mm.',
    '4.  All dimensions in millimetres.',
    '5.  CAD generated parametrically from the DH table.',
]
note.X, note.Y = 250.0, 120.0          # page mm, empty centre-right band
try: note.TextSize = 3.4
except Exception: pass
try: note.LineSpace = 130
except Exception: pass
d.recompute()

for _ in range(12):
    Gui.updateGui(); time.sleep(0.15)

TechDrawGui.exportPageAsSvg(page, r'D:\Upwork-demos\robot-arm-6dof\arm_drawing.svg')
TechDrawGui.exportPageAsPdf(page, r'D:\Upwork-demos\robot-arm-6dof\arm_drawing.pdf')
print('NOTES+EXPORT DONE')
