import numpy as np
def unwrap(q,f,uv,pinned=None):
 # local rigidity, pinned transverse seam
 n=len(q);q=q.astype(float);uv=uv.astype(float)
 K=np.array([.05286,.10572]);u=uv/K
 vp=q[f];d=vp[:,1:]-vp[:,:1];l=np.linalg.norm(d[:,0],axis=1)
 area=np.linalg.norm(np.cross(d[:,0],d[:,1]),axis=1)
 local=np.zeros((len(f),2,2));local[:,0,0]=l;local[:,1,0]=(d[:,0]*d[:,1]).sum(1)/l;local[:,1,1]=area/l
 G=np.linalg.inv(local)@np.array([[-1,1,0],[-1,0,1.]])
 A=np.zeros((n,n))
 for t,g,w in zip(f,G,area):A[np.ix_(t,t)]+=w*g.T@g
 fix=pinned if pinned is not None else (q[:,2]<5.51)|(np.abs(q[:,0])>1.052)
 reg=.04
 A+=np.eye(n)*reg
 rhs=u*reg-A[:,fix]@u[fix]
 inv=np.linalg.inv(A[~fix][:,~fix])
 for _ in range(22):
  J=G@u[f]
  x=J[:,0,0]+J[:,1,1];y=J[:,0,1]-J[:,1,0]
  rot=np.stack([x,y,-y,x],1).reshape(-1,2,2)/np.hypot(x,y)[:,None,None]
  r=rhs.copy();np.add.at(r,f,(G.transpose(0,2,1)@rot)*area[:,None,None]);u[~fix]=inv@r[~fix]
 return u*K

