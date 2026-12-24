from rear import *
q=stock/'vehicle/bus/man_lions_24/accessory/r_logo/standard_chrome.pmg'
b=q.read_bytes()
assert sum(struct.unpack_from('<Q',d,h[20]+44*j)[0]==2017731514 for j in range(h[5]))==1
X=np.ndarray((522,9),'f4',b,236,(36,4))
L=np.frombuffer(b,'u2',1515,19028).reshape(-1,3)
loc=np.array(struct.unpack_from('<Q8f',d,next(h[20]+44*j for j in range(h[5]) if struct.unpack_from('<Q',d,h[20]+44*j)[0]==2017731514))[1:4])
w=arr(18)[tri(18)].astype(float);w=w[(w[:,:,2].min(1)>6.2)&(w[:,:,1].min(1)<2.7)&(w[:,:,1].max(1)>2.44)]
inv=np.linalg.inv(np.concatenate([w[:,:,:2],np.ones((*w.shape[:2],1))],axis=2))
def height(x,y):
 a=np.einsum('i,kij->kj',[x,y,1],inv)
 return max((a*w[:,:,2]).sum(1)[a.min(1)>-1e-7])

