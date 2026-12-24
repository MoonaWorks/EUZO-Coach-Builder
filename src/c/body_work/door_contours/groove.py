from prepare_door_contours import *
import body_mesh
body_mesh.out=stage
hatch=Edit(stage/'handle'/path(A));hatch.q=A
cab=Edit(f)
def smooth(x):
 t=max(0,min(1,x));return t*t*(3-2*t)
def curve(y):
 t=y-.79
 return .774+.190*t-.040*t*t-.026*smooth((y-3.14)/.27)
def indent(x,y):
 u=(abs(x)-curve(y))/.031
 return .0055*max(0,1-u*u)**2*smooth((3.404-y)/.095)*smooth((y-.785)/.034)
for m,i,y0 in [(hatch,0,1.43352),(cab,6,0.)]:
 def finish(z):
  z=z.copy();x=z[0];y=z[1]+y0;sign=1 if m is hatch else -1
  if m is hatch:
   z[1]+=.0055*min(1,max(0,(.882-y)/.072))-.004*min(1,max(0,(y-1.83)/.06))
   z[0]-=np.sign(x)*.004*smooth((abs(x)-1.015)/.048)
  depth=indent(x,y)
  if m is hatch and depth>0:z[2]+=.000010*max(0,z[5])*smooth((.855-y)/.02)*smooth((y-.785)/.017)
  if depth and (m is hatch or z[2]>6.10):
   z[2]+=sign*depth
   if abs(z[5])>.15:
    z[3:6]=unit(z[3:6]+np.array([indent(x+.0002,y)-indent(x-.0002,y),indent(x,y+.0002)-indent(x,y-.0002),0])*2500)
    z[6:9]=unit(z[6:9]-z[3:6]*np.dot(z[6:9],z[3:6]))
  return row(i,m,z)
 faces=[];m.faces[i]=faces
 for t in m.t(i):
  p=m.x(i)[t];ys=p[:,1]+y0;xs=abs(p[:,0]);lo=min(ys);hi=max(ys)
  region=hi>=.79 and lo<3.405 and max(xs)>.738 and (min(xs)<1.05 or min(p[:,0])<0<max(p[:,0])) and (m is hatch or max(p[:,2])>6.10)
  if not region and (m is cab or (lo>.882 and hi<1.83 and max(xs)<1.015)):
   faces.append(t.tolist());continue
  parts=[[data(i,m,j) for j in t]]
  if m is hatch:
   for y in [.792,.81,.83,.85,.865,.882,1.83,1.85,1.87,1.89]:
    if lo<y<hi:parts=[piece for poly in parts for piece in split(poly,lambda z:z[1]+y0-y) if len(piece)>2]
  if region:
   side=np.sign(p[:,0].mean())
   def distance(z):return side*z[0]-curve(z[1]+y0)
   ds=[distance(z) for z in parts[0]]
   if min(ds)<.035 and max(ds)>-.035:
    for y in np.arange(.89,3.41,.045):
     if lo<y<hi:parts=[piece for poly in parts for piece in split(poly,lambda z:z[1]+y0-y) if len(piece)>2]
    for offset in [-.031,-.025,-.019,-.012,-.006,0,.006,.012,.019,.025,.031]:
     pieces=[]
     for poly in parts:
      ds=[distance(z)-offset for z in poly]
      if min(ds)<-1e-9 and max(ds)>1e-9:pieces.extend(k for k in split(poly,lambda z:distance(z)-offset) if len(k)>2)
      else:pieces.append(poly)
     parts=pieces
  for poly in parts:emit(m,i,poly,finish)
 print(i,len(m.rows[i]),len(faces))
 m.save()

