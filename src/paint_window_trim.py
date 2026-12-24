"""Fit the lamp and side window trim geometry."""
import argparse
import os
from pathlib import Path
import struct
import sys

import numpy as np
from pmg import unit

CAB=Path('vehicle/bus/fusoace25/cabin/cab_121h4_uk.pmg')


def apply(code,source,stock,destination):
    donor_path=stock/'vehicle/bus/man_lions_24/cabin/cab_121h4.pmg'
    if destination.exists():
        raise ValueError('Output directory already exists')
    os.environ.update(PHASE_IN=str(source),PHASE_OUT=str(destination),STOCK=str(stock))
    sys.path.insert(0,str(code))
    import latebase as writer
    from latebase import materialref
    writer.f=source/CAB
    donor=writer.M(donor_path)
    a=writer.M(writer.f)
    pool=a.d[a.h[22]:a.h[24]]+b'flare.vehicle.lp\0'
    pool+=bytes(-len(pool)%4)
    m=writer.Edit(writer.f)
    m.pool=pool
    def lamp(name,xyz,q,hook):
     token=sum('_0123456789abcdefghijklmnopqrstuvwxyz'.index(c)*38**j for j,c in enumerate(name))
     m.loc+=struct.pack('<Q8fi',token,*xyz,1,*unit(np.array(q)),pool.index(hook+b'\0'))
    k=m.extra(donor.p[12],materialref(donor,int(donor.p[12,4])))
    assert m.parts[k][15]==60
    for s in [-1,1]:
     lamp('lp17'+str(s+2),(.105*s,.738,6.41),(.835,-.55,0,0),b'flare.vehicle.lp')
     lamp('side17'+str(s+2),(1.269*s,.545,2.078),(.707,-.655,-.267*s,0),b'flare.vehicle.parkl')
     def quad(points,n,lens=False):
      r=[];n=unit(np.array(n,float));tan=unit(np.cross(n,[0,1,0] if abs(n[1])<.9 else [1,0,0]))
      for i,(x,y,z) in enumerate(points):
       if lens:
        u,v=[(0,0),(1,0),(1,1),(0,1)][i];uv=[1.034+.028*u,.458+.018*v,.970+.007*u,.437+.01*v]
       else:
        u=.40159+(z-2.25739)*.05286;v=.06992+(y-.5174)*.106
        if s<0:v=1.01842-v
        uv=[76.86*u,1.703-38.43*v,u,v,u,.5+v*.5]
       r.append(m.add(k if lens else 6,struct.pack('<10f4B',x*s,y,z,*n,*tan,-1,110,110,110,255)+struct.pack('<%df'%len(uv),*uv)))
      part=k if lens else 6
      if np.cross(m.pos(part,r[1])-m.pos(part,r[0]),m.pos(part,r[2])-m.pos(part,r[0]))@n>0:r.reverse()
      m.faces[part].extend([r[:3],[r[0],r[2],r[3]]])
     def line(x,y):return [(x,y,1.988),(x,y,2.168)]
     A=line(1.24,.596);C=line(1.269,.586);E=line(1.269,.565);F=line(1.24,.553)
     quad(A+C[::-1],[.01*s,.029,0]);quad(C+E[::-1],[s,0,0]);quad(E+F[::-1],[.012*s,-.029,0],True)
     for j in [0,1]:quad([p[j] for p in (A,C,E,F)],[0,0,2*j-1])
    m.save()


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('source_code','generated_step16','pure_stock','new_delta'):
        p.add_argument(key,type=Path)
    args=p.parse_args()
    apply(args.source_code.resolve(),args.generated_step16.resolve(),args.pure_stock.resolve(),args.new_delta.resolve())
