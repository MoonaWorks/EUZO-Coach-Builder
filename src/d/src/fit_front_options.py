from stage import *
import hashlib
dst=out
c=edit('cab');d=edit('doors');r=edit('r_light');b=edit('r_bumper');h=edit('f_light')
src=root;hi='vehicle/bus/fusoace25/cabin/high_stop'
def saveimg(rel,im):
 b=bytearray((src/(str(hi)+'_mask.dds')).read_bytes()[:148])
 H,W=im.shape[:2];struct.pack_into('<III',b,12,H,W,W*H)
 levels=max(H,W).bit_length();struct.pack_into('<I',b,28,levels)
 for j in range(levels):
  h,w=im.shape[:2];a=np.pad(im,((0,max(0,4-h)),(0,max(0,4-w)),(0,0)),mode='edge').reshape(-1,4,max(w//4,1),4,4).transpose(0,2,1,3,4).reshape(-1,16,4)
  a=np.clip(a,0,255);v0=a[:,:,:3].max(1);v1=a[:,:,:3].min(1)
  def col(x):return np.rint(x*[31/255,63/255,31/255]).astype(int)@[2048,32,1]
  scale=(v0-v1);mix=((a[:,:,:3]-v1[:,None])*scale[:,None]).sum(2)/np.maximum(1,(scale**2).sum(1)[:,None])
  bits=np.array([1,3,2,0])[np.rint(mix*3).astype(int)]@(1<<np.arange(0,32,2,dtype='i8'))
  b+=b''.join(struct.pack('<BB6xHHI',int(alpha),0,int(x),int(y),int(z)) for alpha,x,y,z in zip(a[:,:,3].mean(1),col(v0),col(v1),bits))
  if h>1:im=(im[::2]+im[1::2])/2
  if w>1:im=(im[:,::2]+im[:,1::2])/2
 put(rel+'.dds',b)
 if True:
  target=('/'+rel+'.dds').encode();put(rel+'.tobj',(src/(str(hi)+'_mask.tobj')).read_bytes()[:40]+struct.pack('<Q',len(target))+target)
prefix='vehicle/bus/fusoace25/cabin/ace12_'
def mat(name,txt):
 q=prefix+name+'.mat';put(q,txt.encode());return '/'+q
def lampmat(name,base,mask):
 txt=h.mat(0)
 for old,img,suffix in [('face_base',base,'_base'),('face_mask',mask,'_mask')]:
  target=prefix+name+suffix
  saveimg(target,img)
  txt=txt.replace((rel.parent/old).as_posix(),target)
 return mat(name,txt)
def rgba(*vals):return np.stack(np.broadcast_arrays(*vals),axis=-1).astype(float)
y,x=np.mgrid[:256,:128];x=(x+.5)/64-1;y=(y+.5)/128-1
# Tail channel only. Red reflector and vertical optical core under existing clear shell.
core=np.exp(-((x/.25)**2+(y/.81)**8));glow=np.exp(-((x/.66)**2+(y/.94)**8))
rib=(.5+.5*np.cos(x*26))**3
led=np.exp(-((x/.32)**2+((y+.66)% .33-.165)**2/.007))
red=94+69*glow+26*core+25*rib+32*led
c.refs[25]=[lampmat('tail',rgba(red,6+10*glow+19*led,12+8*rib+14*led,150+46*rib),rgba(0,0,0,9+84*glow+66*core+69*led+16*rib*glow))]
for j,(X,Y,Z) in enumerate(c.x(25)):
 s=np.sign(X);u0=(abs(X)-.9145)/.053;v0=(Y-3.209)/.162
 raw=bytearray(c.rows[25][j]);struct.pack_into('<2f',raw,44,2+int(s>0)+.5+.89*u0,.5-.91*v0)
 struct.pack_into('<f',raw,8,Z-.004*max(0,1-4*u0*u0)*max(0,1-4*v0*v0))
 c.rows[25][j]=raw
# Amber reflector texture: centre bulb, scalloped walls, lower intensity at perimeter.
y,x=np.mgrid[:256,:256];x=(x+.5)/128-1;y=(y+.5)/128-1
rad=np.sqrt(x*x+y*y);bulb=np.exp(-rad**2/.065);bowl=np.exp(-(rad/.79)**4)
facet=(.5+.5*np.cos(42*x+5*y*y))*(.5+.5*np.cos(38*y+5*x*x))
rim=np.exp(-((rad-.57)/.095)**2)
energy=15+96*bowl+95*bulb+40*facet*bowl+32*rim
amber=lampmat('amber',rgba(63+84*bowl+93*bulb+51*facet+29*rim,28+38*bowl+42*bulb+35*facet,9+13*bowl+19*facet,130+60*facet),rgba(energy,0,0,0))
def reuv(a,i,k,U,V,shift=0):
 raw=bytearray(a.rows[i][k]);struct.pack_into('<2f',raw,a.p[i,18]-a.p[i,16],U,V)
 if shift:struct.pack_into('<f',raw,8,a.x(i)[k,2]+shift)
 a.rows[i][k]=raw
def turn(m):
 i,=[i for i,p in enumerate(m.p) if p[0]==458*3 and p[3]==2 and abs(m.x(i)[:,2].mean()+4.694)<.02]
 return i
assert turn(c)==27 and turn(d)==15
indicator=np.isin(h.x(0,18,2)[:,0],[.4375,1.4375])
assert indicator.sum()==3712 and h.h[2]==3
assert sum(row[24]==43 for k,row in enumerate(h.rows[0]) if indicator[k])==3200
assert not np.ptp(indicator[h.t(0)].astype(int),axis=1).any()
for a,i in [(c,turn(c)),(d,turn(d))]:
 a.refs[i]=[amber]
 for k,(X,Y,Z) in enumerate(a.x(i)):
  reuv(a,i,k,int(X>0)+.5+(Z+4.694)*6.45,.5-(Y-.589)*14.5)
# Separate existing rear turn faces from shared tail atlas. Reverse lights untouched.
def separate(a,i,ref,condition,mapper):
 j=a.extra(a.p[i],ref);left=[]
 for face in a.faces[i]:
  if not condition(a.x(i)[face].mean(0)):left.append(face);continue
  ids=[]
  for k in face:
   raw=bytearray(a.rows[i][k]);U,V,D=mapper(k)
   struct.pack_into('<2f',raw,a.p[i,18]-a.p[i,16],U,V)
   struct.pack_into('<f',raw,8,a.x(i)[k,2]+D)
   ids.append(a.add(j,raw))
  a.faces[j].append(ids)
 a.faces[i]=left;return j
def rearuv(k):
 U,V=r.x(0,18,2)[k];x=(U%1-.75)*2;y=(V-.25)*2
 return int(U)+.5+x,.5+y,.003*max(0,1-5*x*x)*max(0,1-5*y*y)
separate(r,0,amber,lambda p:p[1]>.084,rearuv)
# Passive, coloured prismatic reflector behind the bumper lens. No lamp shader or mask.
prism=np.cos(51*x)*np.cos(37*y+np.sin(x*51))
saveimg(prefix+'prism',rgba(211+29*prism,9+5*prism,13+5*prism,164+36*prism))
txt=c.mat(7).replace('/vehicle/bus/man_lions_24/maintruckpaint_black.tobj','/'+prefix+'prism.tobj').replace('0.073243','0.20')
def prismuv(k):
 U,V=b.x(1,18,2)[k];return .5+(U%1-.75)*2,.5+(V-.75)*2,-.002
separate(b,1,mat('reflector',txt),lambda p:abs(p[0])>1.018,prismuv)
# Front cup and bulb only, no edits to DRL, LLH, lens or flares.
def frontuv(k):
 X,Y,Z=h.x(0)[k];s=np.sign(X)
 xx=(abs(X)-1.025)*cos(.245)+(Z-.061)*sin(.245)
 return int(s>0)+.5+(xx-.132-.14*(Y-.182))*20,.5-(Y-.182)*12.5,0
j=h.extra(h.p[0],amber);keep=[]
for face in h.faces[0]:
 if not indicator[face[0]]:keep.append(face);continue
 ids=[]
 for k in face:
  U,V,_=frontuv(k);raw=bytearray(h.rows[0][k]);struct.pack_into('<2f',raw,28,U,V)
  col=88 if raw[24]==43 else 137
  raw[24:28]=bytes([col]*3+[255]);ids.append(h.add(j,raw))
 h.faces[j].append(ids)
h.faces[0]=keep
order=[0,1,2,3,4,5,6,j,7,8]
h.rows,h.parts,h.faces=([seq[k] for k in order] for seq in (h.rows,h.parts,h.faces))
h.parts[7][4]=7;h.refs[7]=[amber]
def frontsave():
 h.save();q=dst/rel;raw=bytearray(q.read_bytes());raw[112:184]=h.d[112:184]
 for idx,cnt,start in [(0,8,0),(1,1,8),(2,1,9)]:struct.pack_into('<ii',raw,120+24*idx,cnt,start)
 q.write_bytes(raw)
 md=bytearray(h.md[:164]);pool=bytearray()
 for ref in h.refs[:8]:
  md+=struct.pack('<i',196+len(pool));pool+=ref[0].encode()+bytes(1)
 struct.pack_into('<i',md,4,8);struct.pack_into('<i',md,32,len(pool));struct.pack_into('<i',md,60,196)
 q.with_suffix('.pmd').write_bytes(md+pool)
frontsave()
d.save();q=dst/path(d.q);raw=bytearray(q.read_bytes());raw[112:d.h[20]]=d.d[112:d.h[20]];q.write_bytes(raw)
r.save();b.save()
