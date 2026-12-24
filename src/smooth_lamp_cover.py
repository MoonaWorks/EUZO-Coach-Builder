"""Smooth the front lamp lens."""
import argparse
from collections import Counter
from pathlib import Path
import struct

import numpy as np

from pmg import M



def apply(source, destination):
    m = M(source, md=b'')
    p = m.x(1).astype(float)
    t = m.t(1)
    n = m.x(1,17).astype(float)
    def unit(q):return q/np.maximum(1e-12,np.linalg.norm(q,axis=-1,keepdims=True))
    def normals(p):
     a,b,c=p[t].transpose(1,0,2);return unit(np.cross(c-a,b-a))
    fn=normals(p);print('dots',np.percentile((fn[:,None]*n[t]).sum(2),[0,5,25,50,75,100]))
    v,j=np.unique(p.round(6),axis=0,return_inverse=True);j=j.flatten();faces=j[t]
    edges=Counter(tuple(sorted((i,k))) for tri in faces for i,k in zip(tri,np.roll(tri,1)))
    boundary=set(np.unique([q for q,r in edges.items() if r==1]))
    nbr=[set() for _ in v]
    for x,y in edges:nbr[x].add(y);nbr[y].add(x)
    delta=np.zeros_like(v)
    for i,adj in enumerate(nbr):
     if i in boundary:continue
     ids=np.where((faces==i).any(1))[0];norm=unit(fn[ids].sum(0))
     if (fn[ids]@norm).min()<.8 or (n[j==i]@norm).min()<.65:continue
     r=v[list(adj)]-v[i];w=1/np.linalg.norm(r,axis=1)
     delta[i]=norm*np.clip(.4*np.average(r@norm,weights=w),-.0008,.0008)
    for step in range(12):
     q=p+delta[j];bad=(normals(q)*fn).sum(1)<.975
     if not bad.any():break
     delta[np.unique(faces[bad])]*=.5
    assert (normals(q)*fn).sum(1).min()>.97
    nf=normals(q);sm=np.zeros_like(n)
    for h in range(3):
     i=t[:,h];a=unit(q[t[:,(h+1)%3]]-q[i]);b=unit(q[t[:,(h+2)%3]]-q[i])
     angle=np.arccos(np.clip((a*b).sum(1),-1,1))
     np.add.at(sm,i,nf*angle[:,None])
    sm=unit(sm);sm[(sm*n).sum(1)<.5]=n[(sm*n).sum(1)<.5]
    for it in range(3):
     tmp=sm.copy()
     for i in range(len(q)):
      r=q-q[i];dist=(r*r).sum(1);dot=sm@sm[i]
      w=np.exp(-dist/.002)*(np.clip((dot-.70)/.30,0,1)**2)
      tmp[i]=unit(.42*sm[i]+.58*np.average(sm,axis=0,weights=w))
     sm=tmp
    raw=bytearray(m.d)
    for i in range(len(p)):
     struct.pack_into('<6f',raw,m.p[1,16]+m.p[1,15]*i,*q[i],*sm[i])
    assert np.isfinite(sm).all() and np.allclose(np.linalg.norm(sm,axis=1),1,atol=.0001)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open('xb') as stream:
        stream.write(raw)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('generated_light', type=Path)
    parser.add_argument('new_light', type=Path)
    args = parser.parse_args()
    apply(args.generated_light, args.new_light)
