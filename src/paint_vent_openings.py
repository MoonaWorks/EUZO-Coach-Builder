"""Fit the roof vent openings."""
import argparse
from pathlib import Path
import struct
import numpy as np
from pmg import M,groups,attr


def remove(m,i,k):
 f=m.t(k);p=m.x(k);v=p[f];x,y,z=v.mean(1).T
 mask=np.zeros(len(x),bool)
 if i==0 and k in [12,1]:
  for g,ids,q in groups(m,k,i):
   X,Y,Z=q.mean(0)
   if abs(X)>1.24 and .81<Y<.87 and (abs(Z-6)<.021 or k==12 and min(abs(Z-4.067),abs(Z-5.855))<.023):mask[g]=True
  assert sum(mask)==(1136 if k==12 else 40)
 if (i,k) in [(0,16),(4,1),(4,4),(5,16)]:
  for g,ids,q in groups(m,k,i):
   X,Y,Z=q.mean(0)
   if len(g)==2 and 1.15<abs(X)<1.2 and 3.04<Y<3.13 and min(abs(Z-z0) for z0 in [-2.337,-.539,1.262,3.061,4.679])<.005:mask[g]=True
  assert sum(mask)=={(0,16):20,(4,1):40,(4,4):40,(5,16):60}[i,k]
 if i==0 and k in [6,17,21]:
  mask=(abs(x)>.738)&(abs(x)<.76)&(y>3.54)&(y<3.715)&(z>-3.002)&(z<.257)
  assert sum(mask)=={6:24,17:20,21:4}[k]
 new=f[~mask]
 if i==0 and k==6:
  for side in [1,-1]:
   ids=np.unique(f[mask&(x*side>0)])
   j=[ids[np.argmin((p[ids,1]-h)**2+(p[ids,2]-l)**2)] for h,l in [(3.53671,-3.002),(3.53671,.257),(3.716,.257),(3.716,-3.002)]]
   for t in [[j[0],j[1],j[2]],[j[0],j[2],j[3]]]:
    if side<0:t.reverse()
    q=p[t];assert np.cross(q[2]-q[0],q[1]-q[0])[0]*side>0
    u=m.x(k,18,6)[t,2:4];assert np.linalg.det(u[1:]-u[0])>0
    new=np.vstack((new,t))
 used=np.ones(len(p),bool);used[f[mask].flatten()]=False;used[new.flatten()]=True
 return attr(m,k)[used].tobytes(),((np.cumsum(used)-1)[new]).astype('<u2').tobytes(),new
def apply(source,destination):
 i=0
 m=M(source,md=b'');a=m.h;parts=m.p.copy();off0=int(a[20]);loc=m.d[off0:a[21]]
 if i==0:loc=b''.join(loc[j*44:j*44+44] for j in range(a[5]) if j not in [2,3,6,7,23,24,25,26])
 hdr=bytearray(m.d[:off0]+loc+m.d[a[21]:a[24]])
 h=np.frombuffer(hdr,'i4',28);h[5]=len(loc)//44;h[[21,22,24]]-=a[21]-off0-len(loc)
 if i==0:struct.pack_into('<i',hdr,128,int(h[5]))
 vp=bytearray();ip=bytearray();expected=[]
 for k,part in enumerate(parts):
  d,t,orig=remove(m,i,k);expected.append(orig)
  part[0]=len(t)//2;part[1]=len(d)//part[15];part[24]=len(ip)
  shift=len(hdr)+len(vp)-part[16]
  for j in range(16,24):
   if part[j]>=0:part[j]+=shift
  vp+=d;ip+=t;ip+=bytes(-len(ip)%4)
 h[25:28]=len(vp),len(vp)+len(hdr),len(ip);parts[:,24]+=h[26]
 hdr[h[21]:h[22]]=parts.tobytes()
 out=destination;out.parent.mkdir(parents=True,exist_ok=True)
 with out.open('xb') as stream:stream.write(hdr+vp+ip)
 b=M.__new__(M);b.d=out.read_bytes();b.h=np.frombuffer(b.d,'i4',28);b.p=np.frombuffer(b.d,'i4',b.h[1]*25,b.h[21]).reshape(-1,25)
 for k,t in enumerate(expected):
  assert len(t)>0 and b.t(k).max()<b.p[k,1] and np.array_equal(attr(m,k)[t],attr(b,k)[b.t(k)]),k
 assert b.d[h[22]:h[24]]==m.d[a[22]:a[24]]
 print(i,parts[:,1].sum(),parts[:,0].sum()//3,h[5])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('generated_cab',type=Path)
    p.add_argument('new_cab',type=Path)
    args=p.parse_args()
    apply(args.generated_cab,args.new_cab)
