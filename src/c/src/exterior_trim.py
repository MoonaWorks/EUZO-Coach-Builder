from build_rear_lights import *
from collections import Counter
out=Path('work/exterior_trim');out.mkdir()
def put(k,data):
 path=out/k;path.parent.mkdir(exist_ok=True,parents=True);path.write_bytes(data)
lamp='vehicle/bus/fusoace25/cabin/upper_tail'
mat=lamp+'.mat'
src=(u.parents[2]/'automat/17/1724ff687736a896.mat').read_bytes()
mask=b'/vehicle/bus/man_lions_24/lights_mask.tobj'
assert src.count(mask)==1
put(mat,src.replace(mask,('/'+lamp+'.tobj').encode()))
tex=('/'+lamp+'.dds').encode()
put(lamp+'.tobj',(u/'lights_mask.tobj').read_bytes()[:40]+struct.pack('<Q',len(tex))+tex)
ddsdata=bytearray((u/'lights_mask.dds').read_bytes()[:148])
struct.pack_into('<2I',ddsdata,12,32,32);struct.pack_into('<I',ddsdata,28,6)
for n in [32,16,8,4,2,1]:
 ddsdata.extend((bytes([192,191])+bytes(14))*max(1,(n//4)**2))
put(lamp+'.dds',ddsdata)
md=f.with_suffix('.pmd').read_bytes()
hdr=bytearray(md[:108]);refs=list(struct.unpack_from('<25I',md,108))
assert refs[0]==208 and md[refs[12]:].split(b'\0')[0]==b'/automat/17/1724ff687736a896.mat'
extra=('/'+mat).encode()+b'\0'
struct.pack_into('<i',hdr,4,26);struct.pack_into('<i',hdr,32,len(md)-208+len(extra));struct.pack_into('<i',hdr,60,212)
newmd=hdr+struct.pack('<26I',*[k+4 for k in refs+[len(md)]])+md[208:]+extra
put(f.with_suffix('.pmd').relative_to(root),newmd)
header=bytearray(d[:h[22]]+d[h[21]+1200:h[21]+1300]+d[h[22]:h[24]])
H=np.frombuffer(header,'i4',28);H[1]+=1;H[22]+=100;H[24]+=100
Q=np.frombuffer(header,'i4',26*25,H[21]).reshape(-1,25)
Q[25,4]=25
struct.pack_into('<i',header,h[19]+8,26)
header[H[22]+64:H[22]+91]=b'flare.vehicle.rearl_noflr\0\0'
for j in [21,22]:struct.pack_into('<i',header,h[20]+44*j+40,-1)
def unit(a):return a/np.linalg.norm(a)
def raw(i):
 a=P[i];return [bytes(d[j:j+a[15]]) for j in range(a[16],a[16]+a[1]*a[15],a[15])]
R=[raw(i) for i in range(25)]+[[]]
T=[tri(i).tolist() for i in range(25)]+[[]]
def select(i):
 x=arr(i)
 return (x[:,2]>6.18)&(x[:,1]>3.05)&(x[:,1]<3.32)&(abs(x[:,0])>.84)&(abs(x[:,0])<.97)
for i in (12,13):
 sel=select(i)[tri(i)].sum(1);assert set(sel)=={0,3}
 T[i]=tri(i)[sel==0].tolist()
original=[len(t) for t in T]
def point(i,p,n,uv,color):
 t=unit(np.array([-n[2],0,n[0]]))
 b=struct.pack('<6f',*p,*n)
 if i in [6,25]:b+=struct.pack('<4f',*t,-1)
 b+=bytes([color]*3+[255])+struct.pack('<%df'%len(uv),*uv)
 assert len(b)==Q[i,15]
 R[i].append(b);return len(R[i])-1
def xyz(i,j):return np.array(struct.unpack_from('<3f',R[i][j]))
def face(i,a,b,c):
 p,q,r=[xyz(i,k) for k in [a,b,c]]
 z=np.cross(q-p,r-p)[2]
 assert abs(z)>1e-12
 T[i].append([a,b,c] if z<0 else [a,c,b])
def strip(i,A,B):
 for j in range(len(A)):
  face(i,A[j-1],A[j],B[j]);face(i,A[j-1],B[j],B[j-1])
def bridge(A,B):
 def key(j):
  x,y,_=xyz(6,j);return np.arctan2((y-cy)/.086,(x-cx)/.032)
 A=sorted(A,key=key);B=sorted(B,key=key)
 def cost(j,k):return np.linalg.norm(xyz(6,j)-xyz(6,k))
 start=min(range(len(B)),key=lambda j:cost(A[0],B[j]))
 B=B[start:]+B[:start]
 A=A+[A[0]];B=B+[B[0]]
 dp={(0,0):(0,[])}
 for j in range(len(A)):
  for k in range(len(B)):
   if (j,k) not in dp:continue
   v0,fs=dp[j,k]
   for l,m in [(j+1,k),(j,k+1)]:
    if l>=len(A) or m>=len(B):continue
    t=(A[j],A[l],B[k]) if l!=j else (A[j],B[m],B[k])
    p,q,r=[xyz(6,z) for z in t]
    if np.cross(q-p,r-p)[2]<=1e-10:continue
    v1=v0+cost(A[l],B[m])
    if (l,m) not in dp or dp[l,m][0]>v1:dp[l,m]=(v1,fs+[t])
 for t in dp[len(A)-1,len(B)-1][1]:face(6,*t)
for side in [1,-1]:
 cx=.9145*side-.000002;cy=3.209
 def Z(x,y):
  a=(x-cx)*side;b=y-cy
  return 6.284815-.13334*a-.30686*b+.22219*a*a-.35026*b*b+.01034*a*b
 def normal(x,y):return unit(np.array([side*(.13334-.44438*(x-cx)*side),.30686+.70052*(y-cy),1.]))
 j=19 if side==1 else 20
 struct.pack_into('<3f',header,h[20]+44*j+8,cx,cy,Z(cx,cy)+.012)
 outer=[]
 glass=arr(13)[select(13)&(arr(13)[:,0]*side>0)]
 for p in glass:
  k,=np.flatnonzero((arr(6)==p).all(1));outer.append(k)
 def ring(i,a,b,r,depth,tilt=0,color=128):
  result=[]
  for sx,sy,angle in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
   for th in np.linspace(angle,angle+90,7)*np.pi/180:
    dx,dy=np.cos(th),np.sin(th)
    x=cx+sx*(a-r)+dx*r;y=cy+sy*(b-r)+dy*r
    z=Z(x,y)+depth
    n=unit(normal(x,y)+np.array([dx,dy,0])*tilt)
    if i==6:
     W=np.interp(y,[2.951,3.16,3.37],[.05391,.05602,.0591])
     U=.903678+x*W;V=.800595-.106055*(y-1.910775)+.000232*x
     uv=[69.38221-(U-.903678)*76.57,-6.66242+(V-.800595)*37.663,U,V,.904357+(U-.903678)*.99821,.900255+(V-.800595)*.4991]
    if i==7:uv=[-32.5+.05*x,.23-.05*(y-cy)]
    if i==25:uv=[(3 if side==1 else 2)+(936-125*(x-cx))/1024,(824-170*(y-cy))/1024,.012-(x-cx)*.04,.012-(y-cy)*.04]
    if i==13:uv=[-41-2.8*(x-cx),.64-2.8*(y-cy)]
    result.append(point(i,[x,y,z],n,uv,color))
  return result
 rim=(.032,.086,.014,0)
 bridge(outer,ring(6,*rim))
 seal=ring(7,*rim)
 for spec in [(.031,.085,.013,.003,.95),(.028,.082,.011,.004,.1),(.027,.081,.010,.003,-.3),(.0265,.0805,.0095,.001,-.95)]:
  inner=ring(7,*spec);strip(7,seal,inner);seal=inner
 for i,specs in [(25,[(.0265,.0805,.0095,.001,.85,74),(.025,.079,.009,.006,.54,98),(.020,.074,.007,.009,.18,118),(.012,.066,.004,.010,.08,126)]),(13,[(.027,.081,.010,.003,.9),(.0265,.0805,.0098,.007,.75),(.021,.075,.008,.011,.26),(.013,.067,.004,.013,.10)])]:
  prev=None
  for spec in specs:
   cur=ring(i,*spec)
   if prev:strip(i,prev,cur)
   prev=cur
  z=Z(cx,cy)+(.014 if i==13 else .011)
  uv=[-41,.64] if i==13 else [(3 if side==1 else 2)+936/1024,824/1024,.012,.012]
  center=point(i,[cx,cy,z],normal(cx,cy),uv,128)
  for k in range(len(cur)):face(i,cur[k-1],cur[k],center)
print([len(T[i])-original[i] for i in (6,7,13,25)])
V=bytearray();I=bytearray()
for i,a in enumerate(Q):
 t=np.asarray(T[i],int)
 keep,inv=np.unique(t,return_inverse=True)
 assert len(keep)<65536
 b=b''.join(R[i][k] for k in keep)
 src0=int(a[16])
 for j in range(16,24):
  if a[j]>=0:a[j]+=H[24]+len(V)-src0
 a[0]=t.size;a[1]=len(keep);a[24]=len(I)
 V.extend(b);I.extend(inv.astype('<u2').tobytes());I.extend(bytes(-len(I)%4))
 if i in (6,7,12,13,25):
  pt=np.ndarray((len(keep),3),'f4',b,0,(a[15],4))
  box=a[5:15].view('f4');box[4:7]=pt.min(0);box[7:]=pt.max(0)
  box[:3]=(box[4:7]+box[7:])*.5
  box[3]=np.linalg.norm(pt-box[:3],axis=1).max()+1e-5
H[25]=len(V);H[26]=H[24]+len(V);H[27]=len(I)
Q[:,24]+=H[26]
blob=header+V+I
for i,a in enumerate(Q):
 t=np.frombuffer(blob,'u2',a[0],a[24]).reshape(-1,3)
 assert t.max()<a[1]
 if i<25:
  src=np.ndarray((P[i,1],P[i,15]),'u1',d,P[i,16])
  dst=np.ndarray((a[1],a[15]),'u1',blob,a[16])
  old=tri(i)
  if i in (12,13):old=old[~select(i)[old].any(1)]
  assert np.array_equal(src[old],dst[t[:len(old)]])
 if i in (6,7,13,25):
  xyzs=np.ndarray((a[1],3),'f4',blob,a[16],(a[15],4))
  p=xyzs[t[original[i]:]].astype(float)
  if i==6:
   for layer in range(3):
    uv=np.ndarray((a[1],2),'f4',blob,a[18]+8*layer,(a[15],4))[t[original[i]:]].astype(float)
    J=np.linalg.solve(p[:,1:,:2]-p[:,:1,:2],uv[:,1:]-uv[:,:1])
    print('uv',layer,np.linalg.det(J).min(),np.linalg.det(J).max())
for j in range(h[5]):
 off=h[20]+44*j
 if j not in (19,20,21,22):
  assert d[off:off+44]==blob[off:off+44]
  hook=struct.unpack_from('<i',d,off+40)[0]
  if hook>=0:assert d[h[22]+hook:].split(b'\0')[0]==blob[H[22]+hook:].split(b'\0')[0]
for j in range(19,23):
 hook=struct.unpack_from('<i',blob,h[20]+44*j+40)[0]
 print(j,hook,blob[H[22]+hook:].split(b'\0')[0] if hook>=0 else '-')
put(f.relative_to(root),blob)
print(sum(Q[:,0])//3,sum(Q[:,1]))




