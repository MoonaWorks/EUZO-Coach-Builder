from rtbase import *
sys.path.insert(0,str(here.parent))
from uv_geometry import fast_uv
q,=root.rglob('cab_*.pmg')
m=Edit(q);prev=M(Path(os.environ['S11'])/q.relative_to(root))
def uvslots(uv):
 grid=np.zeros((512,1024),bool)
 for path0 in root.rglob('*.pmg'):
  mob=M(path0)
  for k,p in enumerate(mob.p):
   if p[3]!=3:continue
   u=mob.x(k,18,6)[mob.t(k)]
   for j in (2,4):
    a=u[:,:,j:j+2]
    lo=np.maximum(0,np.floor(a.min(1)*[1024,512]).astype(int)-1)
    hi=np.ceil(a.max(1)*[1024,512]).astype(int)+1
    for (x,y),(r,s) in zip(lo,hi):grid[y:s,x:r]=True
 span=np.ceil(np.ptp(uv,axis=(0,1))*[1024,512]).astype(int)+4
 for j in range(512-span[1]):
  a=np.flatnonzero(np.diff(np.r_[1,grid[j:j+span[1]].any(0),1]))
  ok=np.where(a[1::2]-a[::2]>=span[0])[0]
  if len(ok):return (np.array([a[2*ok[0]],j])+2)/[1024,512]-uv.min((0,1))
 raise ValueError('no free island')
for i in (6,7,8,14):
 p=m.p[i];t=m.t(i);x=m.x(i)[t].astype(float);n=m.x(i,17)[t]
 cr=np.cross(x[:,2]-x[:,0],x[:,1]-x[:,0]);bad=(cr*n.mean(1)).sum(1)<=0
 old={bytes(v) for v in np.ndarray((prev.p[i,1],p[15]),'u1',prev.d,prev.p[i,16])[prev.t(i)]}
 changed=np.array([bytes(v) not in old for v in np.ndarray((p[1],p[15]),'u1',m.d,p[16])[t]])
 uv=m.x(i,18,2*p[3])[t].astype(float)
 flat=abs(np.cross(uv[:,1,:2]-uv[:,0,:2],uv[:,2,:2]-uv[:,0,:2]))<1e-12
 if i==6:
  a=uv[:,:,2:4];hits=fast_uv(a[changed],a[~changed])
  ids=np.where(changed)[0][np.unique([k for k,l in hits])]
  assert len(ids)==2 and (x[ids,:,0]>1.20).all()
  shift=uvslots(a[ids])
 else:ids=np.where((bad|flat)&changed)[0]
 print(i,len(ids))
 for j in ids:
  fn=cr[j]/np.linalg.norm(cr[j]);axis=np.argmax(abs(fn))
  points=np.delete(x[j],axis,axis=1);u=.5+(points-points.mean(0))*(1 if i==8 else .15)
  for a0,k in enumerate(t[j]):
   row=bytearray(m.rows[i][k])
   if bad[j]:struct.pack_into('<3f',row,12,*fn)
   if i==6:struct.pack_into('<2f',row,52,*(uv[j,a0,2:4]+shift))
   elif flat[j]:struct.pack_into('<2f',row,28,*u[a0])
   m.faces[i][j][a0]=m.add(i,row)
m.save()
b=M(out/path(q))
for i in range(len(m.p)):
 assert np.array_equal(b.x(i)[b.t(i)],m.x(i)[m.t(i)])
