from context import *
stage_input(8)
from fit_door_seams import *
def edge_ids(ids,p,y):
 groups={}
 for k in ids:groups.setdefault(round(float(y[k]),4),[]).append(int(k))
 result=[]
 for key in sorted(groups,reverse=True):
  group=groups[key];assert np.ptp(p[group],axis=0).max()<1e-5
  if len(group)>1 and result:
   u=m.x(6,18,6)
   score=np.linalg.norm(u[group,2:]-u[result[-1],2:],axis=1)
   group=[v for v,d in zip(group,score) if d<=score.min()+1e-7]
  assert np.ptp(m.x(6,18,6)[group,2:],axis=0).max()<1e-5
  result.append(group[0])
 return result[::-1]
body_mesh.out=dest=Path('work/ninefix')
dest.mkdir()
m=Edit(f)
for i in [0,1,8,10,11,12,16]:
 t=m.t(i);w=m.x(i)[t];x,y,z=w.mean(1).T
 k=(abs(x)>1.11)&(y<1.431)&(z>-2.269)&(z<2.261)
 if i==6:k&=(w[:,:,2].min(1)>-2.2618)&(w[:,:,2].max(1)<2.2536)
 if i==1:k&=(w[:,:,1].max(1)<1.43)&(abs(w[:,:,0]).max(1)>1.245)
 if i==16:k&=(y>.7)&(y<.76)
 m.faces[i]=t[~k].tolist()
 print(i,k.sum())
def side(s):
 p=m.x(6);x,y,z=p.T
 edges=[]
 for zz in [-2.2616,2.25345]:
  j=np.where((x*s>1.2)&(abs(z-zz)<.00012)&(y<1.43))[0]
  edges.append(edge_ids(j,p,y))
 a,b=edges
 A,B=z[a[5]],z[b[5]]
 Y=y[a];X=abs(x[a]);uv=m.x(6,18,6)
 U=uv[a[6]];V=(uv[b[6]]-U)/(B-A);H=(uv[a[8]]-U)/(Y[8]-Y[6])
 def skin(r,h):return np.interp(h,Y,X)+(np.interp(h,y[b],abs(x[b]))-np.interp(h,Y,X))*(r-A)/(B-A)
 cuts=[A,-.963,.400,1.898,B] if s<0 else [A,-.899,.483,1.934,B]
 centers=[(l+r)/2 for l,r in zip(cuts,cuts[1:4])]
 print(s,centers, U,V,H)
 def vert(i,r,h,d,n=None,tex=None,c=123):
  if n is None:n=unit(np.array([s,-(skin(r,h+.003)-skin(r,h-.003))/.006,0]))
  if tex is None:tex=U+V*(r-A)+H*(h-Y[6]) if i in (6,19) else [r*3,h*3]
  return m.add(i,pack(m,i,[s*(skin(r,h)+d),h,r],n,tex,c))
 def plane(i,ids):quad(m,i,ids,np.array([s,0,0]))
 def box(r,h,w,g,rad,levels,i=8,c=96):
  last=None
  for inset,depth in levels:
   pts=[]
   for k,(u,vv) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
    for theta in np.linspace(k*np.pi/2,(k+1)*np.pi/2,6):
     R=max(.0003,rad-inset)
     pts.append(vert(i,r+u*(w/2-inset-R)+R*np.cos(theta),h+vv*(g/2-inset-R)+R*np.sin(theta),depth,c=c))
   if last:
    for l in range(len(pts)):plane(i,[last[l-1],last[l],pts[l],pts[l-1]])
   last=pts
  mid=vert(i,r,h,depth,c=c)
  for l in range(len(pts)):tri(m,i,[mid,last[l-1],last[l]],np.array([s,0,0]))
 # Sample the existing light face UV mapping for this side, keeping both lamp channels.
 pp=m.x(12);jj=np.where((s*pp[:,0]>1.24)&(pp[:,2]<-.8)&(pp[:,2]>-2)&(abs(pp[:,1]-.835)<.015))[0]
 uv4=m.x(12,18,4)[jj];center=uv4.mean(0)
 def lamp(r):
  h=.537
  box(r,h,.084,.084,.0419,[ (0,0),(.004,.006),(.009,.007)],0,90)
  def pt(t,k,d):
   u,vv=k*np.cos(t),k*np.sin(t)
   return vert(12,r+.033*u,h+.033*vv,d,unit(np.array([s,.24*vv-.07,.24*u])),center+[.067*u,.013*vv,.019*u,.0038*vv],116)
  mid=pt(0,0,.017);last=None
  for K,D in [(.64,.015),(1,.010),(1.015,.006)]:
   ring=[pt(t,K,D) for t in np.arange(32)*np.pi/16]
   for j in range(32):
    if last:plane(12,[last[j-1],last[j],ring[j],ring[j-1]])
    else:tri(m,12,[mid,ring[j-1],ring[j]],np.array([s,0,0]))
   last=ring
 # Cut the recesses into the original curved panel profile.
 panels=[(r,.786,.207,.132,.026) for r in centers]
 R=(cuts[3]+B)/2
 if s<0:panels.extend([(R,1.102,.216,.284,.023),(R,.793,.295,.201,.012)])
 else:panels.append((R,.501,.183,.061,.012))
 def sdf(r,h,q):
  a,b,w,g,rad=q;u=abs(r-a)-w/2+rad;v=abs(h-b)-g/2+rad
  return min(max(u,v),0)+np.hypot(max(u,0),max(v,0))-rad
 def depth(r,h):
  d=min(abs(r-t) for t in cuts[1:-1])
  seam=min(d,abs(h-.631))
  D=-.007*max(0,min(1,(.006-seam)/.004))
  for q in panels:
   if abs(r-q[0])<q[2]/2+.01 and abs(h-q[1])<q[3]/2+.01:
    D=min(D,-.016*max(0,min(1,(.004-sdf(r,h,q))/.012)))
  return D

 # Keep every original triangle's plane, interpolating attributes at local cuts.
 old=-.6576 if s<0 else .0814
 for i in (6,19):
  orig=m.t(i);w=m.x(i)[orig];xx,yy,zz=w.mean(1).T
  mask=(xx*s>1.11)&(yy<1.431)&(w[:,:,2].min(1)>-2.2618)&(w[:,:,2].max(1)<2.2536)
  if not mask.any():continue
  todo=[]
  for face in orig[mask]:
   poly=[data(i,m,k) for k in face]
   if all(abs(vv[2]-old)<.00799 for vv in poly) or all(abs(vv[2]-old)<.0082 for vv in poly):continue
   todo.append(poly)
  if i==6:
   m.faces[i]=[face for face in m.faces[i] if max(face)>=len(p) or not ((p[face,0]*s).mean()>1.11 and p[face,1].mean()<1.431 and p[face,2].min()>-2.2618 and p[face,2].max()<2.2536)]
   left,right=edges
   def rim(z0):
    ids=np.where((abs(z-z0)<.00012)&(s*x>1.2)&(y<1.43))[0]
    return edge_ids(ids,p,y)
   a0,b0=rim(old-.008),rim(old+.008)
   print('rim',len(a0),len(b0));assert len(a0)==len(b0)
   for j in range(len(a0)-1):
    ids=[a0[j],a0[j+1],b0[j+1],b0[j]]
    if s<0:ids.reverse()
    for l in (1,2):
     poly=[data(i,m,k) for k in (ids[0],ids[l],ids[l+1])]
     if np.cross(poly[1][:3]-poly[0][:3],poly[2][:3]-poly[0][:3])[0]*s>0:poly.reverse()
     todo.append(poly)
  else:m.faces[i]=[]
  def section(polys,axis,values):
   for val in values:
    result=[]
    for poly in polys:
     if min(q[axis] for q in poly)<val<max(q[axis] for q in poly):
      result.extend(piece for piece in split(poly,lambda q:q[axis]-val) if len(piece)>=3)
     else:result.append(poly)
    polys=result
   return polys
  todo=section(todo,2,[r+offset for r in cuts[1:-1] for offset in (-.006,-.002,.002,.006)])
  todo=section(todo,1,[.625,.629,.633,.637])
  for r,h,width,height,rad in panels:
   region=[];rest=[]
   for poly in todo:
    if any(min(q[axis] for q in poly)>pos+size/2+.01 or max(q[axis] for q in poly)<pos-size/2-.01 for axis,pos,size in [(2,r,width),(1,h,height)]):rest.append(poly)
    else:region.append(poly)
   for axis,pos,size in [(2,r,width),(1,h,height)]:
    region=section(region,axis,[pos+sign*(size/2+offset) for sign in (-1,1) for offset in (.005,-.003,-.009,-.016,-.024)])
   todo=rest+region
  def make(vv):
   q=vv.copy();d=depth(q[2],q[1])
   if d<0:
    q[0]+=s*d;q[-4:-1]*=max(.31,1+d*95)
   q[3:6]=unit(q[3:6]);q[6:9]=unit(q[6:9]-q[3:6]*(q[3:6]@q[6:9]))
   return row(i,m,q)
  for poly in todo:emit(m,i,poly,make)
 for r in centers:
  box(r,.786,.201,.126,.023,[(0,-.012),(.005,.001),(.011,.002),(.017,-.009)],8,78)
  box(r,.804,.158,.038,.009,[(0,-.008),(.004,.001),(.007,.003)],0,115)
  box(r,.764,.128,.021,.009,[(0,-.008),(.003,-.006)],8,46)
  lamp(r)
 if s<0:
  box(R,1.102,.210,.278,.021,[(0,-.013),(.004,-.002),(.007,-.001)],6)
  box(R,1.102,.048,.059,.007,[(0,-.001),(.004,.002)],8)
  box(R-.052,1.025,.021,.021,.010,[(0,-.001),(.003,.003)],10)
  box(R,.793,.29,.194,.01,[(0,-.012),(.005,.001)],8,80)
  box(R,.815,.236,.012,.004,[(0,.001),(.002,.004)],10)
 else:box(R,.501,.178,.056,.01,[(0,-.012),(.003,-.001)],8)
for s in [-1,1]:side(s)
m.save()




