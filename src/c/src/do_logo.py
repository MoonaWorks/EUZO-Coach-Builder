from badge import *
Path('work/logo').mkdir(exist_ok=False)
from collections import Counter
def arc(x,y,a,c,start,end,n):
 t=np.linspace(start,end,n)*np.pi/180
 return np.c_[x+a*np.cos(t),y+c*np.sin(t)].tolist()
def rounded(w,h,a,c):
 return sum([arc(x,y,a,c,t,t+90,8) for x,y,t in [(w-a,h-c,0),(a,h-c,90),(a,c,180),(w-a,c,270)]],[])
F=np.array([[0,0],[20,0],[20,12],[73,12],[73,19],[20,19],[20,26],[78,26],[78,34],[0,34]],float)
def unit(x):return x/np.linalg.norm(x)
F=[p+.85*unit(v-p) for j,p in enumerate(F) for v in (F[j-1],F[(j+1)%len(F)])]
U=[[0,34]]+arc(21,13,21,13,180,270,9)+arc(63,13,21,13,270,360,9)+[[84,34],[63,34]]+arc(55,14,8,6,0,-90,9)+arc(29,14,8,6,-90,-180,9)+[[21,34]]
half=[[81,34]]+arc(16,24,16,10,90,270,16)+arc(59,11,3,3,90,-90,7)+[[1,8]]
S=half+[[82-x,34-y] for x,y in half]
O=rounded(90,34,18,13)
hole=np.array(rounded(49,18,7,6))+[20.5,8]
shapes=[F,U,S,O,hole]
print(list(map(len,shapes)))
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def ears(p):
 ids=list(range(len(p)));faces=[]
 while len(ids)>3:
  candidates=[]
  for j,b0 in enumerate(ids):
   a0,c0=ids[j-1],ids[(j+1)%len(ids)]
   a,b1,c=p[[a0,b0,c0]]
   ar=cross(b1-a,c-a)
   if ar<1e-12:continue
   if any(cross(b1-a,p[k]-a)>=-1e-13 and cross(c-b1,p[k]-b1)>=-1e-13 and cross(a-c,p[k]-c)>=-1e-13 for k in ids if k not in (a0,b0,c0)):continue
   candidates.append((ar/np.sum((a-c)**2),j,[a0,b0,c0]))
  _,j,t=max(candidates);faces.append(t);ids.pop(j)
 return faces+[ids]
verts=[];norm=[];faces=[];rings=[]
for g,(shape,offset) in enumerate(zip(shapes,[0,155,320,485,485])):
 p=(np.array(shape)+[offset-287.5,-17])*[.00137,.00175]+[0,2.576]
 n=len(p);sign=-1 if g==4 else 1
 e0=np.array([unit(z) for z in np.roll(p,-1,axis=0)-p])
 out=sign*e0[:,[1,0]]*[1,-1]
 bis=(out+np.roll(out,1,axis=0));bis/=np.sum(bis*out,axis=1)[:,None]
 front=p-.00062*bis
 base=len(verts);rings.append(base)
 for layer,(points,depth) in enumerate([(front,.009),(p,.0079),(p,-.00068)]):
  for (x,y),r in zip(points,bis):
   z=height(x,y)+depth
   verts.append((np.array([x,y,z])-loc)*[-1,1,-1])
   normal=unit(np.array([.058*x,.067,1]))
   side=unit(np.r_[unit(r),0.])
   normal=unit([normal+.08*side,side+.43*normal,side-.24*normal][layer])
   norm.append(normal*[-1,1,-1])
 for layer in range(2):
  for j in range(n):
   a=base+layer*n+j;c=base+layer*n+(j+1)%n
   faces.extend([t[::sign] for t in [[a,a+n,c+n],[a,c+n,c]]])
 if g<3:
  faces.extend([[base+k for k in t] for t in ears(front)])
  faces.extend([[base+2*n+k for k in t[::-1]] for t in ears(p)])
for j in range(32):
 k=(j+1)%32
 for off in [0,64]:
  a,c=rings[3]+off,rings[4]+off
  faces.extend([t[::-1] if off else t for t in [[a+j,a+k,c+k],[a+j,c+k,c+j]]])
verts=np.array(verts);norm=np.array(norm)
assert len(verts)==len(X)
# Reuse the original vertex slots and chrome UV stream.
order=np.lexsort((X[:,2],X[:,1],X[:,0]))
idx=np.empty(len(X),int);idx[np.lexsort((verts[:,2],verts[:,1],verts[:,0]))]=order
out=bytearray(b[:19028]);Y=np.ndarray(X.shape,'f4',out,236,(36,4))
Y[idx,:3]=verts;Y[idx,3:6]=norm
assert Y[:,6:].tobytes()==X[:,6:].tobytes()
T=idx[np.array(faces)[:,::-1]].astype('<u2')
edges=Counter((a,c) for t in T for a,c in zip(t,np.roll(t,-1)))
assert all(n==1 and edges[c,a]==1 for (a,c),n in edges.items())
w=Y[T,:3].astype(float);N=np.cross(w[:,2]-w[:,0],w[:,1]-w[:,0])
assert min(np.linalg.norm(N,axis=1))>1e-10
for off in [32,156]:
 lo=Y[:,:3].min(0);hi=Y[:,:3].max(0);center=(lo+hi)/2
 struct.pack_into('<10f',out,off,*center,np.linalg.norm(Y[:,:3]-center,axis=1).max()+1e-6,*lo,*hi)
data=T.tobytes()+bytes(-T.nbytes%4)
struct.pack_into('<i',out,108,len(data));struct.pack_into('<i',out,136,T.size)
blob=out+data
print(len(T),lo,hi)
for layer in range(3):
 pts=[]
 for start,shape in zip(rings,shapes):
  pts.extend(verts[start+layer*len(shape):start+(layer+1)*len(shape)])
 pts=np.array(pts)*[-1,1,-1]+loc
 dist=[z-height(x,y) for x,y,z in pts]
 print(min(dist),max(dist))
dest=Path('work/logo')/'vehicle/bus/fusoace25/accessory/r_logo'
dest.mkdir(parents=True,exist_ok=True)
(dest/q.name).write_bytes(blob)
md=q.with_suffix('.pmd');(dest/md.name).write_bytes(md.read_bytes())
s=Path('def/vehicle/bus/fusoace25/accessory/r_logo/standard_chrome.sii')
orig=(root/s).read_bytes()
assert orig.count(b'/vehicle/bus/man_lions_24/')==1
dst=Path('work/logo')/s;dst.parent.mkdir(parents=True,exist_ok=True)
dst.write_bytes(orig.replace(b'/vehicle/bus/man_lions_24/',b'/vehicle/bus/fusoace25/'))

