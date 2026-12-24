from guard import *
q=next(Path('work/paint5').rglob('*.pmg'))
b,h,P=geom(q);p=P[0];t=tri(b,p).copy()
x=arr(b,p,16,3).astype(float);X=x[t]
mask=(X[:,:,1].min(1)>.49)&(np.cross(X[:,2]-X[:,0],X[:,1]-X[:,0])[:,1]>.0004)&(X[:,:,2].max(1)>.04)
assert np.array_equal(np.where(mask)[0],np.arange(len(t)-14,len(t))),np.where(mask)
rows=list(np.frombuffer(b,'u1',h[25],h[24]).reshape(-1,68).copy())
original=np.array(rows)[t][:,:,:24]
remap={}
for k in np.unique(t[mask]):
 row=rows[k].copy();v=row.view('<f4');n=v[3:6].astype(float)
 tg=np.array([-1.,0,0])+n[0]*n;v[6:9]=tg/np.linalg.norm(tg);v[9]=1
 v[11:13]=[-4*x[k,0],-4*x[k,2]]
 if k in t[~mask]:remap[k]=len(rows);rows.append(row)
 else:remap[k]=int(k);rows[k]=row
t[mask]=np.vectorize(remap.get)(t[mask])
assert np.array_equal(original,np.array(rows)[t][:,:,:24])
allmodels=list(Path('work/delta').rglob('*.pmg'))+list(Path('work/high').rglob('*.pmg'))
for layer in [1,2]:
 occ=[]
 for path in allmodels:
  z,_,ps=geom(path)
  for piece in ps:
   if piece[3]==3:occ.append(arr(z,piece,18,6)[tri(z,piece),2*layer:2*layer+2])
 occ.append(arr(b,p,18,6)[t[~mask],2*layer:2*layer+2])
 uv=np.vstack(occ);lo=uv.min(1);hi=uv.max(1)
 scale=np.array([.053,.106 if layer==1 else .053])
 flat=-x[np.unique(list(remap)),:][:,[0,2]]*scale
 for y in np.arange(.789 if layer==1 else .893,.01,-.004):
  center=np.array([.904,y])
  if not np.any(((lo<flat.max(0)+center+.001)&(hi>flat.min(0)+center-.001)).all(1)):break
 else:raise ValueError('no margin')
 for k,i in remap.items():rows[i].view('<f4')[11+2*layer:13+2*layer]=center-x[k,[0,2]]*scale
 print(layer,center)
out=bytearray(b[:236])+np.array(rows).tobytes()+t.tobytes()
for off,val in [(100,len(rows)*68),(104,236+len(rows)*68),(140,len(rows)),(232,236+len(rows)*68)]:struct.pack_into('<I',out,off,val)
for j in range(3):
 a=np.array(rows).view('<f4')[t,11+2*j:13+2*j].astype(float)
 u=a[mask];assert (np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0])>0).all()
 assert not collision(u,u,True) and (not j or not collision(u,a[~mask]))
dst=Path('work/lip')/q.relative_to('work/paint5');dst.parent.mkdir(parents=True);dst.write_bytes(out);print(len(rows))
