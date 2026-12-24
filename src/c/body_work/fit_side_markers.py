from pathlib import Path
import sys,os,struct
w=Path(sys.argv[1]);os.environ['BUILD_INPUT']=str(w/'resultpaint1')
from shape_body import *
from merge import merge
body_mesh.out=w/sys.argv[2];body_mesh.out.mkdir()
m=Edit(f)
def choose(n,uv,ref):
 k,=[i for i,p in enumerate(m.p) if p[0]==n*3 and p[3]==uv and m.refs[i][0].endswith(ref)]
 return k
frame=choose(6407,1,'d7786c383ffefc8f.mat');lamp=choose(2522,2,'d7253cf8b13aa7e0.mat')
disabled=[]
for j in range(m.h[5]):
 off=j*44;X,Y,Z=struct.unpack_from('<3f',m.loc,off+8);hook=struct.unpack_from('<i',m.loc,off+40)[0]
 if hook<0:continue
 name=m.d[m.h[22]+hook:].split(bytes(1))[0]
 if name==b'flare.vehicle.orangel' and abs(Y-.834)<.001 and abs(abs(X)-1.269)<.001:
  disabled.append(j);struct.pack_into('<i',m.loc,off+40,-1)
assert len(disabled)==11,disabled
# Use the rearmost Step9 marker on each flank as the assembly template.
# Side locations and stand-off measured from the existing design, metres.
for side in (-1,1):
 for i,total in [(frame,120),(lamp,160)]:
  t=m.t(i);x=m.x(i)[t]
  candidates=(abs(x[:,:,1]-.537)<.043).all(1)&(side*x[:,:,0]>1.2).all(1)&(x[:,:,2]>1).all(1)&(x[:,:,2]<1.4).all(1)
  assert sum(candidates)==total
  zc=x[candidates,:,2].astype(float).mean()
  for station,inset in [(3.950,.0109644),(5.400,.001362)]:
   shift=np.array([-side*inset,-.057,station+.0005*(side>0)-zc])
   for tri0 in t[candidates]:
    indices=[]
    for k in tri0:
     raw=bytearray(m.rows[i][k]);struct.pack_into('<3f',raw,0,*(m.x(i)[k]+shift));indices.append(m.add(i,raw))
    m.faces[i].append(indices)
m.save()
q=body_mesh.out/path(f);raw,h,P=geom(q)
assert np.array_equal(P[:,4],m.p[:,4])
for i,p in enumerate(P):
 t=tri(raw,p);n=len(m.t(i))
 assert np.array_equal(arr(raw,p,16,3)[t[:n]],m.x(i)[m.t(i)])
 if len(t)==n:continue
 t=t[n:];x=arr(raw,p,16,3)[t].astype(float);no=arr(raw,p,17,3)[t]
 assert (np.sum(np.cross(x[:,2]-x[:,0],x[:,1]-x[:,0])*no.mean(1),axis=1)>0).all()
 assert (abs(np.linalg.norm(no,axis=2)-1)<.001).all()
 for j in range(p[3]):
  u=arr(raw,p,18,p[3]*2)[t,2*j:2*j+2].astype(float)
  print(i,j,'flat',sum(abs(np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0]))<1e-12))
merge(w/('candidate'+sys.argv[2]),root,body_mesh.out)
