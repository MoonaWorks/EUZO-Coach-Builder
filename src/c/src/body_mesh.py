from six import *
import hashlib
out=Path('work/delta6b')
def put(k,b):
 q=out/k;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
def mat(b):
 if isinstance(b,str):b=b.encode()
 k=hashlib.sha256(b'fusoace25.rear6'+b).hexdigest()[:16]
 name='automat/'+k[:2]+'/'+k+'.mat'
 put(name,b);return '/'+name
def unit(a):return a/np.linalg.norm(a)
def path(q):
 if q in [B,L]:return 'vehicle/bus/fusoace25/accessory/'+q.parent.name+'/'+q.name
 return q.relative_to(root).as_posix()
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
  n=len(self.parts);a=self.h;start=a[21];hdr=bytearray(self.d[:a[20]]+self.loc+bytes(n*100)+self.d[a[22]:a[24]])
  hh=np.frombuffer(hdr,'i4',28);hh[1]=n;hh[22]=start+n*100;hh[24]=len(hdr);assert a[2]==1 or len(self.p)==n
  if a[2]==1:struct.pack_into('<i',hdr,a[19]+8,n)
  assert hdr[a[18]:a[19]]==self.d[a[18]:a[19]]
  vp=bytearray();ip=bytearray();bounds=[]
  for i,part in enumerate(self.parts):
   part[4]=i;it=np.array(self.faces[i],int);used,idx=np.unique(it,return_inverse=True)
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
  if md!=self.md or self.q in [B,L]:put(path(self.q)[:-1]+'d',md)
  print(self.q.name,n,len(hdr+vp+ip))
def data(i,m,k):
 a=m.p[i];b=m.rows[i][k];z=np.frombuffer(b,'f4').astype(float);z[(a[19]-a[16])//4]=0
 return np.r_[z,list(b[a[19]-a[16]:a[19]-a[16]+4])]
def row(i,m,z):
 a=m.parts[i];b=bytearray(z[:-4].astype('f4').tobytes());o=a[19]-a[16];b[o:o+4]=bytes(np.rint(z[-4:]).astype('u1'));return b
def pack(m,i,p,n,uv,c=128):
 a=m.parts[i];n=unit(n);b=struct.pack('<6f',*p,*n)
 if a[21]>=0:
  tang=unit(np.cross([0,1,0],n));b+=struct.pack('<4f',*tang,1)
 return b+bytes([c,c,c,255])+struct.pack('<%df'%len(uv),*uv)
def split(poly,fn):
 neg=[];pos=[]
 for a,b in zip(poly,poly[1:]+poly[:1]):
  x,y=fn(a),fn(b)
  if x<=0:neg.append(a)
  if x>=0:pos.append(a)
  if x*y<0:
   z=(a*y-b*x)/(y-x);neg.append(z);pos.append(z)
 return neg,pos
def partition(poly,planes):
 outside=[]
 for fn in planes:
  if not poly:break
  poly,rem=split(poly,fn)
  if len(rem)>2:outside.append(rem)
 return outside,poly
def emit(m,i,poly,make):
 if len(poly)<3:return
 js=[m.add(i,make(z)) for z in poly]
 for j in range(1,len(js)-1):
  face=[js[0],js[j],js[j+1]]
  p,q,r=[m.pos(i,k) for k in face]
  if np.linalg.norm(np.cross(q-p,r-p))>1e-11:m.faces[i].append(face)


