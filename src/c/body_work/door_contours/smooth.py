from prepare_door_contours import *
import body_mesh,shutil
srcdir=stage;stage=stage.parent/'test2'
stage.mkdir()
body_mesh.out=stage
def edit(q):
 m=Edit(srcdir/path(q));m.q=root/path(q);return m
cab=edit(f);b=edit(B);h=edit(A)
src=(source/'shape_cab.py').read_text()
exec(src[src.index('Y0='):src.index('def local')])
s7=Path(__file__).with_name('flush.py').read_text()
exec(s7[s7.index('def bottom'):s7.index('def surface')])
def change(m,i,j,p,n=None):
 rec=bytearray(m.rows[i][j]);struct.pack_into('<3f',rec,0,*p)
 if n is not None:
  n=unit(n);struct.pack_into('<3f',rec,12,*n)
  t=np.array(struct.unpack_from('<3f',rec,24))
  struct.pack_into('<3f',rec,24,*unit(t-n*np.dot(t,n)))
 m.rows[i][j]=rec
# lift the top hem; preserve all stamped faces
for j,pos in enumerate(h.x(0)):
 x,y,z=pos.astype(float);y+=1.43352
 if y<=1.81:continue
 amt=np.interp(abs(x),[0,.63,.76,.89,.97,1.015,1.06],[.0143,.014,.0105,.011,.010,.006,0])
 change(h,0,j,[x,y-1.43352+amt*smooth((y-1.81)/.086),z])
# remove old moulding and continue neighbouring truckpaint UV across its opening
p=cab.x(6).astype(float);n=cab.x(6,17).astype(float);uv=cab.x(6,18,6).astype(float)
ids=np.where((p[:,2]>6.07)&(abs(p[:,0])>.97)&(abs(p[:,0])<1.14)&(p[:,1]>1.86)&(n[:,2]>-.1))[0]
def axis(y):return np.interp(y,[1.90,2.14,2.37,2.54,2.74,2.95,3.16,3.37],[1.016,1.025,1.032,1.037,1.042,1.046,1.050,1.051])
def plane(x,y):
 sel=ids[p[ids,0]*x>0];X=p[sel];dist=np.hypot(X[:,0]-x,(X[:,1]-y)*.32)
 a=sel[np.argsort(dist)[:18]];w=1/(.008+np.hypot(p[a,0]-x,(p[a,1]-y)*.32))
 D=np.c_[p[a,0]-x,p[a,1]-y,np.ones(len(a))]
 fit=np.linalg.lstsq(D*w[:,None],uv[a]*w[:,None],rcond=None)[0]
 return fit[2]
def remap(x,y,z):
 u=abs(x)-axis(y);d=smooth((.024-abs(u))/.015)*smooth((y-1.90)/.04)*smooth((3.38-y)/.04)
 nz=np.interp(y,[1.9,2.14,2.37,2.54,2.74,2.95,3.16,3.37],[6.386,6.386,6.383,6.375,6.357,6.327,6.281,6.205])
 # level the lips without flattening the underlying longitudinal curvature
 normal=unit(np.array([np.sign(x)*(.145+u*3),np.interp(y,[1.9,2.4,2.75,3.12,3.38],[0,.03,.12,.245,.4]),1.]))
 return np.array([x,y,z+min(.003,max(-.003,nz-u*.145-z))*d]),normal,d
for j in ids:
 x,y,z=p[j];pos,nn,w=remap(x,y,z)
 if w>0:change(cab,6,j,pos,n[j]*(1-w)+nn*w)
old=cab.x(0);keep=[];count=0
for t in cab.t(0):
 tri=old[t];xs=abs(tri[:,0]);ys=tri[:,1]
 if not (min(xs)>.99 and max(xs)<1.09 and min(ys)>1.89 and max(ys)<3.369 and min(tri[:,2])>6.16):
  keep.append(t.tolist());continue
 face=[]
 for x,y,z in tri.astype(float):
  pos,nn,w=remap(x,y,z)
  face.append(cab.add(6,pack(cab,6,pos,nn,plane(x,y),125)))
 cab.faces[6].append(face);count+=1
cab.faces[0]=keep;print('trim',count)
# smooth skin from hatch line to bottom roll. Positive depth is inward.
def skin(a,y):
 t=.79-y
 d=dep(a,y)
 w=smooth((.86-abs(a))/.34)
 main=dep(a,.79)+.093*t+.068*t*t
 return d+(main-d)*w+.014*max(0,1-(y-bottom(a))/.038)**2*smooth((1.094-abs(a))/.14)
def seat(a,y):
 a=abs(a)
 # rounded aperture enclosing the existing lamp bezel
 dx=a-min(1.091,max(.921,a));dy=y-min(.692,max(.633,y))
 q=np.hypot(dx/.018,dy/(.016 if dy>0 else .029))
 return .018*(1-smooth((q-.24)/.76))
def profile(x,y):
 a=abs(x);d=skin(x,y)
 edge=min((.253-a)/.024,(.756-y)/.017,(y-.489)/.019)
 if edge>0:d+=smooth(edge)*(.067-d)
 return d+seat(x,y)+.004*smooth((.009-abs(a-line(y)))/.007)
for j,point in enumerate(b.x(0)):
 x,y,z=point.astype(float);y+=.67833;a=abs(x)
 if y>=.789999 or a>1.190001 or (y<.599999 and a>1.094001) or z>dep(a,y)+.082:continue
 if y<bottom(x)-.0001:continue
 if z>dep(a,y)+.082:continue
 e=.001
 normal=unit(np.array([(profile(x+e,y)-profile(x-e,y))/(2*e),(profile(x,y+e)-profile(x,y-e))/(2*e),-1]))
 if y<.60001 and a>1.084:normal=unit(normal*(1-smooth((a-1.084)/.01))+b.x(0,17)[j]*smooth((a-1.084)/.01))
 change(b,0,j,[x,y-.67833,profile(x,y)],normal)
from door_uv_layout import finish7
finish7(cab,b,h)




