from pathlib import Path
import numpy as np,os,struct,hashlib
root=Path('work/elevenB');stock=Path(os.environ['STOCK'])
dst=Path('work/masksC');dst.mkdir()
bus=Path('vehicle/bus/fusoace25');cab=bus/'cabin';man=Path('vehicle/bus/man_lions_24')
def put(p,b):
 q=dst/p;q.parent.mkdir(exist_ok=True,parents=True)
 with q.open('xb') as fp:fp.write(b)
def bc3(src,dest,mode):
 raw=bytearray(src.read_bytes());w,h=struct.unpack_from('<2I',raw,12);n=struct.unpack_from('<I',raw,28)[0];assert w==h and n==w.bit_length() and raw[84:88]==b'DX10' and struct.unpack_from('<I',raw,128)[0] in (77,78)
 start=148
 for _ in range(n):
  size=max(1,w//4);a=np.frombuffer(raw,'u1',size*size*16,start).reshape(size,size,16)
  if mode=='rear':
   b=a[:max(1,size//2),:max(1,size//2)]
   k=np.minimum(7,np.floor(b[:,:,0].astype(float)*7/102.5+.5).astype(int))
   b[:,:,0]=255;b[:,:,1]=100
   for i,selector in enumerate((1,7,6,5,4,3,2,0)):
    b[:,:,2:8][k==i]=list((selector*((2**48-1)//7)).to_bytes(6,'little'))
  elif mode=='side':
   y,x=np.mgrid[:size,:size]+.5
   a[(x/size<.211 if size>8 else x/size<.1875)&(y/size>=.245)&(y/size<.375),:8]=0
  else:
   assert (a[:,:,0]==192).all()
   a[:,:,0]=106;a[:,:,1]=105
  start+=size*size*16;w//=2
 assert start==len(raw);put(dest,raw)
p=bus/'accessory/r_light/rear6_mask.dds';bc3(root/p,p,'rear')
p=cab/'upper_tail.dds';bc3(root/p,p,'tail')
p=cab/'side_off_mask.dds';bc3(stock/man/'lights_mask.dds',p,'side')
def ref(p):return ('/'+p.as_posix()).encode()
t=ref(p);put(p.with_suffix('.tobj'),(stock/man/'lights_mask.tobj').read_bytes()[:40]+struct.pack('<Q',len(t))+t)
q=cab/'cab_121h4_uk.pmd';data=(root/q).read_bytes()
off=struct.unpack_from('<i',data,56)[0]
refs=[data[struct.unpack_from('<i',data,off+i*4)[0]:].split(bytes(1))[0] for i in range(struct.unpack_from('<i',data,4)[0])]
old,=[s for s in refs if (stock/s[1:].decode()).exists() and ref(man/'lights_mask.tobj') in (stock/s[1:].decode()).read_bytes()]
mat=(stock/old[1:].decode()).read_bytes().replace(ref(man/'lights_mask.tobj'),ref(p.with_suffix('.tobj')))
h=hashlib.sha256(mat).hexdigest()[:16];f=Path('automat')/h[:2]/(h+'.mat');put(f,mat);assert data.count(old)==1;put(q,data.replace(old,ref(f)))

