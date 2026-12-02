import sys, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy
sys.path.insert(0, ".")
import make_drawing
doc = make_drawing.main("/tmp/_preview.dxf", korean_font="NanumGothic.ttf")
fig = plt.figure(figsize=(16.5, 12.5))
ax = fig.add_axes([0, 0, 1, 1])
cfg = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.BLACK,
                    min_lineweight=0.15, lineweight_scaling=1.2)
Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_layout(doc.modelspace())
for out in sys.argv[1:]:
    fig.savefig(out, dpi=150 if out.endswith(".png") else None)
