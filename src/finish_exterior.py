from pathlib import Path
from model_locators import locator_hooks
import finish_lights_and_roof,restore_vent_surfaces,smooth_lamp_cover,align_roof_paint_uv,fit_roof_and_windscreen,fit_roof_joints,join_bumper_and_rear_panel,json
from restore_vent_surfaces import CAB
from build_paint_geometry import L
class Layers:
 def __init__(self,*roots):self.roots=list(roots)
 def __truediv__(self,k):
  return next(p/k for p in reversed(self.roots) if (p/k).is_file())
 def resolve(self):return self.roots[0].resolve()
def finish(source,d,out):
 out.mkdir()
 layers=Layers(source,d/'work/eleven',d/'12a',d/'turnfix',d/'17')
 for n in ('lights','vents','roof_uv','windscreen','roof_joints','rear_panel'):
  target=out/n
  if n=='lights':finish_lights_and_roof.apply(layers,target)
  elif n=='vents':restore_vent_surfaces.apply(layers,d/'14s'/CAB,target)
  elif n=='roof_uv':align_roof_paint_uv.apply(layers/CAB,target/CAB)
  elif n=='windscreen':fit_roof_and_windscreen.apply(layers,target)
  elif n=='roof_joints':fit_roof_joints.apply(layers,target)
  else:join_bumper_and_rear_panel.run(layers,target)
  layers.roots.append(target)
 result={key:(layers/key).read_bytes() for key in json.loads(Path(__file__).with_name('exterior_models.json').read_bytes())}
 if locator_hooks(result[CAB.as_posix()])[21]!=('light_blsl',None):raise ValueError('Fixed flare')
 smooth_lamp_cover.apply(out/"lights"/finish_lights_and_roof.LIGHT,out/'lamp.pmg')
 result[finish_lights_and_roof.LIGHT.as_posix()]=(out/'lamp.pmg').read_bytes()
 return result
