from pathlib import Path
import numpy as np,struct,re
from guard import stock
root=Path('work/delta')
v=root/'vehicle/bus/fusoace25'
f=v/'cabin/cab_121h4_uk.pmg'
d=bytearray((Path('work/test')/f.relative_to(root)).read_bytes())
h=np.frombuffer(d,'<i4',28)
P=np.frombuffer(d,'i4',25*h[1],h[21]).reshape(-1,25)
def arr(i,j=16,n=3):
 a=P[i];return np.ndarray((a[1],n),'f4',d,a[j],(a[15],4))
def tri(i):return np.frombuffer(d,'u2',P[i,0],P[i,24]).reshape(-1,3)
def groups(i):
 t=tri(i);x=arr(i);adj={}
 for j,face in enumerate(t):
  for k in face:adj.setdefault(k,[]).append(j)
 unseen=set(range(len(t)))
 while unseen:
  queue=[unseen.pop()]
  for j in queue:
   for k in t[j]:
    for l in adj[k]:
     if l in unseen:unseen.remove(l);queue.append(l)
  yield np.array(sorted(queue))


