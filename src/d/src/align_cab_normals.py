from models import *
from collections import Counter

cab=model(-1,0)
def edges(s,h):
 r=[v[2] for j,vs in sec(cab,9,0,s,h) for v in vs]
 return min(r),max(r)
def unit(v):return v/max(np.linalg.norm(v),1e-15)
def reshape(a,i,k):
 f=a.t(k).copy();P=a.x(k).astype(float)+off[i];Q=P.copy();raw=attr(a,k).copy()
 keep=np.ones(len(f),bool);special=set();removed=[];edit=set()
 if (i,k) in [(4,1),(4,4),(4,3),(5,5),(5,0),(5,4),(5,15),(5,22),(5,25),(5,13),(5,14)]:
  for g,ids,v in groups(a,k,i):
   lo=v.min(0);hi=v.max(0);s=int(np.sign(v[0,0]))
   if i==4 and k in (1,4) and lo[1]>2.95 and hi[1]<3.22 and lo[2]>-4.32 and hi[2]<-4.12 and min(abs(v[:,0]))>1.08 or i==5 and k in (4,15,22,25) and lo[1]>2.95 and hi[1]<3.22 and lo[2]>-3.31 and hi[2]<-3.17 and min(abs(v[:,0]))>1.08:
    keep[g]=False;removed.append((s,len(g)));continue
   typ=(i,k,g[0])
   if typ in [(4,1,6152),(4,1,6224),(4,4,29039),(4,4,29111),(5,5,11298),(5,5,11578),(4,3,438),(4,3,518),(5,0,1322),(5,0,1476)]:
    shadow=k in (0,3)
    levels=[2.25,2.51,2.76,3.01,3.26] if i==5 and not shadow else ([2.22,3.30] if shadow else [2.25,2.76,3.27])
    for h in levels:
     row=ids[abs(v[:,1]-h)<.04];assert len(row)==(2 if shadow else (4 if i==4 else 8))
     halves=np.split(row[np.argsort(P[row,2])],2)
     for side,half in enumerate(halves):
      seq=half[np.argsort(abs(P[half,0]))]
      for rank,j in enumerate(seq):
       y=P[j,1];l,r=edges(s,y)
       bevel=([0] if shadow else ([.009,0] if i==4 else [.009,.002,0,0]))[rank]
       Q[j,2]=r-bevel if side else l+bevel
       if not shadow and not side and rank==len(seq)-1:
        Q[j,2]=-4.3746
        Q[j,0]=s*(abs(P[j,0])-.012)
        if i==4 and s==1:
         Q[j,2]-=.005
         Q[j,0]-=.013
       if i==4 and side and not shadow and rank==1:
        Q[j,0]=s*np.interp(y,[2.262,2.767,3.279],[1.2407,1.2075,1.1587])
       if i==5 and k==5 and side and rank==3:
        Q[j,0]=s*np.interp(y,[2.26,2.518,2.765,3.013,3.26],[1.232,1.2189,1.1991,1.1792,1.152]+np.array([0,.0003,.0003,.0003,0])*(s<0))
       if i==5 and k==5:
        u=raw[j,44:52].view('f4')
        if side:u[0]-=5.86*(r-l-.086)
       edit.add(j)
    special.update(ids)
   if i==5 and k in (13,14) and (k==14 or (len(g)>100 and lo[1]>2.21 and hi[2]>5)):
    for j in ids:
     x,y,z=P[j];s=1 if x>0 else -1
     if not (2.22<y<3.314 and abs(x)>1.14 and -4.35<z<-3.8):continue
     if y<2.24 or y>3.3:continue
     if not (2.28<y<2.32 or 3.21<y<3.24):continue
     rear=z>(-3.94 if y<2.5 else -4.27)
     radius=np.interp(y,[2.287,2.294,2.309,3.215,3.231,3.237],[.023,.005,0,0,.005,.023])
     l,r=edges(s,y)
     Q[j,2]=r+.012+radius if rear else l-.003-radius*.38
     edit.add(j)
 if removed:print('removed',i,k,removed)
 if edit:
  assert all(abs(P[j,0])>1.08 and -4.4<P[j,2]<-3.8 and 2.18<P[j,1]<3.32 for j in edit)
  ids=sorted(edit)
  raw[ids,:12]=(Q[ids]-off[i]).astype('f4').view('u1')
  def normals(v):
   a0,b0,c0=v[f].transpose(1,0,2);return np.cross(b0-a0,c0-a0)
  before=normals(P);after=normals(Q)
  pick=np.where(np.isin(f,ids).any(1))[0]
  print('edit',i,k,len(ids),len(pick),'flip',sum(np.sum(before[pick]*after[pick],1)<0),'deg',sum(np.linalg.norm(after[pick],axis=1)<1e-9))
  if special and k not in [0,3]:
   for j in ids:
    faces=pick[(f[pick]==j).any(1)]
    n=unit(sum(unit(after[t]) for t in faces))
    if n@a.x(k,17)[j]<0:n=-n
    raw[j,12:24]=n.astype('f4').view('u1')
    old=a.x(k,21)[j];tan=unit(old-n*(n@old));raw[j,24:36]=tan.astype('f4').view('u1')
  assert np.all(np.isfinite(raw[ids,:24].copy().view('f4')))
  assert np.array_equal(raw[~np.isin(np.arange(len(raw)),ids)],attr(a,k)[~np.isin(np.arange(len(raw)),ids)])
 used=np.ones(len(P),bool)
 if removed:
  used[f[~keep].flatten()]=False;used[f[keep].flatten()]=True
 ix=(np.cumsum(used)-1)[f[keep]]
 assert ix.max()<65536 and ix.min()>=0
 return raw[used].tobytes(),ix.astype('<u2').tobytes()
def build(i):
 a=model(-1,i);hdr=bytearray(a.d[:a.h[24]]);v=bytearray();index=bytearray();parts=a.p.copy()
 for k,p in enumerate(parts):
  b,t=reshape(a,i,k)
  p[0]=len(t)//2;p[1]=len(b)//p[15]
  shift=len(hdr)+len(v)-p[16]
  for j in range(16,24):
   if p[j]>=0:p[j]+=shift
  p[24]=len(index);v+=b;index+=t;index+=bytes(-len(index)%4)
 parts[:,24]+=len(hdr)+len(v)
 hdr[a.h[21]:a.h[22]]=parts.tobytes()
 struct.pack_into('<3i',hdr,100,len(v),len(hdr)+len(v),len(index))
 path=out/a.q.relative_to(roots[-1].parents[2]);path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(hdr+v+index)
 print(i,'counts',parts[:,1].sum(),parts[:,0].sum()//3)
if __name__=='__main__':
 for i in [4,5]:build(i)


