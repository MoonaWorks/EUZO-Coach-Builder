from panel_in import *
u=stock/'vehicle/bus/man_lions_24'
def dds(name):
 b=(u/('lights_'+name+'.dds')).read_bytes()
 n=struct.unpack_from('<I',b,12)[0]
 k=np.frombuffer(b,'u1',n*n,148).reshape(n//4,n//4,16).astype(np.int64)
 a,c=k[:,:,0],k[:,:,1]
 r=np.stack([a,c]+[np.where(a>c,(a*(7-j)+c*j)//7,(a*(5-j)+c*j)//5 if j<5 else (j-5)*255) for j in range(1,7)],2)
 ai=(k[:,:,2:8]@(1<<np.arange(0,48,8)))[:,:,None]>>(3*np.arange(16))&7
 alpha=np.take_along_axis(r,ai,axis=2)
 v=k[:,:,8:12:2]+256*k[:,:,9:12:2]
 rgb=np.stack([v>>11,(v>>5)&63,v&31],3)*255//[31,63,31]
 l,m=rgb[:,:,0],rgb[:,:,1]
 pal=np.stack([l,m,(2*l+m)//3,(l+2*m)//3],2)
 ci=(k[:,:,12:]@(1<<np.arange(0,32,8)))[:,:,None]>>(2*np.arange(16))&3
 out=np.concatenate([np.take_along_axis(pal,ci[:,:,:,None],axis=2),alpha[:,:,:,None]],3)
 return out.reshape(n//4,n//4,4,4,4).transpose(0,2,1,3,4).reshape(n,n,4).astype('u1')


