from pmg import *
from collections import Counter
def height(m,k,xs,zs,offset=0):
 p=m.x(k)+offset;v=p[m.t(k)];q=v[(v[:,:,1].max(1)>3.3)&(v[:,:,2].min(1)<max(zs))&(v[:,:,2].max(1)>min(zs))]
 h=np.zeros((len(zs),len(xs)))
 for A,B,C in q:
  u=B-A;v=C-A;den=u[0]*v[2]-u[2]*v[0]
  if abs(den)<1e-10:continue
  x=xs[None,:]-A[0];z=zs[:,None]-A[2];s=(x*v[2]-z*v[0])/den;t=(z*u[0]-x*u[2])/den
  h=np.maximum(h,np.where((s>=-1e-6)&(t>=-1e-6)&(s+t<=1.000001),A[1]+s*u[1]+t*v[1],0))
 return h
def fix(a,b,destination,windscreen,paint,new0):
 m=Edit(b.q,b.md)
 fc=b.t(6);uv=b.uv(6,1);pos=b.x(6)
 from collections import Counter
 gs={k:next(g for g,ids,p in groups(b,k,0) if g[0]==j) for k,j in [(7,0),(0,21)]}
 def key(p):return tuple(p.round(5))
 def edges(k,G):
  pp=b.x(k);f=b.t(k)[G];return Counter(tuple(sorted([key(pp[x]),key(pp[y])])) for t in f for x,y in zip(t,np.roll(t,1)))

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
 # Resolve the two symmetric fans from the generated rear-joint topology.
 offsets=[316,349,350,351,361,362,363,364]
 ids=np.array(offsets)+new0
 sub=fc[ids];unique,inverse=np.unique(sub,return_inverse=True)
 assert len(unique)==10 and np.all(pos[unique,2]>.37)
 a1,b1,er=sub[0];mid,l1,el=sub[1];a2,center,e2=sub[2];b2,na,e3=sub[3]
 e4,l2,mid2=sub[4]
 assert (e2,e3,e4,na,mid2)==(el,el,er,a2,mid)
 assert np.array_equal(sub[5:],[[mid,el,er],[el,center,er],[a1,er,center]])
 for e,l,middle,narrow,outer in [(el,l1,center,a2,b2),(er,l2,center,a1,b1)]:
  for tri in [[mid,l,narrow],[mid,narrow,middle],[l,outer,narrow],[l,e,outer]]:
   if det(uv[[tri]])[0]<0:tri.reverse()
   new.append(tri)
 for j,tri in zip(ids,new):m.faces[6][j]=tri
 # Reuse the two return strips and extend paint from the fixed edge
 from unwrap_roof_uv import unwrap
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
 print('uv',len(faces),sum(pinned),np.where(det(tex[faces])<=0)[0],len(collision(tex[faces],tex[faces],True)),len(collision(tex[faces],uv[fc])))
 for tri,(k,fi) in zip(faces,source):
  ids=[]
  for v,j in zip(tri,b.t(k)[fi]):
   p=coords[v];n=unit0(b.x(k,17)[j]);u,w=tex[v]
   t=unit0(np.cross([1.,0,0],n))
   raw=struct.pack('<10f4B6f',*p,*n,*t,-1,108,108,108,255,76.86*u,38.43*w,u,w,u,.5+.5*w)
   ids.append(m.add(6,raw))
  m.faces[6].append(ids)
 m.save(destination,True)
 r=M(destination,b.md)
 xs=np.linspace(-.94,.94,240);zs=np.linspace(-4.82,-3.73,140)
 h=height(r,6,xs,zs);H=np.maximum(*[height(windscreen,k,xs,zs) for k in [0,1]])
 mask=H>3.48
 print('clearance',np.min((h-H)[mask]),sum((h[mask]<H[mask])))
 print('center',height(r,6,np.array([-.45,-.15,0,.15,.45]),np.array([.5,2.16,3.5])).round(4))


 def records(m0,k,ix):
  rr=[t.tobytes() for t in attr(m0,k)]
  return [tuple(rr[j] for j in tri) for tri in m0.t(k)[ix]]
 for k in range(len(b.p)):
  assert r.t(k).max()<len(r.x(k)) and np.isfinite(r.x(k)).all()
  if k==6:continue
  ids=np.delete(np.arange(len(b.t(k))),gs.get(k,[]))
  assert records(r,k,slice(None))==records(b,k,ids),k
 assert b.d[112:b.h[21]]==r.d[112:r.h[21]]
 assert np.array_equal(b.p[:,4],r.p[:,4])
 assert np.array_equal(b.x(6,18,6),r.x(6,18,6)[:len(pos)])
 diff=np.where(np.any(attr(r,6)[:len(pos)]!=attr(b,6),1))[0]
 assert (pos[diff,2]<-3.44).all() and (pos[diff,1]>3.49).all()
 ix=np.where((r.t(6)[:len(fc)]!=fc).any(1))[0]
 assert len(ix)==8 and np.all(pos[fc[ix],2]>.37)
 for j in [2,4]:
  u=r.x(6,18,6)[:,j:j+2][r.t(6)].astype(float)
  n=np.r_[ix,np.arange(len(fc),len(u))]
  assert (det(u[n])>0).all() and not collision(u[n],u[n],True)
  assert not collision(u[n],np.delete(u,n,0))
  for mm,k in paint():
   if mm.q==a.q and k==6:continue
   if mm.p[k,15]-mm.p[k,18]+mm.p[k,16]<4*(j+2):continue
   assert not collision(u[n],mm.x(k,18,6)[:,j:j+2][mm.t(k)]),mm.q
 assert np.all((tex>=0)&(tex<=1))
 assert (h[mask]>H[mask]).all()
 assert b.d==b.q.read_bytes()
 assert r.p[:,0].sum()==b.p[:,0].sum()
 print('ok',len(diff),r.p[:,1].sum(),r.p[:,0].sum()//3)
 return r,float(np.min((h-H)[mask]))

