import numpy as np
from collections import Counter
def reduce_panel(a,m,groups):
 p=a.x(6).astype(float);n=a.x(6,17);uv=a.x(6,18,6)[:,2:4].astype(float);t=a.t(6)
 g,i,v=next((g,i,v) for g,i,v in groups(a,6,0) if len(g)==567 and v[:,0].min()<0)
 F=t[g].astype(int);C=Counter(tuple(sorted(pair)) for tri in F for pair in zip(tri,np.roll(tri,1)));D=set(np.unique([e for e,l in C.items() if l==1]))
 D.update(np.unique(np.delete(t,g,axis=0)))
 def normal(T):
  q=p[T];return np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
 def area(T):
  q=uv[T];return np.linalg.det(q[:,1:]-q[:,:1])
 todo=set(i)-D;removed=set()
 for j in sorted(todo):
  if j in removed:continue
  L=(F==j).any(1);R=F[L];N=normal(R);N/=np.maximum(1e-14,np.linalg.norm(N,axis=1)[:,None]);u=N.mean(0)
  if np.linalg.norm(u)<.985:continue
  neigh=set(np.unique(R))-{j}
  if len(R)!=len(neigh):continue
  options=[]
  for d in neigh:
   keep=~(R==d).any(1);Q=R[keep].copy();Q[Q==j]=d
   if len(Q)!=len(R)-2 or not len(Q):continue
   if len(neigh & set(np.unique(F[(F==d).any(1)])))!=3:continue
   Y=normal(Q);H=np.linalg.norm(Y,axis=1)
   if min(H)<1.e-8 or min((Y@u)/H)<.976:continue
   if min(area(Q)*area(R[keep]))<=0:continue
   dist=max(abs(Y@(p[j]-p[d])/H))
   if dist>.00055:continue
   if np.linalg.norm(n[d]-n[j])>.14:continue
   options.append((dist+.001*np.linalg.norm(p[d]-p[j]),d,Q))
  if options:
   _,d,Q=min(options,key=lambda x:x[0]);F=np.vstack((F[~L],Q));removed.add(j);D.add(d);removed.update(neigh & todo)
 print('panel',len(i),len(np.unique(F)),len(g),len(F))
 m.faces[6]=np.delete(np.array(m.faces[6]),g,axis=0).tolist()+F.tolist()
def simplify_rim(a,m):
 p=a.x(6);x,y,z=p.T;rad=np.linalg.norm(p[:,1:]-[.845,4.613],axis=1);j=(x<-1.21)&(rad>.1)&(rad<.112)
 theta=np.rint(np.arctan2(y-.845,z-4.613)*16/np.pi).astype(int)%32
 rings=[]
 for h in range(32):
  ids=np.where(j&(theta==h))[0];rings.append(ids[rad[ids].argsort()])
 T=np.array(m.faces[6]);old=len(T)
 def normals(t):
  a,b,c=p[t].transpose(1,0,2);return np.cross(b-a,c-a)
 for h in range(1,32,2):
  for step in [-1,1]:
   J=np.isin(T,rings[h]).any(1);A=T[J];B=A.copy()
   for l,r in zip(rings[h],rings[(h+step)%32]):B[A==l]=r
   keep=np.all(np.diff(np.sort(B,axis=1),axis=1)!=0,axis=1)
   if h==1:print(sum(~keep),len(A))
   if sum(~keep)!=6:continue
   N=normals(A[keep]);Q=normals(B[keep])
   if h==1:print((np.sum(N*Q,axis=1)/(np.linalg.norm(N,axis=1)*np.linalg.norm(Q,axis=1))).round(2))
   if np.any(np.sum(N*Q,axis=1)<.85*np.linalg.norm(N,axis=1)*np.linalg.norm(Q,axis=1)):continue
   T=np.vstack([T[~J],B[keep]]);break
 m.faces[6]=T.tolist();print('rim removed',old-len(T))


