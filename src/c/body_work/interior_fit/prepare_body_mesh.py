from context import *
stage_input(9)
from fit_door_seams import *
base=root
out10=Path('work/rbase')
models=[(f,0),(door,0),(anim,intoff),(inside,intoff),(inter,extoff)]
def deform(p,q,i):
 x,y,z=p.T;X=abs(x);new=p.copy()
 if q in [door,anim]:
  if q==anim and i not in (2,4,7,11,14,15,16,21,22,23):return new
  edge=np.interp(z,[-5.25,-5.03,-4.82,-4.61,-4.414],[.902,.98,1.06,1.15,1.245])
  target=np.interp(z,[-5.25,-5.03,-4.82,-4.61,-4.515,-4.414],[.694,.706,.735,.785,.887,1.17])
  w=np.interp(-x,[1.11,1.19],[0,1])*np.interp(z,[-5.34,-5.235,-4.414,-4.39],[0,1,1,0])
  dy=w*(edge-target)*np.maximum(0,np.minimum((y-.36)/(edge-.36),(1.91-y)/(1.91-edge)))
  new[:,1]-=dy
  new[:,0]+=dy*np.interp(y,[.4,.7,1.,1.2,1.55],[.1,.083,.064,.044,.014])
  return new
 if q==inside and i not in (0,5,9,13,14):return new
 if q==f and i not in (0,1,6,7,9,17,18,23):return new
 if q==inter and i not in (0,1,2,3,4):return new
 h=[1.371,1.57,1.77,1.98,2.19,2.296,2.512,2.733,2.959,3.191,3.312,3.49]
 lo=np.interp(y,h,[-4.209,-4.075,-3.945,-3.821,-3.701,-3.644,-3.535,-3.437,-3.352,-3.284,-3.255,-3.402])
 hi=np.interp(y,h,[-4.207,-4.01,-3.852,-3.700,-3.554,-3.484,-3.35,-3.227,-3.116,-3.03,-2.992,-3.19])
 l=np.interp(y,[1.371,1.57,2.19,2.296,3.312,3.49],[-4.349,-4.35,-4.355,-4.355,-4.34,-4.32])
 r=np.interp(y,[1.371,1.57,2.19,2.296,3.312,3.49],[-4.347,-4.265,-4.003,-3.99,-4.105,-4.09])
 anchor=-4.385
 k=(z>anchor)&(z<-2.48)&(X>.94)&(y>1.22)&(y<3.505)
 shift=np.where(z<lo,(l-lo)*(z-anchor)/(lo-anchor),np.where(z>hi,(r-hi)*(-2.48-z)/(-2.48-hi),l-z+(r-l)*(z-lo)/(hi-lo)))
 extra=np.clip((-3.21-hi)/.29,0,1)
 shift-=extra*.407*np.clip(np.minimum((z-hi)/np.maximum(.01,-3.236-hi),(-2.48-z)/.756),0,1)*np.interp(y,[2.0,2.21,2.6],[0,1,1])
 weight=np.interp(X,[.94,1.025],[0,1]) if q==f else np.interp(X,[1.0,1.112],[0,1])
 if q==f and i==6:weight*=np.interp(y,[1.43,1.435],[0,1])
 new[k,2]+=shift[k]*weight[k]*np.interp(y[k],[1.22,1.366],[0,1])
 return new
def constrain(m,q,o):
 if q in (door,anim):return {}
 rows=[];ids={};pos=[];dz=[]
 for i in range(len(m.p)):
  p=m.x(i).astype(float)+o;d=deform(p,q,i)[:,2]-p[:,2];w=m.t(i)
  for face in w[(d[w]!=0).any(1)]:
   row=[]
   for j in face:
    key=tuple(p[j])
    if key not in ids:ids[key]=len(pos);pos.append(p[j]);dz.append(d[j])
    row.append(ids[key])
   rows.append(row)
 w=np.array(rows);p=np.array(pos);d=np.array(dz)
 a,b,c=p[w].transpose(1,0,2);n=np.cross(b-a,c-a)
 g=np.stack([np.cross(n,j)[:,2] for j in [c-b,a-c,b-a]],1)
 g*=d[w]!=0
 nn=(n*n).sum(1)
 for k in range(1500):
  bad=np.where((d[w]*g).sum(1)<-.90*nn)[0]
  if not len(bad):break
  for j in bad:
   step=(-.875*nn[j]-d[w[j]]@g[j])/(g[j]@g[j])
   if step>0:d[w[j]]+=g[j]*step
 print(q.name,k,len(bad),max(abs(d-np.array(dz))))
 return {key:d[j] for key,j in ids.items()}
if __name__=='__main__':
 out10.mkdir()
 for q,o in models:
  if q in (door,anim):continue
  m=M(base/path(q))
  offsets=constrain(m,q,o)
  d=bytearray(m.d)
  for i,a0 in enumerate(m.p):
   p=m.x(i).astype(float)+o;new=deform(p,q,i);k=(new!=p).any(1)
   if offsets:
    for j in np.where(k)[0]:new[j,2]=p[j,2]+offsets[tuple(p[j])]
   if not k.any():continue
   np.ndarray((len(p),3),'f4',d,a0[16],(a0[15],4))[k]=(new-o)[k]
   if (q==f and i==6) or (q==door and i==7):
    uv=np.ndarray((len(p),6),'f4',d,a0[18],(a0[15],4))
    sel=k&(p[:,1]<2.25)&(abs(p[:,0])>1.22)
    uv[sel,2]+=(new[sel,2]-p[sel,2])*.05286
    if q==door:uv[sel,3]+=(new[sel,1]-p[sel,1])*.1057
   w=m.t(i);w=w[k[w].any(1)]
   def cross(x):
    a1,b1,c1=x[w].transpose(1,0,2);return np.cross(b1-a1,c1-a1)
   c=cross(p);e=cross(new);bad=((c*e).sum(1)<-1e-12)
   if bad.any():print(q.stem,i,sum(bad),p[w[bad][0]].round(3).tolist(),new[w[bad][0],2].round(3))
   pts=new-o;start=m.h[21]+100*i+20;bounds=np.frombuffer(d,'f4',10,start);bounds[4:7]=pts.min(0);bounds[7:]=pts.max(0);bounds[:3]=(bounds[4:7]+bounds[7:])/2;bounds[3]=np.linalg.norm(pts-bounds[:3],axis=1).max()+1e-5
  dst=out10/path(q);dst.parent.mkdir(exist_ok=True,parents=True);dst.write_bytes(d)









