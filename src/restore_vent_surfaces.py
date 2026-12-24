"""Fit the vent surfaces, front bumper, and door meshes."""
import argparse
from pathlib import Path
import struct

import numpy as np

from pmg import M, Edit, attr

VEHICLE = Path('vehicle/bus/fusoace25')
CAB = VEHICLE / 'cabin/cab_121h4_uk.pmg'
DOORS = VEHICLE / 'cabin/doors_121h4_uk.pmg'
BUMPER = VEHICLE / 'accessory/f_bumper/standard_paint.pmg'



def apply(previous, vent_source, destination):
    def read(relative):
        path = previous / relative
        return M(path, md=(previous / relative.with_suffix('.pmd')).read_bytes())

    if destination.exists():
        raise ValueError('Output directory already exists')
    a = read(CAB)
    old = M(vent_source, md=b'')
    m = Edit(a.q, a.md)
    (destination / CAB).parent.mkdir(parents=True)
    (destination / BUMPER).parent.mkdir(parents=True)
    for k in [6,17,21]:
     def vent(c):
      x,y,z=c.x(k)[c.t(k)].mean(1).T
      return (abs(x)>.738)&(abs(x)<.76)&(y>3.54)&(y<3.715)&(z>-3.002)&(z<.257)
     assert sum(vent(a))==(4 if k==6 else 0)
     m.faces[k]=a.t(k)[~vent(a)].tolist()
     for j,r in enumerate(m.rows[k]):m.cache[(k,r)]=j
     for tri in old.t(k)[vent(old)]:
      m.faces[k].append([m.add(k,attr(old,k)[j].tobytes()) for j in tri])
    assert struct.unpack_from('<i',m.loc,44*21+40)[0]==115
    struct.pack_into('<i',m.loc,44*21+40,-1)
    def change(e,k,du,dv):
     t=e.t(k);u=e.x(k,18,6);w=u.copy()
     w[:,[0,2,4]]+=du[:,None]*[76.86,1,1];w[:,[1,3,5]]+=dv[:,None]*[-38.43,1,.5]
     def area(v):
      q=v[t,2:4];return np.linalg.det(q[:,1:]-q[:,:1])
     r=area(u);s=area(w);print('flips',sum((s*r<0)&(abs(r)>1e-10)),sum((abs(s)<1e-11)&(abs(r)>1e-10)))
     for j in np.where((du!=0)|(dv!=0))[0]:
      b=bytearray(e.rows[k][j]);struct.pack_into('<6f',b,44,*w[j]);e.rows[k][j]=bytes(b)
     print('uv',w[:,2:4].min(0),w[:,2:4].max(0))
    x,y,z=a.x(6).T;u,v=a.x(6,18,6)[:,2:4].T
    weight=np.clip((-z-4.32)/.16,0,1)*np.clip((z+5.16)/.22,0,1)*np.clip((-x-.94)/.19,0,1)*np.clip((y-3.02)/.1,0,1)
    dv=weight*(.615+(3.49-y)*.096-v)
    t=a.t(6).astype(int)
    t=t[(weight[t]>0).any(1)]
    A=np.stack([u[t[:,2]]-u[t[:,1]],u[t[:,0]]-u[t[:,2]],u[t[:,1]]-u[t[:,0]]],1).astype(float)
    area=(A*v[t]).sum(1);A*=np.sign(area[:,None]);A*=weight[t]>0
    dv=dv.astype(float)
    for _ in range(600):
     err=-.72*abs(area)-(A*dv[t]).sum(1)
     if max(err)<1e-11:break
     for i in np.where(err>0)[0]:
      dv[t[i]]+=A[i]*max(0,-.72*abs(area[i])-A[i]@dv[t[i]])/max(1e-20,A[i]@A[i])
    print('upper',dv.min(),dv.max(),max(err))
    change(m,6,np.zeros_like(v),dv)
    m.save(destination / CAB, preserve_piece_bounds=(12, 16))
    b=read(BUMPER);e=Edit(b.q,b.md)
    u=b.x(0,18,6)[:,2];du=-np.maximum(u-.948,0)*.367
    change(e,0,du,np.zeros_like(u));e.save(destination / BUMPER)
