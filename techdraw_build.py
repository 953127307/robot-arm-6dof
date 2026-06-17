# Run INSIDE the FreeCAD GUI Python console:
#   exec(open(r'D:\Upwork-demos\robot-arm-6dof\techdraw_build.py').read())
#
# Builds an A3 engineering drawing of the 6-DOF arm with FOUR manually-placed
# views (Front / Top / Right / Isometric) + filled title block, then exports
# SVG + PDF.  Keeps the page & template persistent so an already-open page view
# keeps its live graphics scene (needed for a non-empty export).
import sys
sys.path.insert(0, r'D:\Upwork-demos\robot-arm-6dof')
import importlib, robot_arm
importlib.reload(robot_arm)
import FreeCAD as App, FreeCADGui as Gui
import Part, TechDraw, TechDrawGui

DOCNAME = 'robot_arm_show'
TMPL = (r'C:\Users\admin\AppData\Local\Programs\FreeCAD 1.1'
        r'\data\Mod\TechDraw\Templates\ISO\A3_Landscape_TD.svg')
OUT_SVG = r'D:\Upwork-demos\robot-arm-6dof\arm_drawing.svg'
OUT_PDF = r'D:\Upwork-demos\robot-arm-6dof\arm_drawing.pdf'
S  = 0.13          # ortho-view scale (1:7.7)
SI = 0.11          # isometric scale

doc = App.getDocument(DOCNAME) if DOCNAME in App.listDocuments() else App.newDocument(DOCNAME)
App.setActiveDocument(DOCNAME)

# ---- source compound ----------------------------------------------------
src = doc.getObject('ArmCompound')
if src is None:
    src = doc.addObject('Part::Feature', 'ArmCompound')
src.Shape = Part.makeCompound(list(robot_arm.parts.values()))
src.Visibility = False

# ---- wipe old views / dims / labels, KEEP page + template ---------------
KILL = ('TechDraw::DrawViewPart', 'TechDraw::DrawProjGroup',
        'TechDraw::DrawProjGroupItem', 'TechDraw::DrawViewDimension',
        'TechDraw::DrawViewAnnotation')
kill_names = []
for o in list(doc.Objects):
    try:
        if o.TypeId in KILL:
            kill_names.append(o.Name)
    except Exception:
        pass
for n in kill_names:                     # remove by name; children may already be gone
    if doc.getObject(n) is not None:
        try: doc.removeObject(n)
        except Exception: pass
doc.recompute()

# ---- page + template (reuse if present) ---------------------------------
page = doc.getObject('RA_Page')
if page is None:
    page = doc.addObject('TechDraw::DrawPage', 'RA_Page')
tmpl = doc.getObject('RA_Template')
if tmpl is None:
    tmpl = doc.addObject('TechDraw::DrawSVGTemplate', 'RA_Template')
    tmpl.Template = TMPL
page.Template = tmpl

# ---- helper -------------------------------------------------------------
def view(name, direction, xdir, scale, x, y):
    v = doc.addObject('TechDraw::DrawViewPart', name)
    page.addView(v)
    v.Source = [src]
    v.Direction = App.Vector(*direction)
    v.XDirection = App.Vector(*xdir)
    v.ScaleType = u'Custom'
    v.Scale = scale
    v.X, v.Y = float(x), float(y)
    return v

def label(txt, x, y):
    a = doc.addObject('TechDraw::DrawViewAnnotation', 'lbl_' + txt.replace(' ', ''))
    page.addView(a)
    a.Text = [txt]
    a.X, a.Y = float(x), float(y)
    try: a.TextSize = 4.5
    except Exception: pass
    return a

# ---- four views (A3 = 420 x 297, origin bottom-left) --------------------
#  Front  : look along -Y  -> X-Z silhouette (reach + height)
#  Top    : look from +Z   -> X-Y footprint
#  Right  : look from +X   -> Y-Z silhouette
#  Iso    : look from +X,-Y,+Z (matches the hero render)
view('RA_Front', (0, -1, 0), (1, 0, 0), S,  95, 200)
view('RA_Top',   (0,  0, 1), (1, 0, 0), S,  95, 105)
view('RA_Right', (1,  0, 0), (0, 1, 0), S, 225, 200)
view('RA_Iso',   (1, -1, 1), (1, 1, 0), SI, 322, 198)

doc.recompute()

label('FRONT',     95, 158)
label('TOP',       95,  60)
label('RIGHT',    225, 158)
label('ISOMETRIC', 322, 150)
doc.recompute()

# ---- title block --------------------------------------------------------
fields = {
    'FC-Title':      '6-DOF Robotic Arm',
    'Subtitle':      'DH-parametric assembly',
    'AuthorName':    'Wang Wei',
    'drawing_number':'RA-6DOF-001',
    'scale':         'as noted',
    'CreationDate':  '2026-06-17',
    'SheetNumber':   '1 / 1',
    'copyright':     'Portfolio demo - free for commercial use',
}
et = tmpl.EditableTexts
for k, v in fields.items():
    if k in et:
        et[k] = v
tmpl.EditableTexts = et
doc.recompute()

# ---- export -------------------------------------------------------------
try:
    TechDrawGui.exportPageAsSvg(page, OUT_SVG); print('SVG ->', OUT_SVG)
    TechDrawGui.exportPageAsPdf(page, OUT_PDF); print('PDF ->', OUT_PDF)
except Exception as e:
    print('export err:', e)
print('TECHDRAW BUILD2 DONE')
