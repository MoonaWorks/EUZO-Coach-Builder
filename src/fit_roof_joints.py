"""Fit the roof surfaces, joints, and bumpers."""
import argparse
from pathlib import Path
import struct

import numpy as np

from pmg import M, Edit, attr, groups, unit
from simplify_panel import reduce_panel, simplify_rim
from restore_vent_surfaces import CAB, BUMPER, VEHICLE
from join_bumper_and_rear_panel import smooth

REAR = VEHICLE / 'accessory/r_bumper/standard_paint.pmg'
FRAME = VEHICLE / 'accessory/f_wnd_frame/standard_paint.pmg'


def apply(source, destination):
    if destination.exists():
        raise ValueError('Output directory already exists')

    def read(relative):
        path = source / relative
        return M(path, md=(source / relative.with_suffix('.pmd')).read_bytes())

    def target(relative):
        path = destination / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    a = read(CAB)
    p = a.x(6)
    t = a.t(6)
    n = a.x(6,17)
    x,y,z = p.T
    m=Edit(a.q,a.md)
    def row(k,i,off,fmt,*v):
     r=bytearray(m.rows[k][i]);struct.pack_into(fmt,r,off,*v);m.rows[k][i]=bytes(r)
    def normal(i,N):
     N=unit(N);T=a.x(6,21)[i];T=unit(T-(N@T)*N)
     row(6,i,12,'<6f',*N,*T)
    # straighten upright, matching trim and glass
    P=a.x(9);X,Y,Z=P.T
    for edge in [0,1]:
     sel=(X<-1.15)&(Y>2.18)&(Y<3.315)&(Z<-3.9)&((Z<-4.23) if edge==0 else (Z>-4.23))
     h,l=Y[sel],Z[sel];i=h.argsort();h,l=h[i],l[i]
     start=int(edge)
     for k in [9,0,18,6]:
      for j,(xx,yy,zz) in enumerate(a.x(k)):
       if abs(xx)<1.15 or yy<h[start] or yy>h[-1]:continue
       line=np.interp(yy,h,l);w=smooth((.065-abs(zz-line))/.044)
       if w>0:row(k,j,8,'<f',zz+w*(np.interp(yy,h[[start,-1]],l[[start,-1]])-line))
    # smooth shading at front junction
    for i in np.where((abs(x)<1.055)&(y>3.47)&(z>-4.29)&(z<-3.16))[0]:
     X,Y,Z=p[i];w=smooth((Z+4.29)/.78)*smooth((1.055-abs(X))/.12)
     c=round(attr(a,6)[i,40]*(1-w)+108*w);row(6,i,40,'3B',c,c,c)
     if n[i,1]>.7 or abs(Z+3.431606)<.0001:
      N=np.array([.226*X,1,0]);normal(i,(1-w)*n[i]+w*N)
    # existing rear seams
    q=a.x(0);ft=a.t(0);X,Y,Z=q[ft].mean(1).T
    sel=(abs(X)>.98)&(Y>3.318)&(Z>5.42)
    m.faces[0]=ft[~sel].tolist()
    def rearN(v):
     X,Y,Z=v
     sign=np.sign(X);A=abs(X)
     return unit(np.array([sign*(.24+.72*smooth((A-1.015)/.14)+2.3*smooth((A-1.085)/.09)),1,.58*smooth((Z-5.72)/.54)]))
    ids=np.where((abs(x)>.93)&(y>3.351)&(z>5.35)&(z<6.23))[0]
    for i in ids:
     X,Y,Z=p[i];w=smooth((abs(X)-.93)/.11)*smooth((Y-3.351)/.024)*smooth((Z-5.35)/.14)
     if n[i,1]>-.05:
      normal(i,n[i]*(1-w)+rearN(p[i])*w)
      c=round(attr(a,6)[i,40]*(1-w)+112*w);row(6,i,40,'3B',c,c,c)
    # paint narrow joint, match paint to adjacent island
    uv=a.x(6,18,6)[:,2:4]
    def get(v):
     i=np.argmin(np.linalg.norm(p-v,axis=1));return i
    def make(v,outer):
     i=get(v);X,Y,Z=p[i];N=rearN(p[i]);T=unit(np.cross([1.,0,0],N))
     V=.509701-np.sign(X)*(.107+.105*(abs(X)-1.05+.55*(3.47-Y)))
     U=.2063205+(Z+1.437351)*.05286
     if outer:V=.509701-np.sign(X)*(.125+.105*(3.49-Y))
     return m.add(6,struct.pack('<10f4B6f',X,Y,Z,*N,*T,-1,112,112,112,255,U*76.86,V*38.43,U,V,U,.5+.5*V))
    for tri in ft[sel]:
     v=q[tri];new=[make(r,abs(v[:,0].mean())>1.081) for r in v]
     V=np.array([m.pos(6,i) for i in new])
     assert np.linalg.norm(np.cross(V[1]-V[0],V[2]-V[0]))>1.e-10
     m.faces[6].append(new)
    
    # match the short rear edge pair and blend the sunken strip
    v=np.array([m.pos(6,i) for i in range(len(m.rows[6]))])
    def surf(x0):
     h=[]
     for zz in np.arange(5.45,6.241,.005):
      tri=p[t0];A,B,C=tri.transpose(1,0,2);D=B-A;E=C-A;det=D[:,0]*E[:,2]-D[:,2]*E[:,0]
      det[abs(det)<1e-10]=np.nan
      l=((x0-A[:,0])*E[:,2]-(zz-A[:,2])*E[:,0])/det
      r=((zz-A[:,2])*D[:,0]-(x0-A[:,0])*D[:,2])/det
      sel=(l>=-1e-5)&(r>=-1e-5)&(l+r<=1.00001)
      h.append((zz,max((A[:,1]+D[:,1]*l+E[:,1]*r)[sel],default=0)))
     return np.array(h).T
    t0=t[(p[t,0].mean(1)<-.9)&(p[t,2].mean(1)>5.3)&(p[t,1].mean(1)>3.3)]
    L=surf(-1.017);R=surf(-1.09)
    for i,(X,Y,Z) in enumerate(v):
     A=abs(X)
     if not (1.01<A<1.1 and Y>3.354 and Z>5.45):continue
     if Z>6.19:
      j=np.where((abs(v[:,0]-X)<.00015)&(abs(v[:,1]-Y)<.00015)&(abs(v[:,2]-Z)<.0016))[0]
      v[i]=v[j[np.argmax(v[j,2])]]
     if Z<6.19:
      w=smooth((Z-5.46)/.06)*smooth((6.19-Z)/.075)*smooth((A-1.017)/.026)*smooth((1.09-A)/.012)
      T=np.interp(A,[1.017,1.09],[np.interp(Z,*L),np.interp(Z,*R)])
      v[i,1]+=w*min(.022,max(0,T-Y))
     row(6,i,0,'3f',*v[i])
     if i<len(p) and uv[i,0]<.63 and (uv[i,1]-.509701)*X>0:
      U,V=uv[i];V=1.019402-V
      row(6,i,44,'6f',76.86*U,38.43*V,U,V,U,.5+.5*V)
    
    
    # rear projection, maintain mirror around bumper axis
    I=np.where((uv[:,0]>.7)&(uv[:,1]>.4)&(z>5.2))[0]
    for i in I:
     X,Y,Z=v[i];S=np.sign(X);A=abs(X)
     U=.903745+S*(.05303*A+.027*max(0,6.383-Z)*smooth((A-.65)/.4))
     V=1.0028-.10605*Y+.014*(Z-6.20)*smooth((Y-3.21)/.12)
     alpha=smooth((Y-2.2)/.4);U,V=uv[i]*(1-alpha)+alpha*np.array([U,V])
     u0,v0=uv[i];r=a.x(6,18,6)[i].copy();r[2:4]=U,V;r[4:6]+=[U-u0,.5*(V-v0)]
     row(6,i,44,'6f',*r)
    
    reduce_panel(a,m,groups)
    
    simplify_rim(a,m)
    m.save(target(CAB), preserve_piece_bounds=(9, 12, 16))
    b=read(REAR);m=Edit(b.q,b.md)
    for k in [1,2,3,4]:
     P=b.x(k);xx,yy,zz=P.T;L0=(abs(abs(xx)-1.018)<.0031)&(abs(yy+.015)<.028)
     if k==2:
      tri=b.t(k);drop=L0[tri].all(1)
      print('divider',sum(drop));m.faces[k]=tri[~drop].tolist()
     for j in np.where(L0)[0]:
      X,Y,Z=P[j];Z+=np.sign(1.018-abs(X))*(.0009 if k in [2,3] else -.0001)
      row(k,j,0,'3f',np.sign(X)*1.018,Y,Z)
    m.save(target(REAR))
    
    
    
    # common centerline for front and rear
    for relative,k in [(BUMPER,0),(FRAME,1)]:
     c=read(relative);m=Edit(c.q,c.md)
     U=c.x(k,18,6)[:,2].copy()
     if relative==BUMPER:
      low=2*.9017-.948
      U+=np.maximum(low-U,0)*.367
      U+=.903745-.9017
     else:U+=.903745-.901751
     for i,delta in enumerate(U-c.x(k,18,6)[:,2]):
      row(k,i,44,'6f',*(c.x(k,18,6)[i]+delta*np.array([76.86,0,1,0,1,0])))
     m.save(target(relative), preserve=relative == BUMPER)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('generated_step21', type=Path)
    parser.add_argument('new_delta', type=Path)
    args = parser.parse_args()
    apply(args.generated_step21, args.new_delta)


