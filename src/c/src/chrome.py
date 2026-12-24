from guard import *
import re
q=next(Path('work/logo').rglob('*.pmg'))
b,h,P=geom(q);p=P[0];t=tri(b,p)
mat=stock/refs(q)[0]
for k in re.findall(r'source : "/([^"]+)"',mat.read_text()):
 r=Path(os.environ['STOCK_CHECK'])
 data=(r/k).read_bytes();assert data[30:32]==(bytes([2,2]) if 'environment' in k else bytes(2))
 names=re.findall(rb'/material/[a-z0-9_./]+\.dds',data)
 assert len(names)==(6 if 'environment' in k else 1)
 for a in names:assert (r/a[1:].decode()).read_bytes()[:4]==b'DDS '
x=arr(b,p,16,3).astype(float);n=arr(b,p,17,3)
layer=np.where(n[:,2]<-.8,0,np.where(n[:,2]<0,1,2))
front=layer[t].max(1)<2;back=layer[t].min(1)==2
wall=~(front|back)
assert (layer[t[wall]].min(1)==1).all()
# Oriented edge cycles along the shoulder of each letter
edges={}
for f in t[wall]:
 for a,c in zip(f,np.roll(f,-1)):
  if layer[a]==layer[c]==1:
   assert a not in edges
   edges[a]=c
assert len(edges)==174 and set(edges)==set(edges.values())
chart={};lengths=[]
while edges:
 a=min(edges);L=0
 while a in edges:
  c=edges.pop(a);l=np.linalg.norm(x[c]-x[a])
  chart[frozenset((tuple(x[a,:2]),tuple(x[c,:2])))]=(tuple(x[a,:2]),L,L+l,len(lengths))
  L+=l;a=c
 lengths.append(L)
assert len(lengths)==5
rows=[];ids=[];cache={};uv=[];labels=[]
for j,f in enumerate(t):
 xy=x[f,:2]
 if front[j]:u=xy*[1,-1]+[.4,.59];label=0
 elif back[j]:u=xy*[-1,-1]+[.4,.67];label=1
 else:
  a,s,e,i=chart[frozenset(map(tuple,xy))]
  u=np.array([[s if tuple(pt)==a else e,.17+i*.025-.00858*(layer[k]-1)] for pt,k in zip(xy,f)])
  label=2+i
 face=[]
 for k,v in zip(f,u):
  raw=b[236+36*k:264+36*k]+struct.pack('<2f',*(v*4.33))
  key=(int(k),bytes(raw))
  if key not in cache:cache[key]=len(rows);rows.append(raw)
  face.append(cache[key])
 ids.append(face);labels.append(label)
out=bytearray(b[:236])+b''.join(rows)+np.array(ids,'<u2').tobytes()
for off,value in [(100,len(rows)*36),(104,236+len(rows)*36),(140,len(rows)),(232,236+len(rows)*36)]:struct.pack_into('<i',out,off,value)
pp=np.frombuffer(out,'<i4',25,136);tt=tri(out,pp)
u=arr(out,pp,18,2)[tt].astype(float)
det=np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0])
for i in range(7):
 v=det[np.array(labels)==i];print(i,len(v),v.min(),v.max())
assert (det< -1e-12).all()
hits=collision(u,u,True);print('hits',len(hits),hits[:3]);assert not hits
assert np.array_equal(np.frombuffer(b,'u1',522*36,236).reshape(-1,36)[t][:,:,:28],np.frombuffer(out,'u1',len(rows)*36,236).reshape(-1,36)[tt][:,:,:28])
print(len(rows))
dst=Path('work/second');dst.mkdir()
for a in Path('work/logo').rglob('*'):
 if a.is_file():
  z=dst/a.relative_to('work/logo');z.parent.mkdir(exist_ok=True,parents=True);z.write_bytes(out if a==q else a.read_bytes())

