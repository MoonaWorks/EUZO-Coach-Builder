"""Align the paint UV coordinates on the front roof."""
import argparse
from pathlib import Path
import struct

import numpy as np

from pmg import M



def apply(source, destination):
    a = M(source, md=b'')
    p=a.x(6);x,y,z=p.T;t=a.t(6);uv=a.x(6,18,6);u,v=uv[:,2:4].T
    w=np.clip((.087-u)/.033,0,1)
    ids=(v>.56)&(v<.665)&(u<.087)&(x<0)&(y>3.04)
    new=uv.copy()
    dv=np.where(ids,-.346*(v-.56)*w,0)
    def det(h):
     r=h[t,2:4];return np.linalg.det(r[:,1:]-r[:,:1])
    new[:,[3,5]]+=dv[:,None]*[1,.5]
    r=det(uv);s=det(new)
    b=(s*r<0)|(abs(s)<abs(r)*.25)
    sel=t[ids[t].any(1)&(abs(r)>1e-12)]
    A=np.stack([u[sel[:,2]]-u[sel[:,1]],u[sel[:,0]]-u[sel[:,2]],u[sel[:,1]]-u[sel[:,0]]],1).astype(float)
    area=(A*v[sel]).sum(1);A*=np.sign(area[:,None]);A*=ids[sel]
    dv=dv.astype(float)
    for _ in range(500):
     delta=(A*dv[sel]).sum(1)
     err=np.clip(delta,-.55*abs(area),.55*abs(area))-delta
     if max(abs(err))<1e-12:break
     for i in np.where(abs(err)>1e-12)[0]:
      d=A[i]@dv[sel[i]];dv[sel[i]]+=A[i]*(np.clip(d,-.55*abs(area[i]),.55*abs(area[i]))-d)/(A[i]@A[i])
    new=uv.copy()
    new[:,[3,5]]+=dv[:,None]*[1,.5]
    s=det(new)
    assert (r*s>=0).all() and max(new[ids,3])<.620
    raw=bytearray(a.d)
    for j in np.where(ids)[0]:
     struct.pack_into('<6f',raw,a.p[6,18]+a.p[6,15]*j,*new[j])
    import hashlib
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open('xb') as stream:
        stream.write(raw)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('generated_cab', type=Path)
    parser.add_argument('new_cab', type=Path)
    args = parser.parse_args()
    apply(args.generated_cab, args.new_cab)
