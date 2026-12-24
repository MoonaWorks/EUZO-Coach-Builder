"""Fit the roof seams and return strips."""
import argparse
import struct
from pathlib import Path

import numpy as np
from pmg import M,Edit,groups
from unwrap_roof_uv import unwrap


def apply(source,previous,destination):
    a=M(previous)
    b=M(source,a.md)
    m=Edit(b.q,b.md)
    pos=b.x(6)
    fc=b.t(6)
    uv=b.x(6,18,6)[:,2:4]
    new0=len(a.t(6))-1212
    gs={k:next(g for g,ids,points in groups(b,k,0) if g[0]==first) for k,first in ((7,0),(0,21))}
    det=lambda x:np.linalg.det(x[:,1:]-x[:,:1])
    destination.parent.mkdir(parents=True,exist_ok=True)
    def smooth(t):
     t=np.clip(t,0,1);return t*t*(3-2*t)
    def lift(x,z):
     X=abs(x)
     return (.061*(X/.93)**2)*smooth((X-.34)/.27)*smooth((1.032-X)/.104)*smooth((z+4.81)/.60)*smooth((-3.44-z)/.70)
    def unit0(x):return x/np.linalg.norm(x)
    Q=pos.astype(float).copy()
    for j,(x,y,z) in enumerate(pos.astype(float)):
     if y<3.49 or z>=-3.44 or z<=-4.81 or not .37<abs(x)<1.032:continue
     h=lift(x,z);Q[j,1]+=h
     n=b.x(6,17)[j].astype(float);t=b.x(6,21)[j].astype(float)
     dx=(lift(x+.001,z)-lift(x-.001,z))/.002;dz=(lift(x,z+.001)-lift(x,z-.001))/.002
     n=unit0(n-[dx*n[1],0,dz*n[1]]);t[1]+=dx*t[0]+dz*t[2];t=unit0(t-n*(t@n))
     raw=bytearray(m.rows[6][j]);struct.pack_into('<9f',raw,0,*Q[j],*n,*t);m.rows[6][j]=bytes(raw)
    # replace valley diagonal and fan with continuous longitudinal strips
    new=[]
    for e,l,middle,narrow,outer in [(4870,12551,12566,12567,12568),(4920,12553,12566,12565,12564)]:
     for tri in [[12552,l,narrow],[12552,narrow,middle],[l,outer,narrow],[l,e,outer]]:
      if det(uv[[tri]])[0]<0:tri.reverse()
      new.append(tri)
    for j,tri in zip([17756,17789,17790,17791,17801,17802,17803,17804],new):m.faces[6][j]=tri
    # Reuse the two return strips and extend paint from the fixed edge
    acc={};coords=[];faces=[];source=[]
    for k,g in gs.items():
     for fi in g:
      idx=[]
      for j in b.t(k)[fi]:
       p=b.x(k)[j];s=tuple(p.round(4))
       if k==0 and s not in acc:
        ds=np.linalg.norm(np.array(coords)-p,axis=1)
        if ds.min()<.001:s=tuple(coords[ds.argmin()].round(4))
       if s not in acc:acc[s]=len(coords);coords.append(p)
       idx.append(acc[s])
      faces.append(idx);source.append((k,fi))
     m.faces[k]=np.delete(b.t(k),g,0).tolist()
    coords=np.array(coords);faces=np.array(faces)
    topids=np.unique(fc[new0:new0+292]);dist=np.linalg.norm(coords[:,None]-pos[topids],axis=2);nearest=topids[dist.argmin(1)]
    pinned=dist.min(1)<.00005
    seed=uv[nearest].astype(float).copy();seed[~pinned,0]+=.05286*dist.min(1)[~pinned];seed[~pinned,1]=.509701-coords[~pinned,0]*.104
    tex=unwrap(coords,faces,seed,pinned)
    for tri,(k,fi) in zip(faces,source):
     ids=[]
     for v,j in zip(tri,b.t(k)[fi]):
      p=coords[v];n=unit0(b.x(k,17)[j]);u,w=tex[v]
      t=unit0(np.cross([1.,0,0],n))
      raw=struct.pack('<10f4B6f',*p,*n,*t,-1,108,108,108,255,76.86*u,38.43*w,u,w,u,.5+.5*w)
      ids.append(m.add(6,raw))
     m.faces[6].append(ids)
    m.save(destination,preserve=True)


if __name__=='__main__':
    import sys
    if "--" in sys.argv:sys.argv=[__file__,*sys.argv[sys.argv.index("--")+1:]]
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('generated_step14','generated_step13','new_cab'):
        p.add_argument(k,type=Path)
    args=p.parse_args()
    apply(args.generated_step14,args.generated_step13,args.new_cab)

