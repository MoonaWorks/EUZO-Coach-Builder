from models import *
from latebase import Edit
import math
def unit(x):return x/np.linalg.norm(x)
a=model(-1,0);f=a.q
def acc(n):
 q,=(roots[-1]/'accessory'/n).glob('*.pmg')
 return M(q)
m=Edit(f)
p=a.x(6);t=a.t(6);x,y,z=p[t].mean(1).T
l=(x>1.21)&(abs(y-.501)<.036)&(abs(z-2.094)<.10)
assert l.sum()==200
from collections import Counter
c=Counter(tuple(sorted((i,j))) for tri in t[l] for i,j in zip(tri,np.roll(tri,1)))
ids=np.unique([q for q,n in c.items() if n==1])
print(len(ids),len(np.unique(p[ids],axis=0)),len(set(ids)-set(t[~l].flatten())))
uv=a.x(6,18,6)[:,2:4]
print(uv[ids].min(0),uv[ids].max(0))
print('roof')
for g,i,v in groups(a,12,0):
 if abs(v.mean(0)[0])>1 and v.mean(0)[2]<-5 and v.mean(0)[1]>3.2:
  u=a.x(12,18,4)[i];print(u[u[:,2]<.8].min(0),u[u[:,2]<.8].max(0))
r=p[ids,1:];ids=ids[np.argsort(np.arctan2(r[:,1]-2.094,r[:,0]-.501))]
from functools import lru_cache
@lru_cache(None)
def tri(i,j):
 if j==i+1:return 0,[]
 choices=[]
 for h in range(i+1,j):
  q=ids[[i,h,j]];v=p[q];area=np.cross(v[1]-v[0],v[2]-v[0])[0]
  if area<1e-6:continue
  q=q[::-1];w=uv[q]
  if np.linalg.det(w[1:]-w[0])<=0:continue
  b,d=tri(i,h);e,g=tri(h,j)
  choices.append((b+e+np.sum((v-np.roll(v,1,0))**2)/area,d+g+[q.tolist()]))
 return min(choices,default=(float('inf'),[]))
cost,new=tri(0,len(ids)-1);assert len(new)==38
m.faces[6]=t[~l].tolist()+new
drop=next(g for g,i,v in groups(a,8,0) if np.linalg.norm(v.mean(0)-[1.23,.501,2.094])<.02)
assert len(drop)==72
m.faces[8]=np.delete(a.t(8),drop,axis=0).tolist()
for g,i,v in groups(a,12,0):
 if abs(v.mean(0)[0])>1 and v.mean(0)[2]<-5 and v.mean(0)[1]>3.2:
  for j in i:
   u=a.x(12,18,4)[j]
   if u[2]<.8:
    center=np.array([1.187781,.402199,.68457,.060538])
    row=bytearray(m.rows[12][j]);struct.pack_into('<4f',row,44,*(center+.66*(u-center)));m.rows[12][j]=bytes(row)
m.save()
b=acc('f_light');data=bytearray(b.d);v=b.x(0,18,4)
for j in np.where(v[:,0]>4)[0]:
 u=v[j].copy();u[[0,2]]-=4-int(b.x(0)[j,0]>0)
 struct.pack_into('<4f',data,b.p[0,18]+j*b.p[0,15],*u)
put(path(b.q),data)
for src in [a,b]:
 d=M.__new__(M);d.d=(out/path(src.q)).read_bytes();d.h=np.frombuffer(d.d,'i4',28);d.p=np.frombuffer(d.d,'i4',d.h[1]*25,d.h[21]).reshape(-1,25)
 for k in range(len(d.p)):
  assert d.t(k).max()<len(d.x(k))
  if k not in ([6,8,12] if src==a else [0]):assert np.array_equal(attr(d,k),attr(src,k)) and np.array_equal(d.t(k),src.t(k))
 print(src.q.name,d.p[:,1].sum()-src.p[:,1].sum(),(d.p[:,0].sum()-src.p[:,0].sum())//3)
