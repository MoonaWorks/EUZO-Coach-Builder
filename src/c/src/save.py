from rear_mesh import *
Path('work/test').mkdir()
header=bytearray(d[:h[24]])
H=np.frombuffer(header,'i4',28)
Q=np.frombuffer(header,'i4',25*h[1],h[21]).reshape(-1,25)
V=bytearray();I=bytearray()
for i,a in enumerate(P):
 rows=R[i] if i in R else raw(i)
 t=np.asarray(T[i],int)
 keep,inv=np.unique(t,return_inverse=True)
 assert len(keep)<65536
 b=b''.join(rows[k] for k in keep)
 if i not in (0,6,7,11,18):
  assert b==d[a[16]:a[16]+a[1]*a[15]] and np.array_equal(t,tri(i))
 Q[i,0]=t.size;Q[i,1]=len(keep)
 for j in range(16,24):
  if a[j]>=0:Q[i,j]+=len(V)+h[24]-a[16]
 Q[i,24]=len(I)
 V.extend(b);I.extend(inv.astype('<u2').tobytes());I.extend(bytes(-len(I)%4))
 if i in (6,18):
  pt=np.ndarray((len(keep),3),'f4',b,0,(a[15],4))
  box=Q[i,5:15].view('f4')
  box[4:7]=pt.min(0);box[7:]=pt.max(0)
  box[3]=max(box[3],np.linalg.norm(pt-box[:3],axis=1).max()+1e-5)
H[25]=len(V);H[26]=len(header)+len(V);H[27]=len(I)
Q[:,24]+=H[26]
blob=header+V+I
assert blob[112:h[21]]==d[112:h[21]]
assert len(deg)==135 and len(e)==134 and sum(n==1 for n in deg.values())==2
assert all(n in (1,2) for n in deg.values())
for i,a in enumerate(Q):
 pos=np.ndarray((a[1],3),'f4',blob,a[16],(a[15],4))
 t=np.frombuffer(blob,'u2',a[0],a[24]).reshape(-1,3)
 assert t.max()<len(pos) and np.array_equal(pos[t],(coords(i) if i in R else arr(i))[T[i]])
 if i in R:
  w=pos[t[start[i]:]].astype(float)
  assert (np.cross(w[:,1]-w[:,0],w[:,2]-w[:,0])[:,2]<0).all()
  if i==6:
   for j in range(3):
    uvw=np.ndarray((a[1],2),'f4',blob,a[18]+8*j,(a[15],4))[t[start[i]:]].astype(float)
    J=np.linalg.solve(w[:,1:,:2]-w[:,:1,:2],uvw[:,1:]-uvw[:,:1])
    assert (np.linalg.det(J)*(1 if j==0 else -1)>0).all()
path=Path('work/test')/f.relative_to(root)
path.parent.mkdir(exist_ok=True,parents=True)
path.write_bytes(blob)
print(path,len(blob),sum(Q[:,0])//3,sum(Q[:,1]))

