"""Shape the cab intake and adjust the front lamp UV coordinates."""
import argparse
from pathlib import Path
import struct

import numpy as np

from pmg import M, Edit, groups
from restore_vent_surfaces import CAB, VEHICLE

LIGHT = VEHICLE / 'accessory/f_light/standard_led.pmg'


def apply(source, destination):
    if destination.exists():
        raise ValueError('Output directory already exists')

    def read(relative):
        path = source / relative
        return M(path,md=b"" if relative==LIGHT else None)

    a = read(CAB)
    b = read(LIGHT)
    (destination / CAB).parent.mkdir(parents=True)
    (destination / LIGHT).parent.mkdir(parents=True)
    m=Edit(a.q)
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
    m.save(destination / CAB, preserve_piece_bounds=(12, 16, 21))
    data=bytearray(b.d);v=b.x(0,18,4)
    for j in np.where(v[:,0]>4)[0]:
     u=v[j].copy();u[[0,2]]-=4-int(b.x(0)[j,0]>0)
     struct.pack_into('<4f',data,b.p[0,18]+j*b.p[0,15],*u)
    with (destination / LIGHT).open('xb') as stream:
     stream.write(data)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('generated_step17', type=Path)
    parser.add_argument('new_delta', type=Path)
    args = parser.parse_args()
    apply(args.generated_step17, args.new_delta)

