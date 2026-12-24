import os
import sys,hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'man_base'))
from mesh import *
door='vehicle/bus/man_lions_uk/cabin/doors_121h4_uk.pmg'
def door_plan(q):
 b,h,P=geom(q)
 assert len(P)==15 and len(refs(q))==14 and h[2]==1
 def choose(count,layers):
  i,=[i for i,p in enumerate(P) if p[0]==count*3 and p[3]==layers]
  return i
 paint=choose(114,3);frame=choose(997,1);shadow=choose(387,0)
 paired=[i for i,p in enumerate(P) if sum(P[:,4]==p[4])==2]
 assert len(paired)==2 and sorted(P[paired,0])==[156,750]
 def silver():
  a=[i for i,p in enumerate(P) if p[0]==180 and arr(b,p,16,3)[:,1].mean()<1]
  j,=a
  return j
 for p in P:
  t=tri(b,p);z=arr(b,p,16,3)[t,2]
  assert not ((z.min(1)<-2)&(z.max(1)>=-2)).any()
  t=t[z.max(1)<-2];assert len(t)
  if p[22]>=0:
   ids,w=[np.ndarray((p[1],4),'u1',b,p[j],(p[15],1))[t] for j in (22,23)]
   assert not set(ids[w>0]).intersection(range(1,6))
 p=P[paint];t=tri(b,p)
 for j in [0,2,4]:
  a=arr(b,p,18,6)[t,j:j+2].astype(float)
  assert np.all(np.linalg.det(a[:,1:]-a[:,:1])<-1e-12) and not collision(a,a,True)
  if j:assert a.min()>=0 and a.max()<=1
 return dict(paint=paint,frame=frame,shadow=shadow,side=choose(124,1),rail_skip=[choose(708,1),*paired,silver(),choose(734,1)],materials=P[:,4].tolist(),part_offset=int(h[19]+8))
