from rtbase import *
base=Path("vehicle/bus/fusoace25")
roots=[root/base]
names=['cabin/'+i for i in ['cab_121h4','doors_121h4','win_open','windscreen']]+['interior/model/'+i for i in ['standard_121h4','standard_121h4_int','anim']]
def file(j,i):return roots[j]/(names[i]+('' if j==0 else '_uk')+'.pmg')
def model(j,i):
 assert j==-1
 return M(file(j,i))
off=[0]*4+[np.array([-.298865795,1.394894719,-.31725651]),np.array([.685,2.2,-4.3]),np.array([.685,2.2,-4.3])]

def ref(m,i):
 k=m.p[i,4];return m.md[struct.unpack_from('<i',m.md,struct.unpack_from('<i',m.md,56)[0]+4*k)[0]:].split(b'\0')[0].decode()
def region(p):
 x,y,z=p.T;return (abs(x)>.98)&(y>1.45)&(y<3.49)&(z>-4.43)&(z< -2.47)
def attr(m,i):
 a=m.p[i];return np.ndarray((a[1],a[15]),'u1',m.d,a[16])

def sec(a,k,i,s,h):
 p=a.x(k)+off[i];f=a.t(k);b=p[f];mask=(b[:,:,1].min(1)<=h)&(b[:,:,1].max(1)>h)&((s*b[:,:,0]).max(1)>1.03)&(b[:,:,2].min(1)<-2.6)&(b[:,:,2].max(1)>-4.65)
 for j in np.where(mask)[0]:
  tri=b[j];r=[]
  for x,y in zip(tri,np.roll(tri,1,0)):
   if min(x[1],y[1])<=h<max(x[1],y[1]):r.append(x+(y-x)*(h-x[1])/(y[1]-x[1]))
  if min(s*v[0] for v in r)>1 and min(v[2] for v in r)<-2.6 and max(v[2] for v in r)>-4.65:yield j,r
def ranges(a,k,i,s,h):
 rr=sorted((min(v[2] for v in r),max(v[2] for v in r),min(v[0]*s for v in r),max(v[0]*s for v in r)) for j,r in sec(a,k,i,s,h))
 out=[]
 for l,u,x,y in rr:
  if out and l<out[-1][1]+.004:
   z=out[-1];z[1:]=max(u,z[1]),min(x,z[2]),max(y,z[3])
  else:out.append([l,u,x,y])
 return ' '.join('/'.join(str(round(z*1000)) for z in b) for b in out)

def groups(m,k,i):
 p=m.x(k)+off[i];f=m.t(k);_,j=np.unique(p.round(5),axis=0,return_inverse=True)
 par=list(range(len(p)))
 def find(v):
  while v!=par[v]:par[v]=par[par[v]];v=par[v]
  return v
 for u,v,w in j[f]:
  par[find(u)]=par[find(v)]=find(w)
 d={}
 for idx,v in enumerate(j[f[:,0]]):d.setdefault(find(v),[]).append(idx)
 for g in d.values():
  ids=np.unique(f[g]);yield g,ids,p[ids]
