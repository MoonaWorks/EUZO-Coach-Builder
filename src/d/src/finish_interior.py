from models import *
from latebase import Edit
import math
def unit(x):return x/np.linalg.norm(x)
a=model(-1,0);f=a.q
def acc(n):
 q,=(roots[-1]/'accessory'/n).glob('*.pmg')
 return M(q)
b=acc('s_badge')
pool=a.d[a.h[22]:a.h[24]]+b'flare.vehicle.lp\0'
pool+=bytes(-len(pool)%4)
donor=M(u/'vehicle/bus/man_lions_24/cabin/cab_121h4.pmg')
e=Edit(b.q)
for j,p in enumerate(b.x(0)):
 row=bytearray(e.rows[0][j]);dy=2.21273-2.156399-float(b.x(0)[:,1].min())
 struct.pack_into('<f',row,4,p[1]+dy)
 if p[2]<-.65:
  dz=min(-.002,-4.0035+.126*(p[1]-.0366)+3.327166+.66383)
  struct.pack_into('<f',row,8,p[2]+dz)
  u,v=b.x(0,18,2)[j]
  if abs(u)<.02:struct.pack_into('<f',row,28,u+dz)
 e.rows[0][j]=bytes(row)
e.save()
m=Edit(f);m.pool=pool
def lamp(name,xyz,q,hook):
 token=sum('_0123456789abcdefghijklmnopqrstuvwxyz'.index(c)*38**j for j,c in enumerate(name))
 m.loc+=struct.pack('<Q8fi',token,*xyz,1,*unit(np.array(q)),pool.index(hook+b'\0'))
k=m.extra(donor.p[12],ref(donor,12))
assert m.parts[k][15]==60
def cells(layer):
 dim=np.array([1024,512]);grid=np.zeros(dim[::-1],bool)
 for path0 in root.rglob('*.pmg'):
  a=M(path0)
  for i,r in enumerate(a.p):
   if r[3]!=3:continue
   z=a.x(i,18,6)[a.t(i),layer:layer+2]
   lo=np.maximum(0,np.floor(z.min(1)*dim).astype(int)-1);hi=np.ceil(z.max(1)*dim).astype(int)+1
   for (j,k),(r0,s) in zip(lo,hi):grid[k:s,j:r0]=1
 for y in range(4,487,16):
  for x0 in range(4,999,16):
   if not grid[y:y+16,x0:x0+16].any():yield np.array([x0+1,y+1])/dim
g1=cells(2);g2=cells(4)
for s in [-1,1]:
 lamp('lp17'+str(s+2),(.105*s,.738,6.41),(.835,-.55,0,0),b'flare.vehicle.lp')
 lamp('side17'+str(s+2),(1.269*s,.545,2.078),(.707,-.655,-.267*s,0),b'flare.vehicle.parkl')
 def quad(points,n,lens=False):
  r=[];n=unit(np.array(n,float));tan=unit(np.cross(n,[0,1,0] if abs(n[1])<.9 else [1,0,0]))
  if not lens:spot,spot2=next(g1),next(g2)
  for i,(x,y,z) in enumerate(points):
   if lens:
    u,v=[(0,0),(1,0),(1,1),(0,1)][i];uv=[1.034+.028*u,.458+.018*v,.970+.007*u,.437+.01*v]
   else:
    if i==0:points=np.array(points)*[s,1,1]
    delta=np.array([x*s,y,z])-points[0]
    tu=unit(np.subtract(points[1],points[0]));tv=np.cross(tu,n)
    coords=np.subtract(points,points[0])@np.stack([tu,tv],1)
    a0,b0=delta@np.stack([tu,tv],1)-coords.min(0)
    u,v=spot+np.array([a0*.05286,b0*.10572])
    w0,w1=spot2+np.array([a0*.05286,b0*.10572])
    tan=tu
    uv=[76.86*u,1.703-38.43*v,u,v,w0,w1]

   r.append(m.add(k if lens else 6,struct.pack('<10f4B',x*s,y,z,*n,*tan,-1,110,110,110,255)+struct.pack('<%df'%len(uv),*uv)))
  part=k if lens else 6
  if np.cross(m.pos(part,r[1])-m.pos(part,r[0]),m.pos(part,r[2])-m.pos(part,r[0]))@n>0:r.reverse()
  m.faces[part].extend([r[:3],[r[0],r[2],r[3]]])
 def line(x,y):return [(x,y,1.988),(x,y,2.168)]
 A=line(1.24,.596);C=line(1.269,.586);E=line(1.269,.565);F=line(1.24,.553)
 quad(A+C[::-1],[.01*s,.029,0]);quad(C+E[::-1],[s,0,0]);quad(E+F[::-1],[.012*s,-.029,0],True)
 for j in [0,1]:quad([p[j] for p in (A,C,E,F)],[0,0,2*j-1])
m.save()



