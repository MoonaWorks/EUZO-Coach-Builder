from prepare_body_mesh import *
def deform(p,q,i):
 x,y,z=p.T;X=abs(x);new=p.copy()
 if q in [door,anim]:
  if q==anim and i not in (2,4,7,11,14,15,16,21,22,23):return new
  w=np.interp(-x,[1.11,1.19],[0,1])*np.interp(z,[-5.25,-5.225,-5.04,-4.84,-4.62,-4.51,-4.47,-4.418,-4.41],[0,.008,.031,.066,.101,.105,.080,0,0])
  if q==door and i==rail_id:w*=0
  dy=w*np.interp(z,[-5.175,-5.04,-4.62,-4.50],[0,1,1,0])*np.interp(y,[.78,.98,1.22,1.52,1.74],[0,.85,1,.35,0])
  new[:,1]-=dy
  new[:,0]+=dy*np.interp(y,[.5,.95,1.18,1.5],[.07,.048,.034,.01])
  return new
 if q==inside and i not in (0,5,9,13,14):return new
 if q==f and i not in (0,1,6,7,9,17,18,23):return new
 if q==inter and i not in (0,1,2,3,4):return new
 h=[1.371,1.57,1.77,1.98,2.19,2.296,2.512,2.733,2.959,3.191,3.312,3.49]
 lo=np.interp(y,h,[-4.209,-4.075,-3.945,-3.821,-3.701,-3.644,-3.535,-3.437,-3.352,-3.284,-3.255,-3.402])
 hi=np.interp(y,h,[-4.207,-4.01,-3.852,-3.700,-3.554,-3.484,-3.35,-3.227,-3.116,-3.03,-2.992,-3.19])
 l=np.interp(y,[1.371,1.57,2.19,2.296,3.312,3.49],[-4.209,-4.14,-4.025,-4.02,-4.03,-4.14])
 r=np.interp(y,[1.371,1.57,2.19,2.296,3.312,3.49],[-4.207,-4.035,-3.755,-3.74,-3.75,-3.91])
 anchor=np.minimum(l-.045,np.interp(y,[1.371,1.6,2.15],[-4.31,-4.20,-4.09]))
 k=(z>anchor)&(z<-2.48)&(X>.94)&(y>1.371)&(y<3.505)
 shift=np.where(z<lo,(l-lo)*(z-anchor)/(lo-anchor),np.where(z>hi,(r-hi)*(-2.48-z)/(-2.48-hi),l-z+(r-l)*(z-lo)/(hi-lo)))
 extra=np.clip((-3.21-hi)/.29,0,1)
 shift-=extra*.308*np.clip(np.minimum((z-hi)/np.maximum(.01,-3.236-hi),(-2.48-z)/.756),0,1)*np.interp(y,[2.0,2.21,2.6],[0,1,1])
 weight=np.interp(X,[.94,1.025],[0,1]) if q==f else np.interp(X,[1.0,1.112],[0,1])
 new[k,2]+=shift[k]*weight[k]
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
 out10=Path('work/deform_body');out10.mkdir()
 for q,o in [(door,0)]:
  m=M(q);assert m.d==(base/path(q)).read_bytes()
  rail_id,=[i for i,r in enumerate(m.p) if r[0]==698*3]
  paint_id,=[i for i,r in enumerate(m.p) if r[3]==3 and r[0]==76*3]
  offsets=constrain(m,q,o)
  d=bytearray(m.d)
  for i,a0 in enumerate(m.p):
   p=m.x(i).astype(float)+o;new=deform(p,q,i);k=(new!=p).any(1)
   if offsets:
    for j in np.where(k)[0]:new[j,2]=p[j,2]+offsets[tuple(p[j])]
   if not k.any():continue
   np.ndarray((len(p),3),'f4',d,a0[16],(a0[15],4))[k]=(new-o)[k]
   if (q==f and i==6) or (q==door and i==paint_id):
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






shutil.copyfile(door.with_suffix('.pmd'),(out10/path(door)).with_suffix('.pmd'))
