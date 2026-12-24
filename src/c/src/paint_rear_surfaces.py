from panel import *
from collections import Counter
x=arr(0).astype(float);t=tri(0);w=x[t]
rows=arr(0,18,6).astype(float)
colors=np.ndarray((709,4),'u1',d,276,(68,1))
pts=list(x);uv=list(rows);raw=bytearray(d[236:h[26]])
faces=[];removed=[]
def add(a,b,c):
 p,q,r=[pts[k] for k in [a,b,c]]
 z=np.cross(q-p,r-p)[2]
 assert abs(z)>1e-10
 faces.append([a,b,c] if z>0 else [a,c,b])
def stitch(A,B):
 i=j=0
 while i+1<len(A) or j+1<len(B):
  if j+1==len(B) or (i+1<len(A) and abs(pts[A[i+1]][0]-pts[B[j]][0])<abs(pts[A[i]][0]-pts[B[j+1]][0])):
   add(A[i],B[j],A[i+1]);i+=1
  else:add(A[i],B[j],B[j+1]);j+=1
def unit(a):return a/np.linalg.norm(a)
for mid,half in [(.133,.708),(-.205,.654)]:
 ix=np.where((w[:,:,1].min(1)<mid)&(w[:,:,1].max(1)>mid)&(abs(w[:,:,0]).min(1)<.81))[0]
 assert len(ix)==18
 removed.extend(ix)
 src=t[ix];ids=np.unique(src)
 A,B=[sorted(ids[sel],key=lambda k:x[k,0]) for sel in (x[ids,1]<mid,x[ids,1]>mid)]
 inv=np.linalg.inv(np.concatenate([w[ix,:,:2],np.ones((len(ix),3,1))],axis=2))
 def sample(xx,yy):
  weights=np.einsum('i,kij->kj',[xx,yy,1],inv);j=weights.min(1).argmax()
  assert min(weights[j])>-1e-6
  return weights[j],src[j]
 def offset(xx,yy):
  a=abs(xx)/half
  b=np.clip((1-a)/.16,0,1);fade=b*b*(3-2*b)
  dy=.001+(yy-mid-.003*a**4-.001)/1.28
  scale=1. if mid>0 else .94
  return scale*fade*(.0138*np.exp(-((dy-.001)/(.010 if dy<.001 else .0055))**2)+.0021*np.exp(-((dy+.010)/.022)**2))
 xxlist=np.unique(np.r_[np.linspace(-half,half,39),-.793,.793])
 allrows=[]
 for dy in [-.091,-.070,-.056,-.046,-.038,-.032,-.027,-.022,-.018,-.014,-.011,-.009,-.007,-.005,-.003,-.001,.001,.003,.005,.008,.012,.016,.022,.032,.055,.082]:
  line=[]
  for xx in xxlist:
   yy=mid+dy+.003*(xx/half)**4
   wt,js=sample(xx,yy)
   pos=np.array([xx,yy,wt@x[js,2]+offset(xx,yy)])
   nor=wt@arr(0,17)[js];tan=wt@arr(0,21,4)[js]
   for j,(ax,ay) in enumerate([(1e-5,0),(0,1e-5)]):
    nor[j]+=(offset(xx+ax,yy+ay)-offset(xx-ax,yy-ay))/2e-5
   nor=unit(nor);tang=unit(tan[:3]-nor*(nor@tan[:3]))
   line.append(len(pts));pts.append(pos);uv.append(wt@rows[js])
   raw+=struct.pack('<10f4B6f',*pos,*nor,*tang,1,*np.rint(wt@colors[js]).astype(int),*uv[-1])
  allrows.append(line)
 stitch(A,allrows[0]);stitch(allrows[-1],B)
 for l,r in zip(allrows,allrows[1:]):stitch(l,r)
 for end in [0,-1]:
  line=[l[end] for l in allrows];m=14
  for j in range(len(line)-1):add(A[end] if j<m else B[end],line[j],line[j+1])
  add(A[end],B[end],line[m])
def edges(ts):
 counts=Counter(tuple(sorted((int(a),int(b)))) for face in ts for a,b in zip(face,np.roll(face,1)))
 assert max(counts.values())==2
 return {e for e,n in counts.items() if n==1}
assert edges(t[removed])==edges(faces)
pts=np.array(pts,'f4');uv=np.array(uv,'f4')
def check(ts):
 pp=pts[ts].astype(float);p1=pp[:,1:,:2]-pp[:,:1,:2]
 assert min(np.linalg.det(p1))>0
 for j in [0,2,4]:
  b=uv[ts][:,:,j:j+2].astype(float)
  J=np.linalg.solve(p1,b[:,1:]-b[:,:1])
  print(j,np.percentile(np.linalg.det(J),[0,50,100]))
check(t[removed]);check(np.array(faces))
plate=(w[:,:,1].min(1)<-.32)&(abs(w[:,:,0]).max(1)<.51)
plate[np.any(np.isin(t,[187,188]),axis=1)]=False
removed.extend(np.where(plate)[0])
for left,right,lb,rb in [(108,165,179,170),(179,170,180,172),(180,172,178,173),(178,173,186,189)]:
 add(left,lb,right);add(right,lb,rb)
sel=(w[:,:,1].max(1)>.395)&(abs(w[:,:,0]).max(1)<.81)
removed.extend(np.where(sel)[0])
low=[233,220,217,215,216,214,212,211]
pts=list(pts);uv=list(uv);top=[234]
for k in low[1:-1]:
 xx=x[k,0];zz=.0075+.01106*(xx/.755)**2
 pos=[xx,.49307,zz];nor=unit(np.array([.038*xx,-.004,-1.]));tang=unit(np.array([-1.,0,-.038*xx]))
 top.append(len(pts));pts.append(np.array(pos));uv.append(rows[k]+(rows[519]-rows[211])*[0,1,0,1,0,1])
 raw+=struct.pack('<10f4B6f',*pos,*nor,*tang,1,125,125,125,255,*uv[-1])
top.append(519)
stitch(low,top)
rim=[236]
for k in top[1:-1]:
 xx=pts[k][0];pos=[xx,.4976,pts[k][2]+.00422]
 nor=unit(np.array([.016*xx,.91,-.42]));tang=unit(np.array([-1.,0,-.038*xx]))
 rim.append(len(pts));pts.append(np.array(pos));uv.append(uv[k]+(rows[520]-rows[519])*[0,1,0,1,0,1])
 raw+=struct.pack('<10f4B6f',*pos,*nor,*tang,1,125,125,125,255,*uv[-1])
rim.append(520)
stitch(top,rim)
lip=[674]
for k in rim[1:-1]:
 xx=pts[k][0];pos=[xx,.49783,pts[k][2]+.00369]
 lip.append(len(pts));pts.append(np.array(pos));uv.append(uv[k]+(rows[682]-rows[520])*[0,1,0,1,0,1])
 raw+=struct.pack('<10f4B6f',*pos,0,1,0,-1,0,0,1,125,125,125,255,*uv[-1])
lip.append(682)
stitch(rim,lip)
back=[676,677,704,701,692,685]
faces.extend([[674,676,673],[682,684,685]])
i=j=0
while i<7 or j<5:
 if j==5 or (i<7 and abs(pts[lip[i+1]][0]-pts[back[j]][0])<abs(pts[lip[i]][0]-pts[back[j+1]][0])):
  faces.append([lip[i],lip[i+1],back[j]]);i+=1
 else:
  faces.append([lip[i],back[j+1],back[j]]);j+=1

pts=np.array(pts);uv=np.array(uv);rest=np.delete(t,removed,axis=0)
assert set(np.intersect1d(t[plate],rest))=={108,165,170,172,173,178,179,180,186,189}

newt=np.vstack([rest,faces]).astype('<u2')
used,remap=np.unique(newt,return_inverse=True)
raw=bytearray(b''.join(raw[j*68:j*68+68] for j in used.astype(int)))
newt=remap.reshape(-1,3).astype('<u2')
pts=pts[used];uv=uv[used]
ind=newt.tobytes()+bytes(-newt.nbytes%4)
hdr=bytearray(d[:236]);H=np.frombuffer(hdr,'i4',28);Q=np.frombuffer(hdr,'i4',25,136)
H[25]=len(raw);H[26]=Q[24]=236+len(raw);H[27]=len(ind)
Q[0]=newt.size;Q[1]=len(pts)
blob=hdr+raw+ind
assert all(raw[i*68:i*68+68]==d[236+int(j)*68:304+int(j)*68] for i,j in enumerate(used) if j<709)
print(pts.min(0),pts.max(0),len(pts),len(newt))
for off in [32,156]:
 b=np.frombuffer(hdr,'f4',10,off);b[4:7]=pts.min(0);b[7:]=pts.max(0);b[3]=max(b[3],np.linalg.norm(pts-b[:3],axis=1).max()+1e-6)
blob=hdr+raw+ind



import hashlib

out=Path('work/paint5')
def put(k,b):
 q=out/k;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
rel=Path('vehicle/bus/fusoace25/accessory/r_panel/standard.pmg')
out.mkdir()
put(rel,blob)
md=f.with_suffix('.pmd').read_bytes()
m=(f.parents[5]/md[125:156].decode()).read_bytes()
assert b'eut2.truckpaint' in m
hashid=hashlib.sha256(b'fusoace25.r_panel'+m).hexdigest()[:16]
mat='automat/'+hashid[:2]+'/'+hashid+'.mat'
put(mat,m)
newmd=bytearray(md[:72]+md[80:116]+struct.pack('<I',112)+('/'+mat).encode()+bytes(1))
struct.pack_into('<I',newmd,8,1)
struct.pack_into('<8I',newmd,32,33,64,72,80,104,88,108,112)
put(rel.with_suffix('.pmd'),newmd)
prefix='def/vehicle/bus/fusoace25/accessory/r_panel/'
for k in ['def/vehicle/bus/fusoace25/data.sii','def/vehicle/bus_desktop/fusoace25.sii','def/vehicle/bus_dealer/man/fusoace25_121h4_440.sii']:
 b=(root/k).read_bytes()
 assert b.count(b'/r_panel/standard_glossy.sii')==1
 put(k,b.replace(b'/r_panel/standard_glossy.sii',b'/r_panel/standard_paint.sii'))
assert b'look: default' in (root/(prefix+'standard_paint.sii')).read_bytes()
print(mat)

base='vehicle/bus/fusoace25/accessory/r_panel/'

for name in ['standard_paint']:
 k='def/vehicle/bus/fusoace25/accessory/r_panel/'+name+'.sii'
 b=(root/k).read_bytes()
 a=b'/vehicle/bus/man_lions_24/accessory/r_panel/standard.pmd'
 assert b.count(a)==1
 put(k,b.replace(a,('/'+base+'standard.pmd').encode()))

put(prefix+'standard_glossy.sii',b'SiiNunit\r\n{\r\n}\r\n')
