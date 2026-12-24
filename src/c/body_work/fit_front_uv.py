from pathlib import Path
import os,sys
os.environ['BUILD_INPUT']=os.environ['PHASE_IN']='work/step11C'
os.environ['PHASE_OUT']=sys.argv[1]
sys.path.insert(0,str(Path(__file__).parent/'rt'))
from shape_body import *
import body_uv as qc,rtbase as rt
from door_uv_layout import fast_uv
qc.collision=fast_uv
rt.out.mkdir()
putraw=rt.put
rt.put=lambda k,b:putraw(k,b) if str(k).endswith('.pmg') else None
atlas=qc.Atlas()
for name in ('f_bumper','f_intake_cab','f_light'):
 q,=root.rglob(name+'/*.pmg');m=rt.Edit(q)
 if name=='f_bumper':
  qc.repair(m,0,atlas,rt.M(Path('work/initialB')/q.relative_to(root)))
 for i,p in enumerate(m.p):
  if name=='f_bumper' and i==0:continue
  t=m.t(i);x=m.x(i)[t].astype(float);n=m.x(i,17)[t]
  cross=np.cross(x[:,2]-x[:,0],x[:,1]-x[:,0]);a=np.linalg.norm(cross,axis=1);assert a.min()>1e-12
  flip=(cross*n.mean(1)).sum(1)<=0
  uv=m.x(i,18,p[3]*2)[t].astype(float)
  cut=abs(np.cross(uv[:,1,:2]-uv[:,0,:2],uv[:,2,:2]-uv[:,0,:2]))<1e-12
  # Lamp palette lookup is constant by design. Never interpolate across cells.
  if (name=='f_light' and i in [0,7,8]) or (name=='f_bumper' and i==5):
   assert (np.ptp(uv[:,:,:2],axis=1)<1e-6).all()
   cut[:]=False
  print(name,i,sum(flip),sum(cut))
  for j in np.where(flip|cut)[0]:
   u=uv[j].copy();fn=cross[j]/a[j]
   if cut[j]:
    if name=='f_light':
     assert i==4
     a0,b0=next((k,(k+1)%3) for k in range(3) if np.array_equal(u[k],u[(k+1)%3]))
     c0=3-a0-b0
     for off in (0,2):
      y=u[c0,off:off+2]-u[a0,off:off+2];assert np.linalg.norm(y)>1e-4
      u[b0,off:off+2]+=np.array([-y[1],y[0]])/np.linalg.norm(y)*.0001*(-1 if x[j,0,0]<0 else 1)
    else:
     assert 'maintruckpaint_black' in m.mat(p[4])
     z=np.delete(x[j],np.argmax(abs(fn)),axis=1)
     u=u.mean(0)+(z-z.mean(0))*.07
   for k,l in enumerate(t[j]):
    raw=bytearray(m.rows[i][l])
    if flip[j]:struct.pack_into('<3f',raw,12,*fn)
    if cut[j]:struct.pack_into('<%df'%len(u[k]),raw,p[18]-p[16],*u[k])
    m.faces[i][j][k]=m.add(i,raw)
 m.save()
 b,h,P=geom(rt.out/q.relative_to(root))
 assert b[h[18]:h[21]]==m.d[m.h[18]:m.h[21]]
 for i,p in enumerate(P):
  assert p[4]==m.p[i,4] and np.array_equal(arr(b,p,16,3)[tri(b,p)],m.x(i)[m.t(i)])
