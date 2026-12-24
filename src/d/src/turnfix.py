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
prefix='vehicle/bus/fusoace25/cabin/ace12b_'
def setmat(a,slot,ref):
 off=struct.unpack_from('<i',a.md,56)[0];n=struct.unpack_from('<i',a.md,4)[0]
 md=bytearray(a.md[:off]);pool=bytearray()
 for i in range(n):
  md+=struct.pack('<I',off+4*n+len(pool));pool+=(ref if i==slot else materialref(a,i)).encode()+b'\0'
 struct.pack_into('<i',md,32,len(pool));put(path(a.q.with_suffix('.pmd')),md+pool)
y,x=np.mgrid[:256,:256];x=(x+.5)/128-1;y=(y+.5)/128-1
R=np.hypot(x,y);theta=np.arctan2(y,x)
# Silver pressed facets under rear glass, linked to the existing indicator mask.
X=x/.8;Y=y/.8
ribs=(.5+.5*np.cos(Y*52))**5
flutes=(.5+.5*np.cos(X*26+.8*np.sin(7*Y)))**4
silver=47+22*ribs+14*flutes+40*np.exp(-((Y+.25)**2*14+X**2*1.8))+19*np.cos(X*7)*np.cos(Y*9)
saveimg(prefix+'silver',rgba(silver*.98,silver,silver*1.03,129+35*ribs))
rt=r.mat(4).replace('ace12_amber_base.tobj','ace12b_silver.tobj')
assert 'ace12_amber_mask.tobj' in rt and 'ace12b_silver' in rt
setmat(r,4,mat('rear',rt))
# Separate UV islands for the faceted cup and the actual amber bulb.
D=np.hypot(x/.82,y/.85);A=np.arctan2(y/.85,x/.82)
prism=(.5+.5*np.cos(32*A+1.6*np.sin(18*D)))**3
band=(.5+.5*np.cos(39*D))**4
halo=np.exp(-((D-.56)/.26)**2);rim=np.exp(-((D-.87)/.055)**2)
metal=39+55*prism+23*band+52*halo+18*rim
cup=rgba(metal+23*halo,metal*.87,metal*.74,100+67*prism)
light=rgba(np.clip(12+halo*(90+82*prism)+48*band+21*rim,0,245),0,0,0)
glint=np.exp(-((x+.28)**2+(y+.36)**2)/.014)
core=np.exp(-R**2/.21)
fil=np.exp(-(y+.04*np.cos(42*x))**2/.006-(x/.47)**8)
bulb=rgba(119+96*core+65*glint+23*fil,42+57*core+132*glint+42*fil,6+14*core+122*glint,142+58*glint)
shine=rgba(58+164*core+56*fil+20*glint,0,0,0)
fm=lampmat('front',np.concatenate([cup,bulb],1),np.concatenate([light,shine],1))
setmat(h,7,fm)
raw=bytearray(h.d)
for i in (7,8,9):
 p=h.p[i]
 if i!=7:struct.pack_into('<i',raw,h.h[21]+100*i+16,7)
 for k,(xx,yy,zz) in enumerate(h.x(i)):
  s=int(xx>0)
  if i==7 and h.rows[i][k][24]==88:
   U,V=h.x(i,18,2)[k];U=s+(U-s)*.5
   color=110
  else:
   dx=(abs(xx)-1.025)*cos(.245)+(zz-.061)*sin(.245)-.132-.14*(yy-.182)
   U=s+.75+dx*28;V=.5-(yy-.182)*42
   color=140 if i==7 else 157
  assert s+.005<U<s+.995 and .005<V<.995
  struct.pack_into('<4f',raw,p[18]+k*p[15],U,V,U,V)
  struct.pack_into('<3B',raw,p[19]+k*p[15],color,color,color)
put(path(h.q),raw)
new=M(dst/path(h.q))
assert new.d[:h.h[21]]==h.d[:h.h[21]]
for i in range(10):
 assert np.array_equal(h.t(i),new.t(i)) and np.array_equal(h.x(i),new.x(i)) and np.array_equal(h.x(i,17),new.x(i,17))
 if i<7:
  start=h.p[i,16];end=start+h.p[i,15]*h.p[i,1];assert h.d[start:end]==new.d[start:end]
 else:assert materialref(new,new.p[i,4])==fm
print('front OK')
