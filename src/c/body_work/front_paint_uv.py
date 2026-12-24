from shape_body import *
from collections import defaultdict,Counter
class Atlas:
 def __init__(self):
  self.grid=np.zeros((512,1024),bool)
  for q in root.rglob('*.pmg'):
   b,h,P=geom(q)
   for p in P:
    if p[3]==3:self.reserve(arr(b,p,18,6)[tri(b,p),2:])
 def reserve(self,u):
  for j in (0,2):
   a=u[:,:,j:j+2];lo=np.clip(np.floor(a.min(1)*[1024,512]).astype(int)-1,0,[1024,512]);hi=np.clip(np.ceil(a.max(1)*[1024,512]).astype(int)+1,0,[1024,512])
   for (x,y),(r,s) in zip(lo,hi):self.grid[y:s,x:r]=1
 def put(self,xy):
  span=np.ceil(np.ptp(xy,axis=0)*[1024,512]).astype(int)+2
  w,h=span
  for y in range(512-h):
   a=np.flatnonzero(np.diff(np.r_[1,self.grid[y:y+h].any(0),1]))
   ok=np.where(a[1::2]-a[::2]>=w)[0]
   if len(ok):
    x=a[2*ok[0]];self.grid[y:y+h,x:x+w]=1
    return xy-xy.min(0)+np.array([x+1,y+1])/[1024,512]
  raise ValueError(span)
def normalized(x):return x/np.linalg.norm(x,axis=-1,keepdims=True)
def repair(m,i,atlas,old=None):
 p=m.parts[i];t=np.array(m.faces[i],int);r=np.array([np.frombuffer(a,'u1') for a in m.rows[i]])
 v=r.view('<f4');x=v[t][:,:,:3].astype(float)
 src=m if old is None else old
 if i<len(src.p) and src.p[i,15]==p[15]:
  source=np.ndarray((src.p[i,1],p[15]),'u1',src.d,src.p[i,16])
  known=set(map(bytes,source[src.t(i)]))
  add=np.array([bytes(z) not in known for z in r[t]])
 else:add=np.ones(len(t),bool)
 cr=np.cross(x[:,2]-x[:,0],x[:,1]-x[:,0]);area=np.linalg.norm(cr,axis=1)
 assert min(area)>1e-12
 fn=normalized(cr);vn=v[t][:,:,3:6].astype(float)
 flip=(fn*vn.mean(1)).sum(1)<=0
 paint=p[3]==3
 start=(p[18]-p[16])//4;uv=v[:,start:start+2*p[3]][t].astype(float)
 if paint:atlas.reserve(uv[:,:,2:])
 cut=np.zeros(len(t),bool)
 for j in range(p[3]):
  a=uv[:,:,j*2:2*j+2];d=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
  cut|=abs(d)<1e-12
  if paint and j:cut|=((a<0)|(a>1)).any((1,2))
  if paint and m.q.name.startswith('doors_'):assert (d<0).all()
  elif paint:cut|=d*( -1 if i==6 and not j else 1)<0
  if (paint and j) or (not paint and m.q.parent.name=='r_bumper'):
   ix=np.where(add)[0]
   for k,l in collision(a[add],a[~add]):cut[ix[k]]=True
   ratio=abs(d)/area
   for k,l in collision(a[add],a[add],True):
    s,e=ix[k],ix[l]
    if not cut[s] and not cut[e]:cut[s if ratio[s]<ratio[e] else e]=True
 cut&=add
 inherited=np.zeros_like(add)
 if paint and i==6:
  for z in (0,2,4):
   a=uv[:,:,z:z+2];inherited|=abs(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]))<1e-12
  inherited&=~add
  cut|=inherited
  add|=inherited
 # Keep existing tiling and oriented exterior charts. Repack only folded or collapsed faces.
 edge=defaultdict(list);adj=defaultdict(set)
 for j in np.where(cut)[0]:
  for a,b in zip(t[j],np.roll(t[j],1)):
   k=tuple(sorted((a,b)))
   for l in edge[k]:adj[j].add(l);adj[l].add(j)
   edge[k].append(j)
 todo=set(np.where(cut)[0]);charts=[]
 while todo:
  j=min(todo);todo.remove(j);stack=[j]
  for k in stack:
   for l in sorted(adj[k]&todo):
    if fn[j]@fn[l]>.86:todo.remove(l);stack.append(l)
  charts.append(stack)
 coords={};tangents={};used=0
 while charts:
  g=charts.pop();a=x[g];n=normalized(cr[g].sum(0))
  direction=np.eye(3)[np.argmin(abs(n))]
  e=normalized(direction-n*(direction@n));f=np.cross(n,e)
  xy=np.stack([a@e,a@f],2)
  if len(g)>1 and (collision(xy,xy,True) or (fn[g]@n<.5).any()):
   charts.extend([[k] for k in g]);continue
  # PMG front winding is clockwise. Use the same UV handedness as the outer skin.
  sign=-1 if paint else 1
  xy[:,:,1]*=sign
  ext=np.ptp(xy.reshape(-1,2),axis=0)
  factor=max(1.,np.sqrt(4/(max(1e-18,area[g].min())*217**2/2)))
  flat=xy.reshape(-1,2)
  if factor>1:
   # Lengthwise mapping for thin strips; preserve the long direction.
   d=np.roll(flat,1,axis=0)-flat;axis=normalized(d[np.argmax(np.linalg.norm(d,axis=1))])
   rot=np.array([axis,[-axis[1],axis[0]]]).T
   flat=flat@rot;e=e*axis[0]+f*axis[1]*sign
   if factor**2*np.ptp(flat[:,1])>.22 and len(g)>1:
    charts.extend([[k] for k in g]);continue
   gain=min(factor**2,.22/max(np.ptp(flat[:,1]),1e-14))
   flat[:,1]*=gain
   flat[:,0]*=factor**2/gain
  flat-=flat.min(0)
  if paint:
   us=[atlas.put(flat*[.053,.106]),atlas.put(flat*[.053,.053])]
   tiles=flat*[4.,-4. if i==6 else 4.]+[8.+used%16,4.+used//16]
   a=np.hstack([tiles,*us])
  else:a=flat+[2+used,1]
  for k,w in zip(g,a.reshape(len(g),3,-1)):coords[k]=w;tangents[k]=e
  used+=1
 # Preserve smooth normals whenever possible; separate hard folds only when required.
 for j in np.flatnonzero(add):
  for l,k in enumerate(t[j]):
   row=r[k].copy();z=row.view('<f4');n=z[3:6].astype(float)
   if flip[j] or np.linalg.norm(n)<1e-8:n=fn[j]
   elif abs(np.linalg.norm(n)-1)>1e-5:n=normalized(n)
   z[3:6]=n
   if cut[j]:z[start:start+2*p[3]]=coords[j][l]
   if p[21]>=0:
    off=(p[21]-p[16])//4;tg=tangents.get(j,z[off:off+3].astype(float))
    if cut[j] or flip[j] or abs(tg@n)>1e-5 or abs(np.linalg.norm(tg)-1)>1e-5:
     tg=tg-n*(tg@n)
     if np.linalg.norm(tg)<1e-7:tg=np.cross(n,np.eye(3)[np.argmin(abs(n))])
     z[off:off+3]=normalized(tg)
     if cut[j]:z[off+3]=-1 if i==6 else 1
   if not np.array_equal(row,r[k]):t[j,l]=m.add(i,row.tobytes())
 m.faces[i]=t.tolist()
 print(m.q.parent.name,i,'faces',sum(add),'normal',sum(flip&add),'uv',sum(cut),'charts',used)

