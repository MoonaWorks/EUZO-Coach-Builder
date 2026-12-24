import sys,os
from pathlib import Path
os.environ['BUILD_INPUT']='work/tenB'
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'src'))
from body_mesh import *
import body_mesh
dst=Path('work/frB');fix=Path('work/hotB');fix.mkdir()
A=Path('vehicle/bus/fusoace25/accessory')
def write(rel,raw):
 q=fix/rel;q.parent.mkdir(exist_ok=True,parents=True);q.write_bytes(raw)
for q in dst.rglob('*'):
 if q.suffix=='.tobj' or q.suffix=='.mat' and b'face_base' in q.read_bytes():
  raw=q.read_bytes().replace(b'\\',b'/');write(q.relative_to(dst),raw)
  if q.suffix=='.mat':lamp='/'+q.relative_to(dst).as_posix()
off=dict(badge=(.976849,-5.684879),logo=(.711428,-5.691001),intake_cab=(.612518,-5.691001),intake_bar=(1.067674,-5.665009),wnd_frame=(1.240863,-5.61296),bumper=(.48025,-5.636184),light=(.7311,-5.6021))
def origin(n):return np.array([0,*off[n]])

for n in ['badge','logo','intake_bar','intake_cab','light','bumper']:
 q=next((dst/A/('f_'+n)).glob('*.pmg'));m=M(q);raw=bytearray(m.d)
 for i,a in enumerate(m.p):
  t=np.frombuffer(raw,'u2',a[0],a[24]).reshape(-1,3)
  if n=='bumper' and i>=4:continue
  if n=='bumper' and i==0:
   org=M(u/'vehicle/bus/man_lions_24/accessory/f_bumper/standard_paint.pmg')
   cent=org.x(0)[org.t(0)].mean(1)+origin(n)
   t=t[((abs(cent[:,0])>1.175)|(cent[:,2]>-5.31)).sum():]
  t[:]=t[:,::-1].copy()
  a1,b1,c1=m.x(i)[t].transpose(1,0,2)
  dot=(np.cross(b1-a1,c1-a1)*m.x(i,17)[t].mean(1)).sum(1)
  print(n,i,len(t),sum(dot>=0))
 write(q.relative_to(dst),raw)
m=M(f);raw=bytearray((dst/path(f)).read_bytes());idx=m.h[20]+44*29+40
assert raw[m.h[22]+struct.unpack_from('<i',raw,idx)[0]:][:24]==b'flare.vehicle.lblinkerl\0'
struct.pack_into('<i',raw,idx,-1);write(f.relative_to(root),raw)
door=v/'cabin/doors_121h4_uk.pmg';m=M(door);lampid,=[i for i,a0 in enumerate(m.p) if a0[3]==2 and a0[0]==458*3];raw=bytearray(m.d);a=m.p[lampid];ref=materialref(m,a[4]).encode()
assert len(ref)==len(lamp) and m.md.count(ref)==1
for j,(x,y,z) in enumerate(m.x(lampid)):
 assert raw[a[22]+j*a[15]:a[22]+j*a[15]+8][0]==10 and raw[a[23]+j*a[15]]==255
 struct.pack_into('<2f',raw,a[18]+j*a[15],.4375+.45*(z+4.694),.5-6*(y-.589))
write(door.relative_to(root),raw);write(door.relative_to(root).with_suffix('.pmd'),m.md.replace(ref,lamp.encode()))



