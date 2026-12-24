"""Shape the roof panels and their paint charts."""
import argparse
from collections import Counter
from math import pi,sin,cos
from pathlib import Path
import math,struct,sys

import numpy as np
from mathutils import Vector,geometry
from pmg import M,Edit,groups,unit


def apply(source,destination):
    a=M(source)
    m=Edit(a.q,a.md)
    destination.parent.mkdir(parents=True,exist_ok=True)
    def boundary(k,G):
     f=a.t(k)[G];p=a.x(k);_,j=np.unique(p.round(5),axis=0,return_inverse=True)
     inv={j[q]:q for q in f.flatten()}
     cnt=Counter(tuple(sorted(e)) for t in j[f] for e in zip(t,np.roll(t,1)))
     return [(inv[x],inv[y]) for (x,y),n in cnt.items() if n==1]
    def component(k,id):
     return next(g for g,ids,p in groups(a,k,0) if g[0]==id)
    def drop(k,j):
     f0=a.t(k);sel=np.ones(len(f0),bool);sel[j]=False;m.faces[k]=f0[sel].tolist()
    def center(k):return a.x(k)[a.t(k)].mean(1).T
    def set3(k,j,offset,v):
     b=bytearray(m.rows[k][j]);struct.pack_into('<3f',b,offset,*v);m.rows[k][j]=bytes(b)
    def perp(n):
     return unit(np.array([0.,0.,1.])-n*n[2])
    def add(k,p,n,uv=None,col=108):
     n=unit(np.array(n,float));b=struct.pack('<6f',*p,*n)
     if a.p[k,21]>=0:b+=struct.pack('<4f',*perp(n),-1)
     b+=bytes([col]*3+[255])
     if k==6:
      x,y,z=p;u,v=uv;uv=[76.86*u,38.43*v,u,v,u,.5+v*.5]
     elif k!=1 and uv is None:uv=[p[2]*3,p[0]*3]
     if uv is not None:b+=struct.pack('<%df'%len(uv),*uv)
     return m.add(k,b)
    def face(k,idx,n=None):
     for j in range(1,len(idx)-1):
      q=[idx[0],idx[j],idx[j+1]];v,w,d=[m.pos(k,x) for x in q];cross=np.cross(w-v,d-v)
      assert np.linalg.norm(cross)>1e-10,(k,q,v,w,d)
      if n is None:n=np.frombuffer(m.rows[k][q[0]],'f',3,12)
      if cross@n>0:q.reverse()
      m.faces[k].append(q)
    def cdt(rings,extra=[]):
     pts=[];faces=[]
     for ring in rings:
      f0=list(range(len(pts),len(pts)+len(ring)));pts+=ring
      if sum(pts[i][0]*pts[j][1]-pts[i][1]*pts[j][0] for i,j in zip(f0,f0[1:]+f0[:1]))<0:f0.reverse()
      faces.append(f0)
     pts+=extra
     v,e,t,orig,_,reg=geometry.delaunay_2d_cdt([Vector(p) for p in pts],[],faces,0,1e-6)
     tt=[[orig[i][0] for i in f0] for f0,r in zip(t,reg) if r==[0]]
     assert len(tt)==len(pts)+len(extra)+2*(len(rings)-1)-2,(len(tt),len(pts),len(extra))
     return tt
    # Removal by component and roof-local bounds
    for k in [0,1,4,5,8,9,17,21,23]:
     x,y,z=center(k)
     if k==0:
      mask=((y>3.49)&(z<-.71)&(z>-4.31))|((y>3.50)&(abs(x)<.798)&(z>-.71)&(z<5.497))
      mask|=(y>3.49)&(abs(x)<1.02)&(z<-.71)&(z>-3.432)
      mask|=(y>3.49)&(z>.5)&(z<1.75)&(x<-.89)&(x>-.97)
      mask|=(y>3.445)&(abs(x)<1.045)&(z<-0.7)&(z>-4.31)
      mask|=(z>5.48)&(z<5.497)&(y>3.49)
      for id in [2289,2345,1550,1586,21,22,1986]:mask[component(k,id)]=True
     elif k==1:
      mask=(y>3.52)&(z<-0.7)
      for id in [0,1,472,475,629,1353]:mask[component(k,id)]=True
     elif k==9:
      mask=np.zeros(len(x),bool);mask[component(9,230)]=True
     elif k==17:
      mask=np.zeros(len(x),bool);mask[component(k,0)]=True
     elif k==8:mask=(y>3.5)&(z<5)
     else:mask=y>3.45
     drop(k,np.where(mask)[0])
    # old HVAC, front roof transition
    drop(6,sum([component(6,q) for q in [845,847,853]],[]))
    P=a.x(6);front=component(6,862)
    def crown(x):
     x=abs(x)
     return np.interp(x,[0,.264,.528,.797586,.86484,.93203,.97485,1.015716,1.046],[3.606,3.598,3.572,3.53081,3.52375,3.51618,3.50758,3.49217,3.47])
    def top(x,z):
     t=np.clip((z-3.97)/1.527,0,1)
     return crown(x)-.035*t*max(0,1-(x/.798)**2)
    def norm(x,z):
     return unit(np.array([(top(x-.01,z)-top(x+.01,z))/.02,1,(top(x,z-.01)-top(x,z+.01))/.02]))
    def uvroof(x,z):
     return [.2063205+(z+1.437351)*.05286,.509701-.104366*x]
    edge=np.unique(boundary(6,front));seam=sorted([j for j in edge if P[j,2]>-3.433],key=lambda j:P[j,0])
    def lower(x,y,z):
     target=crown(x)
     if y<=3.49 or z< -4.965:return y
     return 3.49+(target-3.49)*np.tanh((y-3.49)/max(.001,target-3.49)*1.19)
    for j in np.unique(a.t(6)[front]):
     x,y,z=P[j];h=lower(x,y,z)
     if j in seam:h=crown(x)
     if h!=y:
      set3(6,j,0,[x,h,z])
      if a.x(6,17)[j,1]>.3:
       n=norm(x,z);w=np.clip((z+4.965)/.48,0,1);n=unit(n*w+a.x(6,17)[j]*(1-w))
       set3(6,j,12,n);set3(6,j,24,perp(n))
    # rear top, leave the vertical rear return and camera alone
    g=component(7,68);n7=a.x(7,17);f7=a.t(7)
    rg=[j for j in g if n7[f7[j],1].mean()>.6]
    drop(7,rg+component(7,0)+component(7,34))
    rear={}
    from unwrap_roof_uv import unwrap
    js,inds=np.unique(f7[rg],return_inverse=True)
    pts7=a.x(7)[js]
    first=[]
    for x,y,z in pts7:
     u,v=uvroof(x,z)
     v=.509701-x*(.104366-.0024*max(0,min(1,(abs(x)-.797)/.258))*min(1,(z-5.49663)*12))
     u+=max(0,z-6.02)**2*.014+.05286*.45*max(0,3.49-y)
     first.append([u,v])
    for j,uv in zip(js,unwrap(pts7,inds.reshape(-1,3),np.array(first))):
     rear[j]=add(6,a.x(7)[j],n7[j],uv)
    for j in rg:m.faces[6].append([rear[t] for t in f7[j]])
    # roof perimeter to original rail vertices
    rails=[]
    for s in [1,-1]:
     ids=np.unique(boundary(6,component(6,7692 if s>0 else 7764)))
     ids=[j for j in ids if P[j,1]>3.49 and P[j,2]>-1.44 and (abs(P[j,0])<.8 or P[j,2]<-1.43)]
     rails.append(sorted(ids,key=lambda j:(round(P[j,2],3),-abs(P[j,0]))))
    ri=sorted([j for j in np.unique(boundary(7,rg)) if a.x(7)[j,2]<5.5 and abs(a.x(7)[j,0])<.8],key=lambda j:-a.x(7)[j,0])
    coords={};outer=[]
    for group0 in [seam,rails[0],ri,rails[1][::-1]]:
     for j in group0:
      if group0 is ri:id=rear[j]
      elif group0 is seam:
       x,y,z=m.pos(6,j);id=add(6,[x,y,z],norm(x,z),[.10165,.509701-.104366*x])
      else:id=j
      pt=tuple(m.pos(6,id)[[0,2]]);coords[pt]=id;outer.append(pt)
    print('rings',len(seam),list(map(len,rails)),len(ri),flush=True)
    # independent enclosure
    w=.759;frontz=-3.12;endz=.375;R=.118;h0=3.716
    def ring(d=0):
     l=[]
     for sx,sz,start in [(1,-1,-pi/2),(1,1,0),(-1,1,pi/2),(-1,-1,pi)]:
      for j in range(5):
       t=start+j*pi/8;l.append((sx*(w-R)+(R-d)*cos(t),(endz-R if sz==1 else frontz+R)+(R-d)*sin(t)))
     return l
    basepts=ring();basepts.insert(10,(0,endz));basepts.append((0,frontz))
    more=[(x,z) for z in [3.961922] for x in [-.528,-.264,0,.264,.528]]
    more+=[(x,endz) for x in []]
    for x,z in basepts+more:
     coords[x,z]=add(6,[x,top(x,z),z],norm(x,z),uvroof(x,z))
    pts=outer+basepts+more
    for tri in cdt([outer,basepts],more):face(6,[coords[pts[j]] for j in tri],[0,1,0])
    
    def quad(k,ps,no,col=65,scale=6):
     pts=[np.array(v) for v in ps];e=unit(pts[1]-pts[0]);b=unit(np.cross(no,e))
     ids=[add(k,p,no,[scale*((p-pts[0])@e),scale*((p-pts[0])@b)],col) for p in pts]
     face(k,ids,no)
    def radial(j):
     t=-pi/2+(j//5)*pi/2+(j%5)*pi/8
     return np.array([cos(t),0,sin(t)])
    def coveruv(x,z):return [.647+(z-frontz)*.05286,.136-.10572*x]
    last=None;lid=h0+.075
    for phase in [0,pi/6,pi/3,pi/2]:
     rr=ring(.075*(1-cos(phase)));ids=[]
     for j,(x,z) in enumerate(rr):
      n=radial(j);u,v=coveruv(x+n[0]*.075*((pi/2-phase)-cos(phase)),z+n[2]*.075*((pi/2-phase)-cos(phase)))
      ids.append(add(6,[x,h0+.075*sin(phase),z],cos(phase)*n+[0,sin(phase),0],[u,v]))
     if last is not None:
      for j in range(20):face(6,[last[j-1],last[j],ids[j],ids[j-1]],radial(j)+[0,1,0])
     last=ids
    holes=[];lidids=ids[:]
    for d in range(4):
     cx=(d-1.5)*.339;cz=-2.656;radius=.152
     circle=[(cx+radius*cos(j*pi/12),cz+radius*sin(j*pi/12)) for j in range(24)]
     holes.append(circle)
     for j,(x,z) in enumerate(circle):
      lidids.append(add(6,[x,lid,z],[0,1,0],coveruv(x,z)))
      u,v=circle[j-1]
      quad(17,[[u,lid,v],[x,lid,z],[x,lid-.012,z],[u,lid-.012,v]],[cx-.5*(x+u),0,cz-.5*(z+v)],48)
     for k in [8,4]:
      x,y,z=center(k);f0=a.t(k);sel=(abs(z+1.47951)<.203)&(y>3.7)
      if k==4:sel&=(abs(a.x(4)[f0,:,] if False else a.x(4)[f0][:,:,0]).max(1)<.05)
      f1=f0[sel];tab={}
      for j in np.unique(f1):
       x0,y0,z0=a.x(k)[j]
       b=bytearray(m.rows[k][j]);struct.pack_into('<3f',b,0,cx+.824*(x0-.00005),lid-.014+.824*(y0-3.80691),cz+.824*(z0+1.47951))
       tab[j]=m.add(k,bytes(b))
      m.faces[k].extend([[tab[j] for j in tri] for tri in f1])
    for tri in cdt([rr]+holes):face(6,[lidids[t] for t in tri],[0,1,0])
    # Vertical walls, four curved corners, inset intake and side grilles.
    ring0=ring()
    def walluv(side,u,y):
     b0=[(.63,.232),(.86,.07),(.63,.261),(.86,.111)][side]
     return [b0[0]+.05286*u,b0[1]+.10572*(y-3.52)]
    for side in range(4):
     j=side*5+4;nx=radial(j);x,z=ring0[j];dx,dz=np.subtract(ring0[(j+1)%20],[x,z]);span=math.hypot(dx,dz);along=np.array([dx/span,0,dz/span])
     def loc(t,y,deep=0):return np.array([x,y,z])+along*t-nx*deep
     def floor(t):
      xx,_,zz=loc(t,0);return top(xx,zz) if side%2==0 else top(0,zz)+(top(w-R,zz)-top(0,zz))*abs(xx)/(w-R)
     def paintwall(poly):
      fids=[add(6,loc(t,y),nx,walluv(side,t,y)) for t,y in poly]
      face(6,fids,nx)
     end=span
     if side==1:
      paintwall([(0,h0),(0,floor(0)),(span/2,floor(span/2)),(end,floor(end)),(end,h0)])
     else:
      slots=[(.18,span-.145)] if side!=3 else [(.035,span/2-.022),(span/2+.022,end-.035)]
      if side==2:slots=[(.145,span-.18)]
      low,high=(3.622,3.697) if side==3 else (3.581,3.69)
      nodes=[0]+[t for pair in slots for t in pair]+[end]
      for ii,(t0,t1) in enumerate(zip(nodes,nodes[1:])):
       y0,y1=floor(t0),floor(t1)
       if (t0,t1) not in slots:
        poly=[(t0,y0),(t1,y1),(t1,h0),(t0,h0)]
        if side==3 and t0<span/2<t1:poly.insert(1,(span/2,floor(span/2)))
        # split the side return only at the aperture corners
        if ii>0:poly.extend([(t0,high),(t0,low)])
        if t1!=end:
         ix=poly.index((t1,y1));poly[ix+1:ix+1]=[(t1,low),(t1,high)]
        for tri in cdt([poly]):paintwall([poly[jj] for jj in tri])
        continue
       paintwall([(t0,y0),(t1,y1),(t1,low),(t0,low)])
       paintwall([(t0,high),(t1,high),(t1,h0),(t0,h0)])
       frame=[(t0,low),(t1,low),(t1,high),(t0,high)]
       depth=.013
       for jj,(v0,v1) in enumerate(zip(frame,frame[1:]+frame[:1])):
        quad(17,[loc(*v0),loc(*v1),loc(*v1,depth),loc(*v0,depth)],[[0,1,0],-along,[0,-1,0],along][jj],55)
       quad(21,[loc(*v0,depth) for v0 in frame],nx,64,5)
       quad(17,[loc(*v0,depth+.003) for v0 in frame],nx,34)
     for jj in range(4):
      k=(j+1+jj)%20;l=(k+1)%20
      def corner(idx,t,high):
       xx,zz=ring0[idx];h=h0 if high else top(xx,zz)
       return add(6,[xx,h,zz],radial(idx),walluv(side,span+t*.118*pi/8,h))
      face(6,[corner(k,jj,0),corner(l,jj+1,0),corner(l,jj+1,1),corner(k,jj,1)],radial(k))
    # Match the existing edge returns at either end
    for side,ids0 in enumerate(rails):
     sign=1 if side==0 else -1
     def edgeid(G,x,z):
      ids=np.unique(boundary(6,component(6,G)))
      return ids[np.argmin((P[ids,0]-sign*x)**2+(P[ids,2]-z)**2)]
     railid=[7692,7764][side]
     seq=[edgeid(862,1.046,-4.325),seam[-1 if not side else 0],ids0[0],edgeid(railid,1.032,-4.32 if not side else -4.132),edgeid(railid,1.046,-4.323)]
     edgepts=[m.pos(6,j) for j in seq]
     def length(i,j):return np.linalg.norm(edgepts[i]-edgepts[j])
     eu={3:np.array([0.,0.]),1:np.array([length(1,3),0.])}
     def unfold(i,j,k,sense):
      e=unit(eu[j]-eu[i]);L=length(i,j);r=length(k,i);p=(r*r+L*L-length(k,j)**2)/(2*L)
      eu[k]=eu[i]+p*e+sense*np.sqrt(max(0,r*r-p*p))*np.array([-e[1],e[0]])
     unfold(3,1,0,sign);unfold(3,1,2,-sign);unfold(3,0,4,sign)
     rr=[add(6,p,norm(p[0],p[2]),eu[j]*[.05286,.10572]+[.837,.231+.018*side]) for j,p in enumerate(edgepts)]
     for ff in [[0,3,1],[1,2,3],[0,4,3]]:
      if np.linalg.det(np.array([eu[j]-eu[ff[0]] for j in ff[1:]]))<0:ff.reverse()
      if set(ff)=={0,1,3}:
       A,B0,C=[edgepts[j] for j in ff];no=unit(np.cross(C-A,B0-A))
       m.faces[6].append([add(6,edgepts[j],no,eu[j]*[.05286,.10572]+[.837,.231+.018*side]) for j in ff])
      else:m.faces[6].append([rr[j] for j in ff])
    xx,yy,zz=center(0)
    for fi in np.where((zz>5.48)&(zz<5.497)&(yy>3.49)&(abs(xx)>.798))[0]:
     ids=[]
     for j in a.t(0)[fi]:
      x,y,z=a.x(0)[j];u,v=uvroof(x,z)
    
      ids.append(add(6,[x,y,z],a.x(0,17)[j],[u,v]))
     face(6,ids,[0,1,0])
    # Fit original shadow skin within the new roof.
    for j in np.unique(m.faces[1]):
     x,y,z=a.x(1)[j]
     if y>3.485 and z<-1.3 and abs(x)<1.06 and y>top(x,z)-.008:
      set3(1,j,0,[x,top(x,z)-.008,z])
    for k in range(len(m.p)):
     assert len(m.faces[k]),k
    # Derive tangents from painted island axes, never edit a retained vertex.
    T={}
    for tri in m.faces[6][len(a.t(6))-1212:]:
     pts=np.array([m.pos(6,j) for j in tri])
     tex=np.array([np.frombuffer(m.rows[6][j],'f4',2,52) for j in tri],float)
     tangent=np.linalg.solve(tex[1:]-tex[:1],pts[1:]-pts[:1])[0]
     for j in tri:
      if j>=len(a.x(6)):T[j]=T.get(j,0)+unit(tangent)
    for j,vec in T.items():
     n=unit(np.frombuffer(m.rows[6][j],'f4',3,12).astype(float))
     set3(6,j,24,unit(vec-n*(n@vec)))
    print('total',sum(len(np.unique(g)) for g in m.faces),sum(map(len,m.faces)),flush=True)
    m.save(destination)


if __name__=='__main__':
    if '--' in sys.argv:
        sys.argv=[__file__,*sys.argv[sys.argv.index('--')+1:]]
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('generated_cab',type=Path)
    p.add_argument('new_cab',type=Path)
    args=p.parse_args()
    apply(args.generated_cab,args.new_cab)
