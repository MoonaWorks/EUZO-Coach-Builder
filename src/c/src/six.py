from guard import *
import re
root=Path(os.environ.get('BUILD_INPUT','work/s5'))
v=root/'vehicle/bus/fusoace25';f=v/'cabin/cab_121h4_uk.pmg'
u=stock
s=u/'vehicle/bus/man_lions_24/accessory'
B=s/'r_bumper/standard_paint.pmg';L=s/'r_light/standard.pmg';A=v/'accessory/r_panel/standard.pmg'
class M:
 def __init__(self,q):
  self.q=q;self.d=q.read_bytes();self.md=(q.with_suffix('.pmd') if q.with_suffix('.pmd').exists() else root/q.relative_to('work/delta6b').with_suffix('.pmd')).read_bytes();self.h=np.frombuffer(self.d,'i4',28);self.p=np.frombuffer(self.d,'i4',self.h[1]*25,self.h[21]).reshape(-1,25)
 def x(self,i,j=16,n=3):
  a=self.p[i];return np.ndarray((a[1],n),'f4',self.d,a[j],(a[15],4))
 def t(self,i):
  a=self.p[i];return np.frombuffer(self.d,'u2',a[0],a[24]).reshape(-1,3)
 def mat(self,j):
  path=self.md[struct.unpack_from('<i',self.md,struct.unpack_from('<i',self.md,56)[0]+4*j)[0]:].split(b'\0')[0][1:].decode()
  return (root/path if (root/path).exists() else u/path).read_text()

