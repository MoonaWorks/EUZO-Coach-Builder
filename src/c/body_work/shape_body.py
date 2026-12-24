from pathlib import Path
import sys,os
src=Path(__file__).resolve().parents[1]/'src'
sys.path.insert(0,str(src))
from body_mesh import *
import body_mesh
def classify(m):
 t=m.t(0);x=m.x(0);n=m.x(0,17);z=x[:,2]
 inner=(n[:,2]>.98)&(z>z.max()-.001)
 faces=inner[t].all(1)
 graph={}
 for a,b,c in t[faces]:
  for i in [a,b,c]:graph.setdefault(i,set()).update([a,b,c])
 unseen=set(graph); ids=set()
 while unseen:
  q=[unseen.pop()]
  for i in q:
   add=graph[i]&unseen;q.extend(add);unseen-=add
  pos=x[q]
  if pos[:,1].min()<.6-.67833<pos[:,1].max() and abs(pos[:,0]).max()>1.19:
   ids.update(q)
 assert ids and min(x[list(ids),0])<-1.19 and max(x[list(ids),0])>1.19
 return set(np.flatnonzero(np.isin(t,list(ids)).all(1)))
def run(name,folder):
 code=(src/name).read_text(encoding='utf-8-sig')
 body_mesh.out=folder;folder.mkdir()
 code=code.replace("body_mesh.out=Path('work/revised6');body_mesh.out.mkdir()","")
 code=code.replace('def trim_region(m,i,kind):','def trim_region(m,i,kind):\n inner=classify(m) if m is bum else set()')
 code=code.replace('for face in m.t(i):','for face_id,face in enumerate(m.t(i)):')
 code=code.replace('adjust(m,z.copy())','z if face_id in inner else adjust(m,z.copy())')
 code=code.replace('for m in [light,bum,cab,hatch]:m.save()', 'for m in [cab]:m.save()')
 code=code.replace('for m in [light,bum,hatch]:m.save()', 'for m in [light,bum,hatch]:m.save()')
 code=code.replace('for m in [cab]:m.save()', 'repair(cab,6,atlas);repair(cab,11,atlas);cab.save()')
 code=code.replace('for m in [light,bum,hatch]:m.save()', 'join(bum,bt,seam);repair(bum,0,atlas);repair(bum,2,atlas);repair(hatch,0,atlas)\nfor m in [light,bum,hatch]:m.save()')
 exec(compile(code,name,'exec'),dict(globals(),__name__='embedded'))
if __name__=='__main__':
 from join_body_panels import join
 from body_uv import Atlas,repair
 atlas=Atlas()
 base=Path(sys.argv[1]);base.mkdir()
 run('shape_cab.py',base/'body')
 run('shape_accessories.py',base/'access')

