from pmg import *
def painted(root,stock):
 for path in root.rglob('*.pmg'):
  m=M(path)
  for k in range(len(m.p)):
   ref=materialref(m,m.p[k,4]).lstrip('/')
   p=root/ref
   if not p.exists():p=stock/ref
   if 'eut2.truckpaint' in p.read_text() and m.p[k,18]>=0:yield m,k

def validate(a,b,paint,new0):
 fc=b.t(6);uv=b.uv(6,1);pos=b.x(6)
 def atlas():
  for m,k in paint():
   if m.p[k,15]<52:continue
   u=m.x(k,18,4)[:,2:][m.t(k)]
   if k==6 and m.q==a.q:
    keep=np.ones(len(u),bool)
    for g,ids,p in groups(m,k,0):
     if g[0] in (845,847,853):keep[g]=False
    u=u[keep]
   yield m,k,u
 from collections import Counter
 def faces(m,k):
  rows=[v.tobytes() for v in attr(m,k)]
  return Counter(tuple(rows[j] for j in tri) for tri in m.t(k))
 for k in range(len(a.p)):
  assert len(b.t(k)) and b.t(k).max()<len(b.x(k)) and np.isfinite(b.x(k)).all()
  if k not in [0,1,4,5,6,7,8,9,17,21,23]:assert faces(a,k)==faces(b,k),k
  else:
   s0=faces(a,k)-faces(b,k);s1=faces(b,k)-faces(a,k)
   for F in [s0,s1]:
    if F:
     q=np.array([[struct.unpack_from('<3f',v) for v in tri] for tri in F])
     assert q[:,:,1].max(1).min()>3.34
     if k==7:assert q[:,:,2].max()<6.34
 assert a.d[112:a.h[21]]==b.d[112:b.h[21]]
 assert (a.p[:,4]==b.p[:,4]).all()
 new=fc[new0:]
 u=uv[new].astype(float);old=np.concatenate([v for m,k,v in atlas()])
 assert (det(u)>0).all() and not collision(u,u,True) and not collision(u,old)
 assert np.all((u>=0)&(u<=1))
 assert np.array_equal(uv[fc[:new0]],next(t for m,k,t in atlas() if k==6 and m.q==a.q))
 q=pos[new];norm=b.x(6,17)[new].mean(1);cross=np.cross(q[:,2]-q[:,0],q[:,1]-q[:,0]);assert ((norm*cross).sum(1)>0).all()
 assert (np.abs(det(b.x(6,18,2)[new].astype(float)))>1e-10).all()
 alt=b.x(6,18,6)[new,4:6].astype(float);o=[]
 for m,k in paint():
  if m.p[k,15]-m.p[k,18]+m.p[k,16]<24:continue
  t=m.t(k);o.append(m.x(k,18,6)[:,4:6][t] if m.q!=a.q or k!=6 else b.x(6,18,6)[:,4:6][fc[:new0]])
 assert not collision(alt,np.concatenate(o)) and not collision(alt,alt,True)

def roof_metrics(m,start,stop):
 t=m.t(6)[start:stop]
 assert len(t)
 u=m.uv(6,1)[t].astype(float)
 d=det(u)
 pos=m.x(6)[t].astype(float)
 normal=m.x(6,17)[t].astype(float)
 tan=m.x(6,21)[t].astype(float)
 cross=np.cross(pos[:,2]-pos[:,0],pos[:,1]-pos[:,0])
 bad=lambda a:int(np.count_nonzero(a))
 return dict(faces=len(t),missing=bad(~np.isfinite(u).all((1,2))),
     degenerate=bad(abs(d)<=1e-12),flipped=bad(d<0),outside=bad((u<0)|(u>1)),
     normal=bad(~((normal.mean(1)*cross).sum(1)>0)),
     nonunit=bad(~(abs(np.linalg.norm(normal,axis=2)-1)<.001)),
     tangent=bad(~np.isfinite(tan)),bad_position=bad(~np.isfinite(pos)))

def audit_final(b,r,paint,new0):
 # Compare UV triangles by face, including the retained side of the seam.
 result={}
 for layer in (1,2):
  u=r.uv(6,layer)[r.t(6)].astype(float)
  assert np.array_equal(u[:new0],b.uv(6,layer)[b.t(6)[:new0]])
  new=u[new0:]
  blocks=[u[:new0]]
  for m,k in paint():
   if m.q.name=='cab_121h4_uk.pmg' and k==6:continue
   if m.p[k,18]-m.p[k,16]+8*(layer+1)>m.p[k,15]:continue
   blocks.append(m.uv(k,layer)[m.t(k)])
  hits=len(collision(new,new,True))+len(collision(new,np.concatenate(blocks)))
  assert not hits and np.isfinite(new).all() and (det(new)>0).all()
  result[str(layer)]=dict(overlap_pairs=hits,retained_equal=True,faces=len(new))
 return result
