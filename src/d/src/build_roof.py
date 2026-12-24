import sys,json,tempfile
from pathlib import Path
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from pmg import *
from quality import validate,painted
from shape_roof import build
from fit_roof_edges import fix
import bpy
if not __debug__:raise RuntimeError("Assertions required")
import os
root=Path(os.environ['PHASE_IN']);out=Path(os.environ['PHASE_OUT'])
stock=Path(os.environ['STOCK'])
cab=root/'vehicle/bus/fusoace25/cabin/cab_121h4_uk.pmg'
a=M(cab)
work=Path(tempfile.mkdtemp(prefix='roof-',dir=out.parent))
print(work.name,bpy.app.version_string,np.__version__,flush=True)
marks=build(a,work/'first.pmg')
b=M(work/'first.pmg',a.md)
print(stats(b),flush=True)
new0=len(a.t(6))-1212
paints=list(painted(root,stock))
def paint():return iter(paints)
from cover import pack_cover
b=pack_cover(a,b,paint,new0,marks,work/'packed.pmg')
validate(a,b,paint,new0)
r,gap=fix(a,b,work/'fixed.pmg',M(cab.with_name('windscreen_uk.pmg')),paint,new0)
print(stats(r),flush=True)

from quality import roof_metrics,audit_final
assert marks['rear_panel']==new0 and marks['end']==len(b.t(6))
marks['return_strips']=marks.pop('end')
marks['end']=len(r.t(6))
regions={key:roof_metrics(r,start,stop) for (key,start),stop in zip(marks.items(),list(marks.values())[1:])}
audit=audit_final(b,r,paint,new0)
counts=[stats(x) for x in (a,b,r)]
report=dict(uv=audit,blender=bpy.app.version_string,numpy=np.__version__,counts=counts,
    delta=np.diff(counts,axis=0).tolist(),
    retained_paint_faces=new0,paint_pieces=len(paints),min_clearance_m=gap,regions=regions)
(work/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
assert all(not any(v for k,v in item.items() if k!='faces') for item in regions.values())
print('PASS',work.name)


q=out/cab.relative_to(root);q.parent.mkdir(parents=True)
with q.open('xb') as fp:fp.write((work/'fixed.pmg').read_bytes())
(out.parent/'roof-metrics.json').write_text(json.dumps(report,indent=1))
