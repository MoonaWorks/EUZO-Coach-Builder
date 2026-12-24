from prepare_front_face import *
hi=A.parent/'cabin/high_stop'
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
 if rel.startswith(str(A)):
  target=('/'+rel+'.dds').encode();put(rel+'.tobj',(src/(str(hi)+'_mask.tobj')).read_bytes()[:40]+struct.pack('<Q',len(target))+target)
Y,X=np.mgrid[:128,:512];x=((X+.5)/512-.5)*.48;y=2.104-(Y+.5)*.12/128
d2=np.min([(x-i)**2 for i in np.linspace(-.112,.112,6)],0)+(y-2.051)**2
led=np.exp(-d2/.0105**2);glow=np.exp(-d2/.021**2)
saveimg(str(hi)+'_mask',np.stack([0*x,10+228*led+25*glow,0*x,0*x],2))
saveimg(str(hi)+'_red',np.stack([85+110*led+34*glow+7*np.cos(x*1200),7+32*led,12+21*led,0*x+142],2))
names=['low_outer','low_mid','high','turn','day','fog','off','white']
colors=[[0,0,245,0],[0,0,245,0],[0,245,0,0],[255,0,0,0],[0,0,255,150],[0,0,175,0],[0]*4,[0]*4]
prefix=str(A/'f_light/face')
for typ,palette in [('mask',colors),('base',[[217,228,240,172]]*3+[[255,135,25,160],[231,236,242,173],[206,217,227,160],[45,50,55,150],[230,234,240,144]])]:
 saveimg(prefix+'_'+typ,np.tile(np.repeat(np.array(palette,float),32,0)[None],(32,1,1)))
txt=models['light'].mat(0)
for before,after in [('difspec','base'),('mask','mask')]:txt=txt.replace('/vehicle/bus/man_lions_24/lights_'+before+'.tobj','/'+prefix+'_'+after+'.tobj')
lampref=mat(txt);print(lampref)

