from models import *
door=model(-1,1)
def select(n,l):
 k,=[k for k,p in enumerate(door.p) if p[0]==n*3 and p[3]==l]
 return k
door_indices=[select(n,1) for n in (588,134,60,30,532)]+[select(311,0)]
assert len(set(door_indices))==6
from railframe import frame
def rail(m,i,k):
 p=m.x(k).astype(float)+off[i];x,y,z=(frame(m,k,p,off[i]) if i==6 else p).T
 dy=y-1.95-.305*(z+4.51)
 sel=(x<-1.215)&(z>-5.14)&(z<-4.48)&((z<-4.97)|(z>-4.85))
 # common upper frame and frit; taper movement along the glass edges
 d=.14*np.interp(dy,[-.058,-.008,.03,.30],[0,1,1,0])*sel
 if k not in ({1:door_indices,6:[4,7,14,15]}[i]):d[:]=0
 q=p.copy();q[:,1]+=d
 f=m.t(k)
 def cross(v):
  A,B,C=v[f].transpose(1,0,2);return np.cross(B-A,C-A)
 c=cross(p);e=cross(q)
 bad=np.where(((c*e).sum(1)<0)&(np.linalg.norm(c,axis=1)>1e-9))[0]
 if np.any(d):print(i,k,np.count_nonzero(d),len(bad),bad[:5])
 return q,d,bad

def build(i):
 m=model(-1,i);hdr=bytearray(m.d[:m.h[24]]);parts=m.p.copy();vp=bytearray();ip=bytearray()
 for k,part in enumerate(parts):
  rows=attr(m,k).copy();f=m.t(k).copy()
  if i!=5:
   q,d,bad=rail(m,i,k);assert not len(bad)
   rows[d>0,4:8]=(q[d>0,1]-(off[i][1] if i==6 else 0)).astype('f4').view('u1').reshape(-1,4)
  elif k in (16,25,29):
   remove=[]
   for g,ids,p in groups(m,k,i):
    x,y,z=p.mean(0)
    if -1.15<x<-1.06 and 2.28<y<2.46 and -4.32<z<-4.21:remove.extend(g)
   assert len(remove)=={16:4,25:234,29:10}[k]
   used=np.ones(len(rows),bool);used[f[remove].flatten()]=False;f=np.delete(f,remove,axis=0);used[f.flatten()]=True
   rows=rows[used];f=(np.cumsum(used)-1)[f]
  elif k==9:
   extra=[];ps=m.x(5)+off[5]
   for ix,s in [(137,-1),(147,1)]:
    idx=f[ix].copy();lo=int(idx[0]);hi=int(idx[2 if s<0 else 1]);far=int(idx[1 if s<0 else 2])
    line=[lo];P=m.x(k)+off[i]
    anchors=[(1.213,1.506,-4.304),(1.216,1.774,-4.362),(1.211,1.838,-4.366),(1.200,2.167,-4.373)] if s<0 else [(1.212,1.504,-4.296),(1.21,1.774,-4.362),(1.208,1.842,-4.366),(1.199,2.168,-4.373)]
    for X,Y,Z in anchors:
     dis=np.linalg.norm(ps-[s*X,Y,Z],axis=1);assert min(dis)<.0015
     j=np.argmin(dis);v=ps[j];t=(v[1]-P[lo,1])/(P[hi,1]-P[lo,1]);raw=rows[lo].copy()
     raw[:12]=m.x(5)[j].view('u1')
     raw[40:44]=np.rint(rows[lo,40:44]*(1-t)+rows[hi,40:44]*t)
     uv=m.x(9,18,2)[lo]*(1-t)+m.x(9,18,2)[hi]*t
     uv[1]-=(v[2]-((1-t)*P[lo,2]+t*P[hi,2]))*5.85
     raw[44:]=uv.astype('f4').view('u1');line.append(len(rows));rows=np.vstack([rows,raw])
    line.append(hi)
    tris=[[u,far,v] if s<0 else [u,v,far] for u,v in zip(line,line[1:])]
    f[ix]=tris[0];extra.extend(tris[1:])
   f=np.vstack([f,extra])
  if k not in [9,16,25,29] or i!=5:assert np.array_equal(f,m.t(k))
  if i!=5:assert np.array_equal(rows[:,8:],attr(m,k)[:,8:])
  assert len(rows)>f.max() and len(f)
  part[0]=f.size;part[1]=len(rows);shift=len(hdr)+len(vp)-part[16]
  for j in range(16,24):
   if part[j]>=0:part[j]+=shift
  part[24]=len(ip);vp+=rows.tobytes();ip+=f.astype('u2').tobytes();ip+=bytes(-len(ip)%4)
 parts[:,24]+=len(hdr)+len(vp);hdr[m.h[21]:m.h[22]]=parts.tobytes()
 struct.pack_into('<3i',hdr,100,len(vp),len(hdr)+len(vp),len(ip))
 dest=out/m.q.relative_to(root);dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(hdr+vp+ip)
 if i!=5:assert hdr==m.d[:len(hdr)]
 print(i,parts[:,1].sum(),parts[:,0].sum()//3)
for i in [1,6,5]:build(i)
