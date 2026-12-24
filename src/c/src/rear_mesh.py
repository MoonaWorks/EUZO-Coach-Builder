from rear import *
import collections
def group(i,j):return next(a for a in groups(i) if a[0]==j)
def raw(i):
 a=P[i];return [bytes(d[j:j+a[15]]) for j in range(a[16],a[16]+a[15]*a[1],a[15])]
R={i:raw(i) for i in [6,18]}
cache={i:{b:j for j,b in enumerate(R[i])} for i in R}
T={i:tri(i).tolist() for i in range(len(P))}
def drop(i,sel):
 s=set(sel);T[i]=[t for j,t in enumerate(T[i]) if j not in s]
w=arr(0)[tri(0)]
drop(0,np.where((w[:,:,2].min(1)>6.35)&(w[:,:,1].min(1)>2.1)&(w[:,:,1].max(1)<2.22))[0])
a=group(7,1689)
drop(7,list(range(526,806))+list(a[arr(7)[tri(7)[a],1].max(1)>1.95]))
drop(11,list(range(1209,1213))+list(range(1652,1682)))
a=np.concatenate([group(18,j) for j in (119,212,312,2519)])
drop(18,a)
x=arr(18)
top=[338,340,343,346,349,351,353,356,358,359,361,363,366,370,375,380,384,389,393,396,399,400,402,404,407,409,412,414,416]
bot=[1190,1192,1202,1205,1212,1218,1219,1245,1247,1250,1263,1260,1261,1264,1266,1271,1274,1289,1288]
def unit(n):return n/np.linalg.norm(n)
def glass(j):
 b=R[18][j]
 return np.r_[np.frombuffer(b,'f4',6),np.frombuffer(b,'f4',2,28),list(b[24:28])].astype(float)
def bottom(j):
 X,Y,Z=arr(7)[j].astype(float)
 return np.r_[X,Y,Z,unit(np.array([.055*X,-.008,1.])),.41622-.088435*X,.317065-.088435*Y,0.,0.,0.,255.]
def uv(p):
 X,Y,Z=p
 W=np.interp(Y,[1.91,2.137,2.545,2.847,2.951,3.16,3.37],[.05287,.05256,.05282,.05338,.05391,.05602,.0591])
 U=.903678+X*W
 V=.800595-.106055*(Y-1.910775)+.000232*X
 return [69.38221-(U-.903678)*76.57,-6.66242+(V-.800595)*37.663,U,V,.904357+(U-.903678)*.99821,.900255+(V-.800595)*.4991]
def index(i,vv):
 p=vv[:3];n=unit(vv[3:6])
 if i==18:b=struct.pack('<6f4B2f',*p,*n,*np.rint(vv[8:]).astype(int),*vv[6:8])
 else:
  tang=unit(np.array([-n[2],0,n[0]]))
  b=struct.pack('<10f4B6f',*p,*n,*tang,-1,128,128,128,255,*uv(p))
 if b not in cache[i]:cache[i][b]=len(R[i]);R[i].append(b)
 return cache[i][b]
start={i:len(T[i]) for i in R}
def emit(i,poly):
 for j in range(1,len(poly)-1):
  face=[poly[0],poly[j],poly[j+1]]
  xyz=np.array([p[:3] for p in face],dtype='f4').astype(float)
  cross=np.cross(xyz[1]-xyz[0],xyz[2]-xyz[0])
  if np.linalg.norm(cross)<1e-12:continue
  T[i].append([index(i,p) for p in face])
def split(poly,fn):
 l=[];r=[]
 for a,b in zip(poly,poly[1:]+poly[:1]):
  A=fn(a);B=fn(b)
  if A<=0:l.append(a)
  if A>=0:r.append(a)
  if A*B<0:
   c=(a*B-b*A)/(B-A)
   l.append(c);r.append(c)
 return l,r
grid=np.arange(-22,23)*.04
def cut(poly):
 for v0 in poly:
  if abs(v0[0])<1e-5 and v0[1]<2.23:v0[0]=0.
 X=[v[0] for v in poly]
 lo,hi=min(X),max(X)
 def F(v):return v[1]-1.99-1.84*v[0]**2
 if min(map(F,poly))>.00075:emit(18,poly);return
 if max(v[1] for v in poly)<1.99+1.84*np.clip(0,lo,hi)**2:emit(6,poly);return
 def part(q):
  if len(q)<3:return
  z=np.mean([v[0] for v in q]);l=np.floor(z/.04)*.04
  b,g=split(q,lambda v:v[1]-1.99-1.84*((2*l+.04)*v[0]-l*(l+.04)))
  emit(6,b);emit(18,g)
 for e in grid[(grid>lo)&(grid<hi)]:
  q,poly=split(poly,lambda v:v[0]-e);part(q)
 part(poly)
for j in a:
 face=tri(18)[j]
 if max(x[face,1])<2.30:continue
 cut([glass(k) for k in face])
A=[glass(j) for j in top];B=[bottom(j) for j in bot]
while len(A)>1 or len(B)>1:
 if len(B)==1 or (len(A)>1 and abs(A[1][0]-B[0][0])<abs(B[1][0]-A[0][0])):
  face=[A[0],A[1],B[0]];A.pop(0)
 else:face=[A[0],B[1],B[0]];B.pop(0)
 if np.cross(face[1][:3]-face[0][:3],face[2][:3]-face[0][:3])[2]>0:face.reverse()
 cut(face)
def coords(i):
 return np.ndarray((len(R[i]),3),'f4',b''.join(R[i]),0,(P[i,15],4))
def edges(i):
 pts=coords(i)[T[i][start[i]:]]
 E=collections.Counter(tuple(sorted((tuple(b),tuple(c)))) for face in pts for b,c in zip(face,np.roll(face,1,axis=0)))
 return {e for e,n in E.items() if n==1}
e=edges(6)&edges(18)
print('seam',len(e),len(set(sum(list(e),()))),len(T[6]),len(T[18]))
deg=collections.Counter(sum(list(e),()))
print('ends',[tuple(np.round(k,5)) for k,n in deg.items() if n!=2][:14])
T[0].extend([[192,193,195],[202,203,208]])
for sign,j,k in [(1,1197,1190),(-1,1291,1288)]:
 for w in T[6][start[6]:]:
  xyz=coords(6)[w]
  if min(sign*xyz[:,0])>1.009 and max(xyz[:,1])>2.15 and min(xyz[:,1])<2:
   b=w[np.argmin(xyz[:,1])];t=w[np.argmax(xyz[:,1])];c=next(i for i in w if i not in (b,t))
   mid=index(6,bottom(j))
   w[:]=[b,c,mid][::sign]
   T[6].append([mid,c,t][::sign]);break
# Match split points on shared edges, including UV islands
def fix(i):
 E=edges(i)-e
 verts=np.array(list(set(sum(list(E),()))),float)
 pos=coords(i).astype(float)
 finished=[]
 for face in T[i][start[i]:]:
  ring=[]
  for j,k in zip(face,face[1:]+face[:1]):
   ring.append(j)
   p,q=pos[j],pos[k]
   if tuple(sorted((tuple(p),tuple(q)))) not in E:continue
   direction=q-p
   fac=(verts-p)@direction/(direction@direction)
   ids=np.where((fac>1e-5)&(fac<.99999)&(np.linalg.norm(verts-p-fac[:,None]*direction,axis=1)<6e-7))[0]
   for l in ids[np.argsort(fac[ids])]:
    def vv(m):
     if i==18:return glass(m)
     return np.r_[np.frombuffer(R[i][m],'f4',6),np.zeros(6)]
    z=vv(j)*(1-fac[l])+vv(k)*fac[l];z[:3]=verts[l]
    ring.append(index(i,z))
  if len(ring)==3:finished.append(face);continue
  center=index(i,np.mean([vv(m) for m in face],0))
  finished.extend([[b,c,center] for b,c in zip(ring,ring[1:]+ring[:1])])
 T[i][start[i]:]=finished
for i in [6,18]:fix(i)
assert e==edges(6)&edges(18)

