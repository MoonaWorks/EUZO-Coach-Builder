from pathlib import Path
import sys,os
w=Path(sys.argv[1]);os.environ['BUILD_INPUT']=str(w/'final11')
from shape_body import *
import front_paint_uv as qc
from door_uv_layout import fast_uv
from merge import merge
qc.collision=fast_uv
body_mesh.out=w/sys.argv[2];body_mesh.out.mkdir()
atlas=qc.Atlas()
for key,i in [('accessory/f_bumper',0),('cabin',6)]:
 q,=(v/key).glob('cab*.pmg' if i==6 else '*.pmg')
 old=(w/'tenB'/path(q) if i==6 else stock/path(q).replace('fusoace25','man_lions_24'))
 m=Edit(q);qc.repair(m,i,atlas,M(old));m.save()
 dest=body_mesh.out/path(q);b,h,P=geom(dest)
 assert b[h[18]:h[21]]==m.d[m.h[18]:m.h[21]]
 assert np.array_equal(P[:,4],m.p[:,4])
 if dest.with_suffix('.pmd').exists():assert refs(dest)==refs(q)
 for j,p in enumerate(P):assert np.array_equal(arr(b,p,16,3)[tri(b,p)],m.x(j)[m.t(j)])
merge(w/('result'+sys.argv[2]),root,body_mesh.out)
