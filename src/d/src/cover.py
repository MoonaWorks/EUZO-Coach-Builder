from pmg import *
def pack_cover(a,b,paint,new0,marks,destination):
 raw=bytearray(b.d);p=b.p[6];fc=b.t(6)
 for layer in (1,2):
  uv=np.ndarray((p[1],2),'<f4',raw,p[18]+8*layer,(p[15],4))
  dim=np.array([1024,512]);grid=np.zeros(dim[::-1],bool)
  def reserve(v):
   lo=np.maximum(0,np.floor(v.min(1)*dim).astype(int)-1);hi=np.ceil(v.max(1)*dim).astype(int)+1
   for (x,y),(s,t) in zip(lo,hi):grid[y:t,x:s]=1
  for m,k in paint():
   if m.p[k,3]<=layer or m.q==a.q and k==6:continue
   reserve(m.uv(k,layer)[m.t(k)])
  start,mid,end=[marks[k] for k in ('cover_top','cover_walls','front_joint')]
  fixed=np.r_[fc[:start],fc[end:]]
  reserve(uv[fixed])
  wall=fc[mid:end];center=uv[wall].mean(1)
  spans=[fc[start:mid]]
  for left,y in [(True,.232),(True,.261),(False,.07),(False,.111)]:
   v=center[:,1] if layer==1 else 2*center[:,1]-1
   spans.append(wall[((center[:,0]<.84)==left)&(v>y-.001)&(v<y+.026)])
  assert sum(map(len,spans))==end-start,[len(x) for x in spans]
  used=set(fixed.flatten())
  for f0 in spans:
   ids=np.unique(f0);assert not used.intersection(ids);used.update(ids)
   pts=uv[ids].astype(float);lo=pts.min(0);size=np.ptp(pts,axis=0)
   w,h=np.ceil(size*dim).astype(int)+4
   integral=np.pad(grid.astype('i4'),((1,0),(1,0))).cumsum(0).cumsum(1)
   occ=integral[h:,w:]+integral[:-h,:-w]-integral[h:,:-w]-integral[:-h,w:]
   yy,xx=np.where(occ==0);assert len(xx),(layer,w,h)
   j=np.argmin((xx-lo[0]*dim[0])**2+(yy-lo[1]*dim[1])**2)
   uv[ids]=pts-lo+(np.array([xx[j],yy[j]])+2)/dim
   reserve(uv[f0]);print('placed',layer,len(ids),w,h,xx[j],yy[j],flush=True)
 with destination.open('xb') as fp:fp.write(raw)
 return M(destination,b.md)
