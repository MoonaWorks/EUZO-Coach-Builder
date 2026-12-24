import os
from rtbase import *

v=root/'vehicle/bus/fusoace25';A=v/'accessory'
def get(n):
 return M(next((v/'cabin' if n in ['cab','doors','wind'] else v/'chassis' if n=='chs' else A/n).glob(n+'*.pmg' if n in ['cab','doors','wind','chs'] else '*.pmg')))
def box(p):return np.round(np.r_[p.min(0),p.max(0)]*1000).astype(int)
def report(n):
 a=get(n);print(n,a.h[:6])
 for i,p in enumerate(a.p):
  x=a.x(i);print(i,p[1],p[4],*box(x))
def token(t):
 s=''
 while t:s+='\0'+' ' if False else '\0' if not t%38 else '0123456789abcdefghijklmnopqrstuvwxyz_'[t%38-1];t//=38
 return s
def loc(a):
 for j in range(a.h[5]):
  t,*p=struct.unpack_from('<Q3f',a.d,a.h[20]+44*j);print(j,token(t),*np.round(p,3))
from math import sin,cos,pi
bo=np.array([0,.48025,-5.636184]);lo=np.array([0,.7311,-5.6021]);go=np.array([0,.612518,-5.691001])
def skin(x,y):
 return -5.697+.058*x*x+.115*(abs(x)/1.2)**8+.115*max(0,y-.94)+.048*np.exp(-((y-.345)/.088)**2)
ang=.245
def rot(s):
 c=cos(ang);t=sin(ang)*s;return np.array([[c,0,-t],[0,1,0],[t,0,c]])
def move(p,s):
 ctr=np.array([1.04*s,0,0]);return (p-ctr)@rot(s).T+ctr+[-.015*s,0,.061]
lamp=get('f_light')
def pts(i):
 p=lamp.x(i);return move(p[p[:,0]>0],1)+lo
def hull(p):
 def half(seq):
  h=[]
  for a in seq:
   while len(h)>1 and np.cross(h[-1][:2]-h[-2][:2],a[:2]-h[-1][:2])<=0:h.pop()
   h.append(a)
  return h[:-1]
 a=sorted(p,key=lambda x:(x[0],x[1]))
 return np.array(half(a)+half(a[::-1]))
import rtbase as base,re
base.out=out
def edit(n):return Edit(get(n).q)
def save(a):
 a.save()
 q=out/path(a.q)
 if q.with_suffix('.pmd').exists() and q.with_suffix('.pmd').read_bytes()==a.md:raise AssertionError
def oriented(a,i,t,n):
 p,q,r=[a.pos(i,k) for k in t]
 cross=np.cross(q-p,r-p)
 if np.linalg.norm(cross)>1e-11:a.faces[i].append(t if cross@n<0 else t[::-1])
def quad(a,i,t,n):
 oriented(a,i,t[:3],n);oriented(a,i,[t[0],t[2],t[3]],n)
def unit(p):return p/np.linalg.norm(p)
def data(i,m,k):
 a=m.p[i];b=m.rows[i][k];z=np.frombuffer(b,'f4').astype(float);z[(a[19]-a[16])//4]=0
 return np.r_[z,list(b[a[19]-a[16]:a[19]-a[16]+4])]
def row(i,m,z):
 a=m.parts[i];b=bytearray(z[:-4].astype('f4').tobytes());o=a[19]-a[16];b[o:o+4]=bytes(np.rint(z[-4:]).astype('u1'));return b
def pack(m,i,p,n,uv,c=128):
 a=m.parts[i];n=unit(n);b=struct.pack('<6f',*p,*n)
 if a[21]>=0:
  tang=unit(np.cross([0,1,0],n));b+=struct.pack('<4f',*tang,1)
 return b+bytes([c,c,c,255])+struct.pack('<%df'%len(uv),*uv)
def split(poly,fn):
 neg=[];pos=[]
 for a,b in zip(poly,poly[1:]+poly[:1]):
  x,y=fn(a),fn(b)
  if x<=0:neg.append(a)
  if x>=0:pos.append(a)
  if x*y<0:
   z=(a*y-b*x)/(y-x);neg.append(z);pos.append(z)
 return neg,pos
def partition(poly,planes):
 outside=[]
 for fn in planes:
  if not poly:break
  poly,rem=split(poly,fn)
  if len(rem)>2:outside.append(rem)
 return outside,poly
