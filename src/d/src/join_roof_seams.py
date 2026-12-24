import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from rtbase import *
import bpy
from collections import defaultdict,Counter

def pieces(p,f):
 E=defaultdict(list)
 for j,tri in enumerate(f):
  for a,b in zip(tri,np.roll(tri,1)):E[tuple(sorted([a,b]))].append(j)
 adj=defaultdict(set)
 for g in E.values():
  if len(g)==2:
   a,b=g;adj[a].add(b);adj[b].add(a)
 todo=set(range(len(f)));groups=[];mapping={}
 while todo:
  g=[min(todo)];todo.remove(g[0])
  for j in g:
   k=adj[j]&todo;todo-=k;g+=sorted(k)
  for j in g:mapping[j]=len(groups)
  groups.append(g)
 return groups,E,mapping

def clean(p,f,orig,tol):
 e=np.stack([f,np.roll(f,1,axis=1)],axis=2).reshape(-1,2)
 for i,j in e[np.linalg.norm(p[e[:,0]]-p[e[:,1]],axis=1)<tol]:
  if i!=j:f[f==max(i,j)]=min(i,j)
 mask=(f!=np.roll(f,1,axis=1)).all(1);f=f[mask];orig=orig[mask]
 k=np.sort(np.unique(np.sort(f,1),axis=0,return_index=True)[1])
 return p,f[k],orig[k]

def crease(p,f,o,mode=0,gain=.5):
 groups,E,_=pieces(p,f)
 pts=list(p);faces=[[(int(a),int(b),int(c))] for a,b,c in f]
 stats=Counter();parents={}
 for (a,b),g in E.items():
  if len(g)<3:continue
  u=(p[a]+p[b])/2;d=p[b]-p[a];L=np.linalg.norm(d);d/=L
  v=np.array([p[next(i for i in f[j] if i not in [a,b])]-u for j in g])
  v-=(v@d)[:,None]*d
  h=np.linalg.norm(v,axis=1);v/=h[:,None]
  axis=v[0];angles=np.arctan2(v@np.cross(d,axis),v@axis)
  order=angles.argsort()
  def bend(idx):
   j,k=idx;w=v[j]+v[k];m=np.linalg.norm(w)
   if m<1e-6:return
   delta=min(.00008,L*.035,min(h)*.15)*gain
   mid=len(pts);parents[mid]=(a,b);pts.append(u+w/m*delta)
   for ii in idx:
    rows=faces[g[ii]]
    for nr,tri in enumerate(rows):
     if a not in tri or b not in tri:continue
     r=next(r for r in range(3) if {tri[r],tri[r-1]}=={a,b})
     x,y,z=tri[r-1],tri[r],tri[(r+1)%3]
     rows[nr:nr+1]=[(x,mid,z),(mid,y,z)];break
    else:raise ValueError('missing seam')
  if len(g)==4:
   # pair adjacent half-faces into exterior and interior skins
   up=np.array([np.sign(u[0]),1.,0.])
   opt=max(([order[j-1],order[j]] for j in range(4)),key=lambda ids:sum(v[ids]@up))
   inner=sorted(set(range(4))-set(opt))
   bend(opt if mode==1 else inner)
  else:
   i,j=max(((i,j) for i in range(len(g)) for j in range(i)),key=lambda ij:v[ij[0]]@v[ij[1]])
   bend([i,j])
  stats[len(g)]+=1
 return np.array(pts,dtype='f').astype(float),np.array([r for rows in faces for r in rows]),np.repeat(o,list(map(len,faces))),dict(stats),parents

q,=root.rglob('cab_*.pmg')
m=Edit(q);T=m.t(6);v=m.x(6).astype(float)
X=v[T];sel=np.where((X[:,:,1].max(1)>3.30)&(X[:,:,2].min(1)<-3.39)&(X[:,:,2].max(1)>-4.48)&(abs(X[:,:,0]).max(1)>.9))[0]
assert len(sel)==470
pts,idx=np.unique(X[sel].reshape(-1,3),axis=0,return_inverse=True)
mesh=bpy.data.meshes.new('test');mesh.from_pydata(pts.tolist(),[],idx.reshape(-1,3).tolist());mesh.update()
attr0=mesh.attributes.new('source','INT','FACE')
attr0.data.foreach_set('value',sel.astype('i'))
ob=bpy.data.objects.new('test',mesh);bpy.context.collection.objects.link(ob)
bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.intersect(mode='SELECT',separate_mode='NONE',solver='EXACT')
bpy.ops.object.mode_set(mode='OBJECT')
mesh.calc_loop_triangles()
p0=np.array([p.co[:] for p in mesh.vertices]);f0=np.array([f.vertices[:] for f in mesh.loop_triangles]);orig=np.array([mesh.attributes['source'].data[f.polygon_index].value for f in mesh.loop_triangles])
p,f,o,st,parents=crease(*clean(p0,f0,orig,4e-6))
assert set(o)<=set(sel)
# New points inherit UVs, tangent handedness and AO in the source face's local basis.
def normalize(z):return z/np.maximum(1e-20,np.linalg.norm(z,axis=-1,keepdims=True))
src=X[o];A=src[:,1:]-src[:,:1]
interp=p.copy()
for mid,(i,j) in parents.items():interp[mid]=(p[i]+p[j])*.5
weights=(interp[f]-src[:,:1])@np.linalg.pinv(A)
weights=np.concatenate([1-weights.sum(2,keepdims=True),weights],2).clip(0,1)
weights/=weights.sum(2,keepdims=True)
U=m.x(6,18,6)[T[o]].astype(float)
uv=(weights@U).astype('f').astype(float)
n=normalize(weights@m.x(6,17)[T[o]])
tg=weights@m.x(6,21,4)[T[o]]
c=np.ndarray((m.p[6,1],4),'u1',m.d,m.p[6,19],(68,1))
color=np.rint(weights@c[T[o]]).astype('u1')
x=p[f];cr=np.cross(x[:,2]-x[:,0],x[:,1]-x[:,0])
assert np.linalg.norm(cr,axis=1).min()>1e-12
bad=(cr*n.mean(1)).sum(1)<=0
n[bad]=normalize(cr[bad])[:,None]
tt=tg[:,:,:3];tt=normalize(tt-n*(n*tt).sum(2,keepdims=True))
# Separate only slivers for which float32 interpolation cannot preserve the original UV winding.
def det(u):return np.linalg.det(u[:,1:]-u[:,:1])
def cells(layer):
 dim=np.array([1024,512]);grid=np.zeros(dim[::-1],bool)
 for path0 in root.rglob('*.pmg'):
  a=M(path0)
  for i,r in enumerate(a.p):
   if r[3]!=3:continue
   z=a.x(i,18,6)[a.t(i),layer:layer+2]
   lo=np.maximum(0,np.floor(z.min(1)*dim).astype(int)-1);hi=np.ceil(z.max(1)*dim).astype(int)+1
   for (j,k),(r0,s) in zip(lo,hi):grid[k:s,j:r0]=1
 for y in range(4,507,5):
  for x0 in range(4,1019,5):
   if not grid[y:y+5,x0:x0+5].any():yield np.array([x0+1,y+1])/dim
repacked=[]
for l in [0,2,4]:
 d=det(uv[:,:,l:l+2]);s0=np.sign(det(U[:,:,l:l+2]))
 if l:s0[:]=1
 ids=np.where(d*s0<=1e-12)[0]
 gen=cells(l)
 for j in ids:
  h0=next(gen) if l else [20+j*.01,2]
  uv[j,:,l:l+2]=np.array(h0)+np.array([[0,0],[.001,0],[0,.002*s0[j]]])
 repacked.append(ids.tolist())
rows=defaultdict(list)
for k in np.unique(T[sel]):m.cache[(6,m.rows[6][k])]=int(k)
for j,srcid in enumerate(o):
 face=[]
 for l in range(3):
  origrow=m.rows[6][T[srcid,np.argmax(weights[j,l])]]
  if not bad[j] and weights[j,l].max()==1 and np.array_equal(x[j,l],src[j,np.argmax(weights[j,l])]) and np.array_equal(uv[j,l],U[j,np.argmax(weights[j,l])]):raw=origrow
  else:raw=struct.pack('<10f4B6f',*x[j,l],*n[j,l],*tt[j,l],np.sign(tg[j,l,3]),*color[j,l],*uv[j,l])
  face.append(m.add(6,raw))
 rows[int(srcid)].append(face)
normals=m.x(6,17).astype(float)[T]
orient=np.cross(X[:,2]-X[:,0],X[:,1]-X[:,0])
extra=set(np.where((orient*normals.mean(1)).sum(1)<=0)[0])-set(rows)
charts={l:cells(l) for l in (2,4)}
for l in charts:
 for _ in repacked[l//2]:next(charts[l])
patch=[]
for i in sorted(extra):
 z=m.x(6,18,6)[T[i],2:4].astype(float)
 correction=det(z[None])[0]<0
 if correction:
  patch.append(int(i));origin={l:next(g) for l,g in charts.items()}
 nn=normalize(orient[i]);face=[]
 for k in T[i]:
  raw=bytearray(m.rows[6][k]);tg0=np.array(struct.unpack_from('<3f',raw,24))
  struct.pack_into('<6f',raw,12,*nn,*normalize(tg0-nn*(nn@tg0)))
  if correction:
   for l in charts:struct.pack_into('<2f',raw,44+4*l,*(origin[l]+[[0,0],[.001,0],[0,.002]][len(face)]))
  face.append(m.add(6,bytes(raw)))
 m.faces[6][i]=face

result=[];mapping={}
for i,face in enumerate(m.faces[6]):
 if i in rows:
  mapping[i]=[len(result),len(rows[i])];result.extend(rows[i])
 else:result.append(face)
assert len(mapping)==len(sel)
m.faces[6]=result;m.save()
(out.parent/'roofmap.json').write_text(json.dumps(dict(patch=patch,extra=list(map(int,extra)),source=mapping,original=len(T),after=len(result),junctions=st,split_uv=repacked,normal=int(sum(bad))),indent=1))
print(len(T),len(result),st,list(map(len,repacked)),sum(bad))



