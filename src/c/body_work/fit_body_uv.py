import os,sys
from pathlib import Path
os.environ['BUILD_INPUT']='work/all10b'
from shape_body import *
import body_uv as qc
from door_uv_layout import fast_uv
qc.collision=fast_uv
body_mesh.out=Path('work/fit_body_uv');body_mesh.out.mkdir()
atlas=qc.Atlas()
for q in [f,v/'cabin/doors_121h4_uk.pmg',*(v/'interior/model'/n for n in ['anim_uk.pmg','standard_121h4_int_uk.pmg','standard_121h4_uk.pmg'])]:
 m=Edit(q);old=M(Path('work/assembled9')/path(q))
 assert m.h[3]==old.h[3] and m.d[m.h[18]:m.h[19]]==old.d[old.h[18]:old.h[19]]
 for i,p in enumerate(m.p):
  if p[3]==0:continue
  if i<len(old.p) and p[1]==old.p[i,1] and m.d[p[16]:p[16]+p[15]*p[1]]==old.d[old.p[i,16]:old.p[i,16]+p[15]*p[1]]:continue
  qc.repair(m,i,atlas,old)
 m.save()
 b,h,P=geom(body_mesh.out/path(q))
 for i,p in enumerate(P):
  assert np.array_equal(arr(b,p,16,3)[tri(b,p)],m.x(i)[m.t(i)])
  for j in (22,23):
   if p[j]>=0:
    a=np.ndarray((p[1],4),'u1',b,p[j],(p[15],1))[tri(b,p)]
    y=np.ndarray((m.p[i,1],4),'u1',m.d,m.p[i,j],(p[15],1))[m.t(i)]
    assert np.array_equal(a,y)

