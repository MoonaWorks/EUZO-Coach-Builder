from pathlib import Path
import numpy as np, struct, hashlib

def stats(m):return [len(m.p),int(m.p[:,1].sum()),int(m.p[:,0].sum()//3)]
class M:
 def __init__(self,q,md=None):
  self.q=q;self.d=q.read_bytes();self.md=md if md is not None else q.with_suffix('.pmd').read_bytes()
  if self.d[:4]!=b'\x15gmP':raise ValueError('PMG version')
  self.h=np.frombuffer(self.d,'<i4',28)
  self.p=np.frombuffer(self.d,'<i4',self.h[1]*25,self.h[21]).reshape(-1,25)
 def uv(self,i,layer):
  row=self.p[i]
  if row[18]<0 or row[18]-row[16]+8*(layer+1)>row[15]:raise ValueError('UV layer')
  return self.x(i,18,2*(layer+1))[:,2*layer:]
 def x(self,i,j=16,n=3):
  a=self.p[i];return np.ndarray((a[1],n),'f4',self.d,a[j],(a[15],4))
 def t(self,i):
  a=self.p[i];return np.frombuffer(self.d,'u2',a[0],a[24]).reshape(-1,3)
def attr(m,i):
 a=m.p[i];return np.ndarray((a[1],a[15]),'u1',m.d,a[16])
def unit(a):return a/np.linalg.norm(a)
def materialref(m,j):
 p=struct.unpack_from('<i',m.md,56)[0];return m.md[struct.unpack_from('<i',m.md,p+4*j)[0]:].split(bytes(1))[0].decode()
class Edit(M):
 def __init__(self,q,md=None):
  super().__init__(q,md);self.rows=[];self.faces=[];self.refs=[];self.parts=list(self.p.copy())
  self.loc=bytearray(self.d[self.h[20]:self.h[21]])
  self.looks=struct.unpack_from('<i',self.md,8)[0]
  for i,a in enumerate(self.p):
   self.rows.append([self.d[j:j+a[15]] for j in range(a[16],a[16]+a[1]*a[15],a[15])]);self.faces.append(self.t(i).tolist())
   self.refs.append([materialref(self,i+r*len(self.p)) for r in range(self.looks)])
  self.cache={}
 def extra(self,template,ref):
  i=len(self.parts);a=template.copy();a[4]=i;self.parts.append(a);self.rows.append([]);self.faces.append([]);self.refs.append([ref]*self.looks);return i
 def pos(self,i,k):return np.array(struct.unpack_from('<3f',self.rows[i][k]))
 def add(self,i,b):
  assert len(b)==self.parts[i][15]
  key=(i,bytes(b))
  if key not in self.cache:self.cache[key]=len(self.rows[i]);self.rows[i].append(b)
  return self.cache[key]
 def save(self,destination,preserve=False,preserve_piece_bounds=()):
  n=len(self.parts);a=self.h;start=a[21];hdr=bytearray(self.d[:a[20]]+self.loc+bytes(n*100)+self.d[a[22]:a[24]])
  hh=np.frombuffer(hdr,'i4',28);hh[1]=n;hh[22]=start+n*100;hh[24]=len(hdr);struct.pack_into('<i',hdr,120,n)
  vp=bytearray();ip=bytearray();bounds=[]
  for i,part in enumerate(self.parts):
   it=np.array(self.faces[i],int);used,idx=np.unique(it,return_inverse=True)
   assert len(used)>0 and len(used)<65536,(i,len(used))
   b=b''.join(self.rows[i][j] for j in used);off=int(part[16])
   for j in range(16,24):
    if part[j]>=0:part[j]+=len(hdr)+len(vp)-off
   part[0]=it.size;part[1]=len(used);part[24]=len(ip)
   pt=np.ndarray((len(used),3),'f4',b,0,(part[15],4));bounds.append(pt)
   if i not in preserve_piece_bounds and (i>=len(self.p) or len(used)!=self.p[i,1] or not preserve):
    bx=part[5:15].view('f4');bx[4:7]=pt.min(0);bx[7:]=pt.max(0);bx[:3]=(bx[4:7]+bx[7:])/2;bx[3]=np.linalg.norm(pt-bx[:3],axis=1).max()+1e-5
   vp+=b;ip+=idx.astype('<u2').tobytes();ip+=bytes(-len(ip)%4)
  hh[25]=len(vp);hh[26]=len(hdr)+len(vp);hh[27]=len(ip)
  if not preserve:
   pt=np.vstack(bounds);bx=hh[8:18].view('f4');bx[4:7]=pt.min(0);bx[7:]=pt.max(0);bx[:3]=(bx[4:7]+bx[7:])/2;bx[3]=np.linalg.norm(pt-bx[:3],axis=1).max()+1e-5
  for i,p0 in enumerate(self.parts):
   p0[24]+=hh[26];hdr[start+100*i:start+100*(i+1)]=p0.tobytes()
  with destination.open("xb") as stream:stream.write(hdr+vp+ip)
  p0=struct.unpack_from('<i',self.md,56)[0];header=bytearray(self.md[:p0]);refs=[];pool=bytearray();offset=p0+4*n*self.looks
  for r in range(self.looks):
   for j in range(n):
    refs.append(offset+len(pool));pool+=self.refs[j][r].encode()+b'\0'
  struct.pack_into('<i',header,4,n);struct.pack_into('<i',header,32,len(pool));struct.pack_into('<i',header,60,offset)
  md=header+struct.pack('<%di'%len(refs),*refs)+pool
  if md!=self.md:raise ValueError('Unexpected PMD change')
  print(self.q.name,n,len(hdr+vp+ip))
def groups(m,k,i):
 p=m.x(k)+0;f=m.t(k);_,j=np.unique(p.round(5),axis=0,return_inverse=True)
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
def det(x):return np.linalg.det(x[:,1:]-x[:,:1])
def collision(u,v,skip=False):
 lo=v.min(1);hi=v.max(1);hits=[]
 for j,t in enumerate(u):
  ix=np.where(((hi>t.min(0)+1e-7)&(lo<t.max(0)-1e-7)).all(1))[0]
  if skip:ix=ix[ix>j]
  if not len(ix):continue
  m=v[ix];e=np.concatenate([np.broadcast_to(t,m.shape),m],axis=1)
  n=(e[:,[1,2,0,4,5,3]]-e)[:,:,[1,0]]*[1,-1];n/=np.maximum(1e-15,np.linalg.norm(n,axis=2,keepdims=True))
  d=n@t.T;f=n@m.transpose(0,2,1)
  ok=(np.minimum(d.max(2),f.max(2))-np.maximum(d.min(2),f.min(2))>2e-7).all(1)
  hits.extend((j,int(vv)) for vv in ix[ok])
 return hits


