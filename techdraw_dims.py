# Add overall extent dimensions (clean), position them, then export.
#   exec(open(r'D:\Upwork-demos\robot-arm-6dof\techdraw_dims.py').read())
import time
import FreeCAD as App, FreeCADGui as Gui
import TechDraw as TD, TechDrawGui

d     = App.getDocument('robot_arm_show')
page  = d.getObject('RA_Page')
front = d.getObject('RA_Front')
top   = d.getObject('RA_Top')

# clear ALL existing dimensions (extent + ordinary)
for o in list(d.Objects):
    try:
        if o.TypeId in ('TechDraw::DrawViewDimExtent', 'TechDraw::DrawViewDimension'):
            d.removeObject(o.Name)
    except Exception:
        pass
d.recompute()

def extent(view, direction, label, x, y):
    dim = TD.makeExtentDim(view, [], direction)   # [] -> whole view, 0=H 1=V
    try: page.addView(dim)
    except Exception: pass
    dim.Label = label
    try: dim.FormatSpec = '%.0f'                   # whole mm
    except Exception: pass
    try: dim.ShowUnits = True
    except Exception: pass
    try: dim.LockPosition = False
    except Exception: pass
    dim.X, dim.Y = float(x), float(y)              # view-local mm, Y up
    return dim

extent(front, 0, 'overall_X',   0.0,  50.0)   # reach X  -> above front view
extent(front, 1, 'overall_Z', -62.0,   0.0)   # height Z -> left of front view
extent(top,   1, 'overall_Y', -64.0,   0.0)   # depth Y  -> left of top view
d.recompute()

for _ in range(15):
    Gui.updateGui(); time.sleep(0.15)

TechDrawGui.exportPageAsSvg(page, r'D:\Upwork-demos\robot-arm-6dof\arm_drawing.svg')
TechDrawGui.exportPageAsPdf(page, r'D:\Upwork-demos\robot-arm-6dof\arm_drawing.pdf')
print('DIMS2+EXPORT DONE')
