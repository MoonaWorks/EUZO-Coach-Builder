from pathlib import Path
import numpy as np,struct,sys,os
stock=Path(os.environ['STOCK'])
def geom(p):
 b=bytearray(p.read_bytes());h=np.frombuffer(b,'<i4',28);ps=np.frombuffer(b,'<i4',h[1]*25,h[21]).reshape(-1,25)
 return b,h,ps
def arr(b,p,j,n):return np.ndarray((p[1],n),'<f4',b,p[j],(p[15],4))
def tri(b,p):return np.frombuffer(b,'<u2',p[0],p[24]).reshape(-1,3)
def refs(p):
 b=p.with_suffix('.pmd').read_bytes();base=struct.unpack_from('<I',b,56)[0]
 return [b[struct.unpack_from('<I',b,base+4*i)[0]:].split(b'\0')[0].decode().lstrip('/') for i in range(struct.unpack_from('<I',b,4)[0])]
def collision(u,v,skip=False):
 lo=v.min(1);hi=v.max(1);hits=[]
 for j,t in enumerate(u):
  ix=np.where(((hi>t.min(0)+1e-7)&(lo<t.max(0)-1e-7)).all(1))[0]
  if skip:ix=ix[ix>j]
  if not len(ix):continue
  m=v[ix];e=np.concatenate([np.broadcast_to(t,m.shape),m],axis=1)
  n=(e[:,[1,2,0,4,5,3]]-e)[:,:,[1,0]]*[1,-1];n/=np.maximum(1e-15,np.linalg.norm(n,axis=2,keepdims=True))
  d=n@t.T;f=n@m.transpose(0,2,1)
  ok=(np.minimum(d.max(2),f.max(2))-np.maximum(d.min(2),f.min(2))>2e-7).all(1)
  hits.extend((j,int(vv)) for vv in ix[ok])
 return hits


