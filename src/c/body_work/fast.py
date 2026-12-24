from shape_body import *
def pairs(x):
 from collections import defaultdict
 cells=defaultdict(list)
 lo=x.min(1);hi=x.max(1)
 grid=np.maximum(np.ptp(x,axis=(0,1))/[120,72,14],.005)
 for k,(a,b) in enumerate(zip(np.floor(lo/grid).astype(int),np.floor(hi/grid).astype(int))):
  for i in range(a[0],b[0]+1):
   for j in range(a[1],b[1]+1):
    for l in range(a[2],b[2]+1):cells[i,j,l].append(k)
 out=[]
 for ids in cells.values():
  if len(ids)<2:continue
  i,j=np.triu_indices(len(ids),1);v=np.array(ids);a=v[i];b=v[j]
  s=((lo[a]<=hi[b])&(hi[a]>=lo[b])).all(1)
  if s.any():out.append(a[s]*len(x)+b[s])
 return np.divmod(np.unique(np.concatenate(out)),len(x))
def intersections(x):
 lo=x.min(1);hi=x.max(1)
 i,j=pairs(x)
 def cut(a,b):
  e=b[:,1]-b[:,0];f=b[:,2]-b[:,0];n=np.cross(e,f);length=np.linalg.norm(n,axis=1)
  n/=np.maximum(length[:,None],1e-20)
  h=((a-b[:,:1])*n[:,None]).sum(2);ok=np.zeros(len(a),bool);pts=np.zeros((len(a),3))
  for k in range(3):
   m=k-1;sel=(h[:,m]*h[:,k]<0)&(np.minimum(abs(h[:,m]),abs(h[:,k]))>1e-6)
   z=a[:,m]+(a[:,k]-a[:,m])*(h[:,m]/np.where(sel,h[:,m]-h[:,k],1))[:,None]
   for l in range(3):
    edge=b[:,l]-b[:,l-1];sel&=(np.cross(edge,z-b[:,l])*n).sum(1)>1e-6*np.linalg.norm(edge,axis=1)
   pts[sel]=z[sel];ok|=sel
  return ok,pts
 a,p=cut(x[i],x[j]);b,q=cut(x[j],x[i])
 return np.c_[i,j,np.where(a[:,None],p,q)][a|b]

def scan(q):
 b,h,P=geom(q);x=np.vstack([arr(b,p,16,3)[tri(b,p)] for p in P]).astype(float);v=intersections(x)
 print(q.parent.name,len(v),v[:4].round(5))
 if len(v):print(x[v[0,:2].astype(int)].round(6))
 return v
if __name__=='__main__':
 for r in sys.argv[1:]:scan(next(Path(r).rglob('r_bumper/standard_paint.pmg')))

