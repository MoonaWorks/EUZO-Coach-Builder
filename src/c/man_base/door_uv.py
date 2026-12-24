from mesh import *
from collections import defaultdict
def groups(x,t):
 q=x[t].astype(float)
 cross=np.cross(q[:,2]-q[:,0],q[:,1]-q[:,0])
 norm=cross/np.linalg.norm(cross,axis=1)[:,None]
 outer=norm[:,0]<-1.e-5
 _,key=np.unique(x.round(5),axis=0,return_inverse=True)
 edges=defaultdict(list)
 for i,f in enumerate(key[t]):
  for j in range(3):edges[tuple(sorted((f[j],f[(j+1)%3])))].append(i)
 adj=defaultdict(set)
 for g in edges.values():
  if len(g)==2:
   a,b=g
   if norm[a]@norm[b]>.45:
    adj[a].add(b);adj[b].add(a)
 pending=set(np.flatnonzero(~outer));charts=[]
 while pending:
  group=[min(pending)];pending.remove(group[0])
  for i in group:
   for j in sorted(adj[i]&pending):group.append(j);pending.remove(j)
  charts.append(group)
 return outer,charts,key

def unfold(x,t,key,group):
 # Unroll adjacent triangles about their common edge. Split if a loop folds back.
 pending=list(group)
 while pending:
  ids=[];placed={};uv=[]
  for i in pending:
   xyz=x[t[i]].astype(float);ks=key[t[i]]
   known=[j for j,k in enumerate(ks) if k in placed]
   if ids and len(known)<2:continue
   j=next((j for j in range(3) if ks[j] in placed and ks[(j+1)%3] in placed),0)
   a,c,d=np.roll(xyz,-j,axis=0)
   length=np.linalg.norm(c-a);v=(c-a)/length
   s=(d-a)@v;h=np.linalg.norm(d-a-s*v)
   P=placed.get(ks[j],np.zeros(2));Q=placed.get(ks[(j+1)%3],np.array([length,0.]))
   e=(Q-P)/np.linalg.norm(Q-P)
   R=P+s*e+h*np.array([e[1],-e[0]])
   f=np.roll([P,Q,placed.get(ks[(j+2)%3],R)],j,axis=0)
   if np.linalg.det(f[1:]-f[0])>=0 or (uv and collision(f[None],np.array(uv))):continue
   ids.append(i);uv.append(f);placed.update(zip(ks,f))
  assert ids
  pending=[i for i in pending if i not in ids]
  yield ids,np.array(uv)

def atlas(root,path):
 for file in sorted(root.rglob('*.pmg')):
  if file==path:continue
  b,h,ps=geom(file);rr=refs(file)
  for p in ps:
   if p[3]<2:continue
   m=rr[p[4]];mat=root/m if (root/m).exists() else stock/m
   if 'truckpaint' in mat.read_text():
    yield arr(b,p,18,p[3]*2)[tri(b,p)]

def pack(charts,blocks):
 # Conservative bounding-box occupancy in the primary and secondary paint layouts.
 size=np.array([1024,512]);mask=np.zeros(tuple(size),bool)
 def reserve(lo,hi):
  x,y=np.maximum(0,np.floor(lo*size).astype(int)-2)
  X,Y=np.maximum(0,np.ceil(hi*size).astype(int)+2)
  mask[x:X,y:Y]=True
 for u in blocks:
  for j in range(2,u.shape[2],2):
   z=u[:,:,j:j+2].copy()
   if j==4:z[:,:,1]=(z[:,:,1]-.5)*2
   for lo,hi in zip(z.min(1),z.max(1)):reserve(lo,hi)
 for ids,f in sorted(charts,key=lambda q:-len(q[0])):
  # Longest axis horizontal; same pixel density as exterior (4096 x 2048).
  z=f.reshape(-1,2);d=np.linalg.eigh(np.cov(z.T))[1][:,-1]
  uv=f@np.array([[d[0],-d[1]],[d[1],d[0]]])
  uv-=uv.min((0,1));uv*=np.array([.05287,.10574])
  area=abs(np.linalg.det(uv[:,1:]-uv[:,:1])).min()*4096*2048/4
  uv*=max(1.,np.sqrt(4.1/area))
  w,h=np.ceil(uv.max((0,1))*size).astype(int)+2
  s=np.pad(mask.astype(int),((1,0),(1,0))).cumsum(0).cumsum(1)
  hits=s[w:,h:]-s[:-w,h:]-s[w:,:-h]+s[:-w,:-h]
  choices=np.argwhere(hits[3:-3,3:-3]==0)+3
  if not len(choices):raise ValueError('No free paint space')
  pos=choices[np.argmin(np.linalg.norm(choices/size-[.36,.04],axis=1))]
  uv+=(pos+1)/size
  reserve(uv.min((0,1)),uv.max((0,1)))
  yield ids,uv

def rebuild(root):
 path=root/'vehicle/bus/man_lions_uk/cabin/doors_121h4_uk.pmg'
 b,h,ps=geom(path);p=ps[2];assert tuple(p[:2])==(342,178) and p[3]==3
 x=arr(b,p,16,3);t=tri(b,p);u=arr(b,p,18,6)
 out,groups0,key=groups(x,t);assert out.sum()==58
 charts=[c for g in groups0 for c in unfold(x,t,key,g)]
 blocks=[u[t[out]],*atlas(root,path)]
 mapped=u[t].copy();labels=np.zeros(len(t),int)
 for label,(ids,uv) in enumerate(pack(charts,blocks),1):
  labels[ids]=label
  mapped[ids]=np.concatenate([uv*[76.86,38.43],uv,uv*[1,.5]+[0,.5]],axis=2)
 assert np.array_equal(labels==0,out)
 print('charts',[(i,int(sum(labels==i))) for i in range(1,len(charts)+1)])
 for j in (0,2,4):
  q=mapped[:,:,j:j+2].astype(float)
  assert np.all(np.linalg.det(q[:,1:]-q[:,:1])< -1e-12)
  assert not collision(q,q,True)
  if j:
   assert np.all((q>=0)&(q<=1))
   old=np.concatenate([z[:,:,j:j+2] for z in blocks if z.shape[2]>=j+2])
   assert not collision(q[~out],old)
 rows=np.ndarray((p[1],p[15]),'u1',b,p[16]).copy()
 source=list(range(len(rows)));nt=t.copy();owner={}
 for i in np.argsort(labels,kind='stable'):
  for j,k in enumerate(t[i]):
   pair=int(k),int(labels[i])
   if pair not in owner:
    if k in owner.values():owner[pair]=len(source);source.append(int(k))
    else:owner[pair]=int(k)
   nt[i,j]=owner[pair]
 new=rows[source].copy()
 def field(j,n):return np.ndarray((len(new),n),'<f4',new,p[j]-p[16],(p[15],4))
 field(18,6)[nt]=mapped
 assert np.array_equal(field(18,6)[nt],mapped)
 norms=field(17,3);tan=field(21,4)
 acc=np.zeros((len(new),3))
 for i in np.where(~out)[0]:
  f=x[t[i]].astype(float);uv=mapped[i,:,:2].astype(float)
  du,dv=np.linalg.solve(uv[1:]-uv[0],f[1:]-f[0])
  acc[nt[i]]+=du/np.linalg.norm(du)
 for k in np.unique(nt[~out]):
  n=norms[k];vec=acc[k]-n*(n@acc[k]);tan[k,:3]=vec/np.linalg.norm(vec);tan[k,3]=1
 assert np.isfinite(tan).all()
 assert np.array_equal(new[nt][:,:,:24],rows[t][:,:,:24])
 assert np.array_equal(new[nt][:,:,68:],rows[t][:,:,68:])
 assert np.array_equal(new[nt[out]],rows[t[out]])
 delta=new.nbytes-rows.nbytes;start=p[16];p[1]=len(new);t[:]=nt
 h[25:27]+=delta;ps[:,24]+=delta
 offsets=ps[3:,16:24];offsets[offsets>=0]+=delta
 result=b[:start]+new.tobytes()+b[start+rows.nbytes:]
 path.write_bytes(result)
 print('door',len(new),delta,'bytes')
 return labels


