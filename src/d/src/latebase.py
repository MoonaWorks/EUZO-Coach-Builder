from pathlib import Path
import numpy as np,struct,os,sys,hashlib,json
here=Path(__file__).resolve().parent
u=Path(os.environ['STOCK'])
root=Path(os.environ['PHASE_IN'])
class M:
 def __init__(self,q):
  self.q=q;self.d=q.read_bytes();self.md=(q.with_suffix('.pmd') if q.with_suffix('.pmd').exists() else root/q.relative_to(out).with_suffix('.pmd')).read_bytes();self.h=np.frombuffer(self.d,'i4',28);self.p=np.frombuffer(self.d,'i4',self.h[1]*25,self.h[21]).reshape(-1,25)
 def x(self,i,j=16,n=3):
  a=self.p[i];return np.ndarray((a[1],n),'f4',self.d,a[j],(a[15],4))
 def t(self,i):
  a=self.p[i];return np.frombuffer(self.d,'u2',a[0],a[24]).reshape(-1,3)
 def mat(self,j):
  path=self.md[struct.unpack_from('<i',self.md,struct.unpack_from('<i',self.md,56)[0]+4*j)[0]:].split(b'\0')[0][1:].decode()
  return (root/path if (root/path).exists() else u/path).read_text()


out=Path(os.environ['PHASE_OUT']);f=B=L=None
def path(q):return q.relative_to(root).as_posix()
def put(k,b):
 q=out/k;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
def materialref(m,j):
 p=struct.unpack_from('<i',m.md,56)[0];return m.md[struct.unpack_from('<i',m.md,p+4*j)[0]:].split(bytes(1))[0].decode()
class Edit(M):
 def __init__(self,q):
  super().__init__(q);self.rows=[];self.faces=[];self.refs=[];self.parts=list(self.p.copy())
  self.loc=bytearray(self.d[self.h[20]:self.h[21]])
  self.looks=struct.unpack_from('<i',self.md,8)[0]
  for i,a in enumerate(self.p):
   self.rows.append([self.d[j:j+a[15]] for j in range(a[16],a[16]+a[1]*a[15],a[15])]);self.faces.append(self.t(i).tolist())
   self.refs.append([materialref(self,a[4]+r*struct.unpack_from('<I',self.md,4)[0]) for r in range(self.looks)])
  self.cache={}
 def extra(self,template,ref):
  i=len(self.parts);a=template.copy();a[4]=i;self.parts.append(a);self.rows.append([]);self.faces.append([]);self.refs.append([ref]*self.looks);return i
 def pos(self,i,k):return np.array(struct.unpack_from('<3f',self.rows[i][k]))
 def add(self,i,b):
  assert len(b)==self.parts[i][15]
  key=(i,bytes(b))
  if key not in self.cache:self.cache[key]=len(self.rows[i]);self.rows[i].append(b)
  return self.cache[key]
 def save(self):
  n=len(self.parts);a=self.h;start=a[20]+len(self.loc);hdr=bytearray(self.d[:a[20]]+self.loc+bytes(n*100)+getattr(self,"pool",self.d[a[22]:a[24]]))
  hh=np.frombuffer(hdr,'i4',28);hh[1]=n;hh[21]=start;hh[5]=len(self.loc)//44;hh[23]=len(hdr)-start-n*100;
  if len(self.loc)!=a[21]-a[20]:
   assert a[2]==1 and a[19]==112
   struct.pack_into('<i',hdr,128,int(hh[5]))
  hh[22]=start+n*100;hh[24]=len(hdr);assert a[2]==1 or len(self.p)==n or (self.q==root/rel and a[2]==3 and n==10 and len(self.p)==9)
  if a[2]==1:struct.pack_into('<i',hdr,a[19]+8,n)
  assert hdr[a[18]:a[19]]==self.d[a[18]:a[19]]
  vp=bytearray();ip=bytearray();bounds=[]
  for i,part in enumerate(self.parts):
   it=np.array(self.faces[i],int);used,idx=np.unique(it,return_inverse=True)
   assert len(used)>0 and len(used)<65536,(i,len(used))
   b=b''.join(self.rows[i][j] for j in used);off=int(part[16])
   for j in range(16,24):
    if part[j]>=0:part[j]+=len(hdr)+len(vp)-off
   part[0]=it.size;part[1]=len(used);part[24]=len(ip)
   pt=np.ndarray((len(used),3),'f4',b,0,(part[15],4));bounds.append(pt)
   if i>=len(self.p) or len(used)!=self.p[i,1] or self.q!=f:
    bx=part[5:15].view('f4');bx[4:7]=pt.min(0);bx[7:]=pt.max(0);bx[:3]=(bx[4:7]+bx[7:])/2;bx[3]=np.linalg.norm(pt-bx[:3],axis=1).max()+1e-5
   vp+=b;ip+=idx.astype('<u2').tobytes();ip+=bytes(-len(ip)%4)
  hh[25]=len(vp);hh[26]=len(hdr)+len(vp);hh[27]=len(ip)
  if self.q!=f:
   pt=np.vstack(bounds);bx=hh[8:18].view('f4');bx[4:7]=pt.min(0);bx[7:]=pt.max(0);bx[:3]=(bx[4:7]+bx[7:])/2;bx[3]=np.linalg.norm(pt-bx[:3],axis=1).max()+1e-5
  for i,p0 in enumerate(self.parts):
   p0[24]+=hh[26];hdr[start+100*i:start+100*(i+1)]=p0.tobytes()
  put(path(self.q),hdr+vp+ip)
  p0=struct.unpack_from('<i',self.md,56)[0];header=bytearray(self.md[:p0]);refs=[];pool=bytearray();offset=p0+4*n*self.looks
  for r in range(self.looks):
   for j in range(n):
    refs.append(offset+len(pool));pool+=self.refs[j][r].encode()+b'\0'
  struct.pack_into('<i',header,4,n);struct.pack_into('<i',header,32,len(pool));struct.pack_into('<i',header,60,offset)
  md=header+struct.pack('<%di'%len(refs),*refs)+pool
  if (md!=self.md or self.q in [B,L]) and not (self.q==root/rel and n==7):put(path(self.q)[:-1]+'d',md)
  print(self.q.name,n,len(hdr+vp+ip))
def groups(m,i):
 t=m.t(i);d={}
 for j,face in enumerate(t):
  for k in face:d.setdefault(tuple(m.x(i)[k].round(5)),[]).append(j)
 todo=set(range(len(t)))
 while todo:
  g=[todo.pop()]
  for j in g:
   for k in t[j]:
    for q in d[tuple(m.x(i)[k].round(5))]:
     if q in todo:g.append(q);todo.remove(q)
  yield np.unique(t[g])
rel=Path('vehicle/bus/fusoace25/accessory/f_light/standard_led.pmg')
