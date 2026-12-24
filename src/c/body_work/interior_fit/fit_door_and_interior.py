from prepare_body_mesh import *
body_mesh.out=dst=Path('work/fit_door_and_interior');dst.mkdir()
source=Path('work/cut')/path(f)
if not source.with_suffix('.pmd').exists():shutil.copyfile(f.with_suffix('.pmd'),source.with_suffix('.pmd'))
c=Edit(source);c.q=f;d=Edit(Path('work/deform_body')/path(door));d.q=door
def part(faces,layers):
 i,=[i for i,a in enumerate(d.p) if a[0]==3*faces and a[3]==layers]
 return i
paint=part(76,3);frame=part(467,1);shadow=part(291,0)
assert d.p[paint,15]==76 and d.p[frame,15]==60 and d.p[shadow,15]==36
skip={part(j,1) for j in (354,132,26,24,698)}
assert refs(door)[part(132,1)]==refs(door)[part(26,1)]
skin={bytes(r[68:76]) for r in d.rows[paint]}
assert len(skin)==1
joint=next(iter(skin));assert joint[4]==255
loc,=[j for j in range(c.h[5]) if np.linalg.norm(np.array(struct.unpack_from('<3f',c.loc,j*44+8))-[-1.30,1.032,-3.988])<.01]
def recut(m,q,i,j,s):
 t=m.t(i);w=m.x(i)[t];x,y,z=w.mean(1).T
 sel=(s*x>1.21)&(z<-4.412)&(y>.52)&(y<1.36)
 m.faces[i]=t[~sel].tolist()
 zz=[-5.35,-5.22,-5.03,-4.88,-4.755,-4.68,-4.62,-4.57,-4.52,-4.46,-4.4]
 heights=[.677,.684,.745,.79,.839,.865,.895,.935,.994,1.09,1.239] if s<0 else [.72,.731,.756,.78,.807,.829,.861,.906,.975,1.078,1.248]
 def vertex(p):
  raw=bytearray(row(i,m,p))
  if q==door:raw[68:76]=weights
  return raw
 def dark(p):
  raw=vertex(p);raw[40:44]=bytes([56,56,56,255]);return raw[:52]+raw[68:]
 for face in t[sel]:
  weights=m.rows[i][face[0]][68:76]
  if q==door:assert all(m.rows[i][k][68:76]==weights for k in face)
  poly=[data(i,m,k)[:17].tolist()+list(data(i,m,k)[-4:]) for k in face]
  poly=[np.array(vv,float) for vv in poly]
  if max(vv[1] for vv in poly)<min(heights):m.faces[i].append(face.tolist());continue
  for limit in zz[1:]+[0]:
   seg,poly=split(poly,lambda p:p[2]-limit)
   if len(seg)>=3:
    paint,border=split(seg,lambda p:p[1]-np.interp(p[2],zz,heights))
    emit(m,i,paint,vertex);emit(m,j,border,dark)
   if not poly:break

recut(d,door,paint,frame,-1)
# B3 lens and light reflector to the animated front leaf
def lamp(p):
 x,y,z=p
 return np.array([-1.249+(x+1.265)*.60-.067*(y-1.033),.589+(y-1.033)*.81,-4.694+(z+4.0164)*1.34+.019*np.tanh((z+4.0164)/.009)])
for i in [1,12,13,24]:
 t=c.t(i);w=c.x(i)[t];x,y,z=w.mean(1).T;k=(x<-1.22)&(abs(z+4.016)<.08)&(abs(y-1.033)<.058)
 c.faces[i]=t[~k].tolist()
 if i==1:j=shadow
 else:
  a0=c.p[i].copy();a0[22]=a0[16]+a0[15];a0[23]=a0[22]+4;a0[15]+=8
  j=d.extra(a0,c.refs[i][0])
 for face in t[k]:
  ids=[]
  for idx in face:
   row0=bytearray(c.rows[i][idx]);p=lamp(c.x(i)[idx]);n=c.x(i,17)[idx]
   stretch=1.34+(.019/.009)/np.cosh((c.x(i)[idx,2]+4.0164)/.009)**2;n=unit([n[0]/.60,(n[1]+.067*n[0]/.6)/.81,n[2]/stretch])
   struct.pack_into('<6f',row0,0,*p,*n)
   if c.p[i,21]>=0:
    tg=struct.unpack_from('<3f',row0,24);struct.pack_into('<3f',row0,24,*unit([tg[0]*.60-.067*tg[1],tg[1]*.81,tg[2]*stretch]))
   ids.append(d.add(j,row0+joint))
  d.faces[j].append(ids)
struct.pack_into('<3f',c.loc,loc*44+8,-1.282,.589,-4.694)
# align the painted leading lip to the adjoining pillar
p=c.x(6);x,y,z=p.T
for j in np.where((abs(x)>1.235)&(y>1.251)&(y<1.43)&(z>-4.397)&(z<-4.065))[0]:
 a,b0,h=p[j];edge=np.interp(b0,[1.251,1.28,1.31,1.34,1.35,1.417,1.43],[-4.396,-4.333,-4.275,-4.221,-4.205,-4.09,-4.074])
 if abs(h-edge)>.025:continue
 target=np.interp(b0,[1.251,1.28,1.31,1.34,1.35,1.417,1.43],[-4.396,-4.367,-4.347,-4.331,-4.331,-4.315,-4.307])
 delta=target-edge - np.interp(b0,[1.35,1.37,1.417,1.43],[0,.012,.004,0])
 raw=bytearray(c.rows[6][j]);struct.pack_into('<f',raw,8,h+delta)
 uv=c.x(6,18,6)[j].copy();uv[[2,4]]+=delta*.05286;struct.pack_into('<6f',raw,44,*uv)
 c.rows[6][j]=raw
from skirt import skirt
skirt(c)
c.save()
# Align both glass faces, frame, seals and internal rail to the same line.
from railframe import frame
def rail(m,o,isint):
 for i in range(len(m.p)):
  pp=m.x(i)+o;x,y,z=(frame(m,i,pp,o) if isint else pp).T
  if (not isint and i in skip) or (isint and i not in [2,4,7,14,15,16,21,22,23]):continue
  k=(x<-1.09)&(z>-5.26)&(z<-4.385)&(y>1.29)&(y<2.54)
  w=np.interp(z,[-5.24,-5.15,-5.09,-4.53,-4.45,-4.435],[0,1,1,1,0,0])
  shift=np.interp(z,[-5.22,-5.12,-4.51,-4.43],[-.275,-.254,-.067,-.05])
  dy=(.305*(np.maximum(z,-5.10)+4.51)-.068)*np.interp(z,[-5.21,-5.14,-4.49,-4.46],[0,1,1,0])*np.interp(-x,[1.226,1.234],[0,1])*np.interp(y,[1.29,1.94,2.03,2.54],[0,1,1,0])
  dy+=.014*np.exp(-((z+5.119)/.003)**2-((y-2.024)/.004)**2)
  for idx in np.where(k)[0]:
   raw=bytearray(m.rows[i][idx]);struct.pack_into('<f',raw,4,m.x(i)[idx,1]+dy[idx]); 
   m.rows[i][idx]=raw
rail(d,0,False)
d.save()
mi=Edit(Path('work/deform_interior_animation')/path(anim));rail(mi,intoff,True)
raw=bytearray(mi.d)
for i,a0 in enumerate(mi.p):
 for j,vv in enumerate(mi.rows[i]):
  st=a0[16]+j*a0[15];raw[st:st+len(vv)]=vv
put(path(anim),raw)












