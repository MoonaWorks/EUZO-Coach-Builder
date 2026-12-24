import numpy as np
def fast_uv(u,v,skip=False):
 if not len(u) or not len(v):return []
 x=u if skip else np.concatenate([u,v])
 # 2D interval buckets, avoiding the central all-pairs allocation.
 from collections import defaultdict
 lo=x.min(1);hi=x.max(1);grid=np.maximum(np.ptp(x,axis=(0,1))/160,1e-6)
 cells=defaultdict(list);src=range(len(u)) if skip else range(len(u),len(x))
 def tiles(i):
  a,b=np.floor(lo[i]/grid).astype(int);c,d=np.floor(hi[i]/grid).astype(int)
  return ((j,k) for j in range(a,c+1) for k in range(b,d+1))
 for i in src:
  for z in tiles(i):cells[z].append(i)
 aa=[];bb=[]
 for i in range(len(u)):
  candidates=set()
  for z in tiles(i):candidates.update(cells[z])
  for j in candidates:
   if skip and j<=i:continue
   if lo[j,0]<hi[i,0] and lo[i,0]<hi[j,0] and lo[j,1]<hi[i,1] and lo[i,1]<hi[j,1]:
    aa.append(i);bb.append(j)
 if not aa:return []
 a=np.array(aa);b=np.array(bb);ok=np.ones(len(a),bool)
 for ids in (a,b):
  q=x[ids]
  for j in range(3):
   n=(q[:,j]-q[:,j-1])[:,::-1]*[1,-1];n/=np.maximum(1e-15,np.linalg.norm(n,axis=1,keepdims=True))
   d=(x[a]*n[:,None]).sum(2);f=(x[b]*n[:,None]).sum(2)
   ok&=(np.minimum(d.max(1),f.max(1))-np.maximum(d.min(1),f.min(1))>2e-7)
 return list(zip(a[ok],b[ok]-(0 if skip else len(u))))
