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
y,x=np.mgrid[:256,:256];x=(x+.5)/128-1;y=(y+.5)/128-1
R=np.hypot(x,y);theta=np.arctan2(y,x)
# Silver pressed facets under rear glass, linked to the existing indicator mask.
X=x/.8;Y=y/.8
ribs=(.5+.5*np.cos(Y*52))**5
flutes=(.5+.5*np.cos(X*26+.8*np.sin(7*Y)))**4
silver=212+16*ribs+11*flutes+14*np.exp(-((Y+.25)**2*14+X**2*1.8))+8*np.cos(X*7)*np.cos(Y*9)
saveimg(prefix+'silver',rgba(silver*.99,silver,silver*1.015,129+35*ribs))
q=prefix+'silver.dds'
assert (dst/q).read_bytes()[:4]==b'DDS ' and (dst/q).stat().st_size==(root/q).stat().st_size
