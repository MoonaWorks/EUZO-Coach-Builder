from guard import *
root=Path('work/exterior_trim');v=root/'vehicle/bus/fusoace25';f=v/'cabin/cab_121h4_uk.pmg';d,h,P=geom(f)
from guard import arr as readarr,tri as readtri
def arr(i,j=16,n=3):return readarr(d,P[i],j,n)
def tri(i):return readtri(d,P[i])
import itertools
src=Path('work/exterior_trim')
rel=f.relative_to(root)
assert d==(src/rel).read_bytes() and h[1]==26
out=Path('work/high');out.mkdir()
path=rel.parent.as_posix()+'/high_stop'
def write(k,data):
 dst=out/k;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(data)
def unit(v):return v/np.linalg.norm(v)
# Independent BC3 light channels, green = stop, alpha = position.
base=(v/'cabin/upper_tail.dds').read_bytes()
def blocks(img,mask):
 H,W=img.shape
 z=np.pad(img,((0,max(0,4-H)),(0,max(0,4-W))),mode='edge')
 a=z.reshape(max(1,H//4),4,max(1,W//4),4).transpose(0,2,1,3).reshape(-1,16)
 def color(t):
  if mask:return np.rint(t*63).astype(int)*32
  return np.rint((73+t*99)/255*31).astype(int)*2048+np.rint((8+12*t)/255*63).astype(int)*32+np.rint((17+11*t)/255*31).astype(int)
 lo=a.min(1);hi=a.max(1);c0=color(hi);c1=color(lo)
 index=np.array([1,3,2,0])[np.rint(3*(a-lo[:,None])/np.maximum(hi-lo,1e-8)[:,None]).astype(int)]
 bits=index@(1<<np.arange(0,32,2,dtype=np.int64))
 return b''.join(struct.pack('<BB6xHHI',0 if mask else 144,0,int(x),int(y),int(z0)) for x,y,z0 in zip(c0,c1,bits))
Y,X=np.mgrid[0:128,0:512].astype(float)
x=((X+.5)/512-.5)*.48;y=2.104-(Y+.5)*.12/128
dist=np.hypot(((x+.009)%.018)-.009,((y-2.076+.009)%.018)-.009)
led=np.exp(-(dist/.0058)**2)
for mask in (True,False):
 im=(.54+.46*led if mask else .27+.48*led+.09*np.cos(x*2100)+.09*np.cos(y*2100))
 data=bytearray(base[:148]);struct.pack_into('<II',data,12,128,512);struct.pack_into('<I',data,28,10)
 for lvl in range(10):
  data+=blocks(im,mask)
  if im.shape[0]>1:im=(im[::2]+im[1::2])/2
  if im.shape[1]>1:im=(im[:,::2]+im[:,1::2])/2
 name=path+('_mask' if mask else '_red')
 write(name+'.dds',data);target=('/'+name+'.dds').encode()
 write(name+'.tobj',(v/'cabin/upper_tail.tobj').read_bytes()[:40]+struct.pack('<Q',len(target))+target)
mat=(v/'cabin/upper_tail.mat').read_bytes()
mat=mat.replace(b'/vehicle/bus/man_lions_24/lights_difspec.tobj',('/'+path+'_red.tobj').encode()).replace(b'/vehicle/bus/fusoace25/cabin/upper_tail.tobj',('/'+path+'_mask.tobj').encode())
write(path+'.mat',mat)
md=f.with_suffix('.pmd').read_bytes()
assert md==(src/rel.with_suffix('.pmd')).read_bytes()
start=struct.unpack_from('<I',md,60)[0]
extra=('/'+path+'.mat').encode()+b'\0'
newmd=bytearray(md[:108]);refs=list(struct.unpack_from('<26I',md,108))
struct.pack_into('<I',newmd,4,27);struct.pack_into('<I',newmd,32,len(md)-start+len(extra));struct.pack_into('<I',newmd,60,start+4)
newmd+=struct.pack('<27I',*[i+4 for i in refs+[len(md)]])+md[start:]+extra
write(rel.with_suffix('.pmd'),newmd)
def token(name):
 return sum(' 0123456789abcdefghijklmnopqrstuvwxyz_'.index(c)*38**j for j,c in enumerate(name))
assert token('light_brr')==struct.unpack_from('<Q',d,h[20]+44*19)[0]
hook=b'flare.vehicle.brakel_noflr\0'
hook+=bytes(-len(hook)%4)
loc=struct.pack('<Q8fi',token('light_hstop'),0,2.052,6.417,1.,0.,0.,-1.,0.,h[23])
hdr=bytearray(d[:h[21]]+loc+d[h[21]:h[22]]+d[h[22]-100:h[22]]+d[h[22]:h[24]]+hook)
H=np.frombuffer(hdr,'i4',28);H[1]+=1;H[5]+=1;H[21]+=44;H[22]+=144;H[23]+=len(hook);H[24]=len(hdr)
struct.pack_into('<i',hdr,h[19]+8,27);struct.pack_into('<i',hdr,h[19]+16,H[5])
Q=np.frombuffer(hdr,'i4',27*25,H[21]).reshape(-1,25);Q[26,4]=26
w=arr(18)[tri(18)].astype(float)
w=w[(w[:,:,2].min(1)>6.3)&(w[:,:,1].min(1)<2.12)&(w[:,:,1].max(1)>1.98)]
inv=np.linalg.inv(np.concatenate([w[:,:,:2],np.ones((*w.shape[:2],1))],axis=2))
def depth(x,y):
 v0=np.einsum('i,kij->kj',[x,y,1],inv)
 return max((v0*w[:,:,2]).sum(1)[v0.min(1)>-1e-6])
V=[bytearray(d[a[16]:a[16]+a[1]*a[15]]) for a in P]+[bytearray()]
T=[tri(i).tolist() for i in range(26)]+[[]]
def point(i,x,y,dz,tilt=0):
 z=depth(x,y)+dz
 n=unit(np.array([x*.085,tilt-.005,1]))
 j=len(V[i])//Q[i,15]
 row=struct.pack('<6f',x,y,z,*n)
 if i==26:
  tangent=unit(np.array([n[2],0,-n[0]]))
  row+=struct.pack('<4f',*tangent,1.)
  uv=[2.5+x/.48,(2.104-y)/.12,.012+x*.006,.012-(y-2.05)*.02]
 elif i==13:uv=[-41-2.8*x,.64-2.8*(y-2.05)]
 else:uv=[-32.5+.05*x,.23-.05*(y-2.05)]
 row+=bytes([128,128,128,255])+struct.pack('<%df'%len(uv),*uv)
 V[i]+=row;return j
def xyz(i,j):return np.array(struct.unpack_from('<3f',V[i],int(j*Q[i,15])))
def face(i,a,b,c):
 p,q,r=[xyz(i,k) for k in [a,b,c]]
 z=np.cross(q-p,r-p)[2];assert abs(z)>1e-12
 T[i].append([a,b,c] if z<0 else [a,c,b])
def strip(i,A,B,loop=True):
 for j in range(0 if loop else 1,len(A)):
  face(i,A[j-1],A[j],B[j]);face(i,A[j-1],B[j],B[j-1])
def bounds(x):return 1.99+1.84*x*x+.004,2.094
def ring(width,pad,dz,tilt):
 xx=np.linspace(-width,width,57)
 def end(x):
  low,high=bounds(x)
  return [point(7,x,low+pad+t*(high-low-2*pad),dz,(2*t-1)*tilt) for t in np.linspace(0,1,9)[1:-1]]
 return [point(7,x,bounds(x)[0]+pad,dz,-tilt) for x in xx]+end(width)+[point(7,x,bounds(x)[1]-pad,dz,tilt) for x in xx[::-1]]+end(-width)[::-1]
prev=ring(.224,0,-.00055,.65)
for params in [(.223,.0009,.0039,.65),(.221,.002,.0045,0),(.213,.006,.0045,0),(.212,.0065,.0013,-.55)]:
 cur=ring(*params);first=len(T[7]);strip(7,prev,cur);prev=cur

for i in (26,13):
 width,pad=(.212,.0065) if i==26 else (.213,.006)
 prev=None
 for t in np.linspace(0,1,9):
  row=[]
  for x in np.linspace(-width,width,57):
   low,high=bounds(x)
   y=low+pad+t*(high-low-2*pad)
   bulge=(1-(x/width)**2)*4*t*(1-t)
   dz=.0013 if i==26 else .0045+.0016*bulge
   row.append(point(i,x,y,dz,(t-.5)*.14 if i==13 else 0))
  if prev:strip(i,prev,row,False)
  prev=row
vp=bytearray();ip=bytearray()
for i,a in enumerate(Q):
 off=int(a[16])
 for j in range(16,24):
  if a[j]>=0:a[j]+=len(hdr)+len(vp)-off
 a[1]=len(V[i])//a[15];a[0]=len(T[i])*3;a[24]=len(ip)
 assert a[1]<65536 and len(V[i])==a[1]*a[15]
 if i in (7,13,26):
  pt=np.ndarray((a[1],3),'f4',V[i],0,(a[15],4))
  box=a[5:15].view('f4');box[4:7]=pt.min(0);box[7:]=pt.max(0)
  box[:3]=(box[4:7]+box[7:])*.5
  box[3]=np.linalg.norm(pt-box[:3],axis=1).max()+1e-5
 vp+=V[i];ip+=np.asarray(T[i],'<u2').tobytes();ip+=bytes(-len(ip)%4)
H[25]=len(vp);H[26]=len(hdr)+len(vp);H[27]=len(ip)
Q[:,24]+=H[26]
blob=hdr+vp+ip
write(rel,blob)
print(len(blob),sum(Q[:,1]),sum(Q[:,0])//3)




