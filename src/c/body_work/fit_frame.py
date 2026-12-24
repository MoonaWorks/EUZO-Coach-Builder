from guard import *
q=next(Path('work/r65/access').rglob('r_light/standard.pmg'))
b,h,P=geom(q);p=P[1];t=tri(b,p);x=arr(b,p,16,3)[t].astype(float);n=arr(b,p,17,3);u=arr(b,p,18,2)
a=u[t].astype(float);k=np.flatnonzero(abs(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]))<1e-12)
assert len(k)==304 and not set(t[k].flatten())&set(np.delete(t,k,axis=0).flatten())
assert np.array_equal(k[::2]+1,k[1::2])
# Front and rear points are distinguished by the 6 mm extrusion.
# Each directed strip gets a unique translation, respecting shared indices.
edges={}
for j in k[::2]:
 r,s,w=t[j];a,c,d=t[j+1];assert a==r and c==w
 pos=arr(b,p,16,3).astype(float)
 assert np.allclose(pos[[r,s]]-pos[[d,w]],[0,0,.006],atol=1e-7)
 assert r not in edges
 edges[r]=(s,w,d)
assert len(edges)==152
starts=set(edges)-{s for s,_,_ in edges.values()}
assert starts
cursor=0.;seen={}
for a in sorted(starts):
 while a in edges:
  s,w,d=edges.pop(a);next_u=cursor+np.linalg.norm(pos[s]-pos[a])
  for i,uv in [(a,(cursor,.006)),(s,(next_u,.006)),(w,(next_u,0)),(d,(cursor,0))]:
   if i in seen:assert seen[i]==uv
   seen[i]=uv
  cursor=next_u;a=s
 cursor+=.005
assert not edges
for i,v in seen.items():
 u[i]=np.array(v)+[2.,1.]
 n[i]*=-1
a=u[t].astype(float);cr=np.cross(x[:,2]-x[:,0],x[:,1]-x[:,0])
assert np.all((cr*n[t].mean(1)).sum(1)>0)
assert (np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])<0).all()
assert not collision(a[k],a[k],True) and not collision(a[k],np.delete(a,k,axis=0))
dst=Path('work/r65/frame')/q.relative_to('work/r65/access');dst.parent.mkdir(parents=True);dst.write_bytes(b)
print(len(seen))


