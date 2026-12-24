"""Shape the front roof, windscreen, and front bumper."""
import argparse
from pathlib import Path
import struct

import numpy as np

from pmg import M, groups, unit
from restore_vent_surfaces import CAB, VEHICLE, BUMPER
from join_bumper_and_rear_panel import Patch, smooth, BO

WINDSCREEN = VEHICLE / 'cabin/windscreen_uk.pmg'


def apply(source, destination):
    if destination.exists():
        raise ValueError('Output directory already exists')

    def read(relative):
        path = source / relative
        return M(path, md=b'')

    a = read(CAB)
    wind = read(WINDSCREEN)
    b = read(BUMPER)
    m = Patch(a, destination / CAB)
    def surface(x,z):
     X=abs(x)
     drop=.113*X**2-.012*smooth((X-.68)/.28)+.024*max(0,(X-.937)/.116)**2
     Z=z+.018*X**2
     # Hermite longitudinal roundover
     knots=[(-5.03,3.386,1.0),(-4.91,3.484,.714),(-4.78,3.557,.34),(-4.62,3.592,.09),(-4.38,3.603,.016),(-3.85,3.606,0),(-3,3.606,0)]
     for (l,h,dh),(r,g,dg) in zip(knots,knots[1:]):
      if Z<=r:
       t=(Z-l)/(r-l)
       return h+(g-h)*smooth(t)+(r-l)*t*(1-t)*(dh*(1-t)-dg*t)-drop
    def smnorm(x,z):
     return unit(np.array([surface(x-.0005,z)-surface(x+.0005,z),.001,surface(x,z-.0005)-surface(x,z+.0005)]))
    for k in [6,1]:
     for i,(x,y,z) in enumerate(a.x(k).astype(float)):
      if not (-4.985<z<-3.415 and y>3.345 and abs(x)<1.063):continue
      w=smooth((z+4.985)/.23)*smooth((1.062-abs(x))/.055)*smooth((y-3.345)/.065)
      target=surface(x,z)
      n=a.x(k,17)[i] if k==6 else None
      if k==1:
       if -4.90<z<-4.78 and y>3.40:
        struct.pack_into('<f',m.raw,a.p[k,16]+i*a.p[k,15]+4,y-.012)
       elif abs(x)<1.01 and y>3.43:
        struct.pack_into('<f',m.raw,a.p[k,16]+i*a.p[k,15]+4,y-.018*smooth((abs(x)-.33)/.52)*smooth((1.01-abs(x))/.05)*smooth((z+4.92)/.3))
       continue
      if z>=-3.44:w*=smooth((-3.4316-z)/.008)
      if n[1]>.32:
       normal=unit((1-w)*n+w*smnorm(x,z))
      else:normal=n
      m.edit(k,i,[x,y+(target-y)*w,z],normal)
    m.save()
    m=Patch(wind, destination / WINDSCREEN)
    def shift(x,y,z):
     return -.056*smooth((abs(x)-.48)/.46)*smooth((z+4.83)/.57)*smooth((y-3.385)/.09)
    for k in [0,1]:
     for i,(x,y,z) in enumerate(wind.x(k).astype(float)):
      dy=shift(x,y,z)
      if not dy:continue
      dx=(shift(x+.001,y,z)-shift(x-.001,y,z))/.002
      dz=(shift(x,y,z+.001)-shift(x,y,z-.001))/.002
      sy=1+(shift(x,y+.001,z)-shift(x,y-.001,z))/.002
      n=wind.x(k,17)[i].astype(float);n[1]/=sy;n-=n[1]*np.array([dx,0,dz])
      m.edit(k,i,[x,y+dy,z],n)
    m.save()
    main = next(g for g, ids, points in groups(b,0,0) if len(ids)==11772)
    m=Patch(b, destination / BUMPER);p=b.x(0)+BO;idx=np.unique(b.t(0)[main]);I=idx[(p[idx,0]<-1.21)&(p[idx,2]>-5.49)]
    rows=[]
    for h in np.unique(p[I,1]):
     j=I[p[I,1]==h];j=j[np.argsort(p[j,2])]
     if len(j)<12 or abs(p[j[-12],0]+1.243)>.0001:continue
     rows.append(j[-12:])
    r=np.array(rows)
    Q=p[r].copy();H=Q[:,0,1];end=1.2745-.041*np.maximum(0,(1.38-H)/.99)**1.78
    L=Q[:,:,2]-Q[:,:1,2];A=end[:,None]-1.243
    fac=np.maximum(.012,A/.72)
    X=1.243+A*(1-np.exp(-L/fac))
    X+=np.maximum(.0,-A+.003)*.64*(1-np.exp(-L/.017))*np.exp(-L/.095)
    Q[:,:,0]=-X
    for l in range(len(r)):
     for j in range(12):
      i=r[l,j];dy=Q[min(l+1,len(r)-1),j]-Q[max(0,l-1),j];dz=Q[l,min(j+1,11)]-Q[l,max(0,j-1)]
      n=unit(np.cross(dz,dy))
      if j==0:
       dup=idx[np.linalg.norm(p[idx]-p[i],axis=1)<.00001]
       n=unit(n+unit(b.x(0,17)[dup].sum(0)))
       for v in dup:m.edit(0,v,p[v]-BO,n)
      else:m.edit(0,i,Q[l,j]-BO,n)
    m.save()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('generated_step20', type=Path)
    parser.add_argument('new_delta', type=Path)
    args = parser.parse_args()
    apply(args.generated_step20, args.new_delta)
