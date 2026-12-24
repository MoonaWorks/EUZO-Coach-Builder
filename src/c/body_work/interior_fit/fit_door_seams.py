from context import stage_input
if __name__=='__main__':stage_input(7)
from door_seam_profile import *
import body_mesh,shutil
body_mesh.out=stage=Path('work/eightfix')
warning=v/'accessory/warnsticker/standard_121h4_uk.pmg'
extoff=np.array([-.298865795,1.394894719,-.31725651]);intoff=np.array([.685,2.2,-4.3])
def save(m):
 if m.q==f:
  import body_uv
  from door_uv_layout import fast_uv
  body_uv.collision=fast_uv
  body_uv.repair(m,6,body_uv.Atlas())
 if m.q in (inter,inside):
  for i,p in enumerate(m.p):
   for j in range(p[1],len(m.rows[i])):
    raw=bytearray(m.rows[i][j]);n=np.frombuffer(raw,'<f4',3,p[17]-p[16])
    n[:]=unit(n.astype(float))
    if p[21]>=0:
     tg=np.frombuffer(raw,'<f4',3,p[21]-p[16]);tg[:]=unit(tg-n*(tg@n))
    m.rows[i][j]=raw
   for k,face in enumerate(m.faces[i]):
    if max(face)<p[1]:continue
    x=np.array([m.pos(i,j) for j in face]);cr=np.cross(x[2]-x[0],x[1]-x[0]);assert np.linalg.norm(cr)>1e-12
    n=np.array([struct.unpack_from('<3f',m.rows[i][j],p[17]-p[16]) for j in face])
    if cr@n.mean(0)<=0:
     vs=[]
     for j in face:
      raw=bytearray(m.rows[i][j]);struct.pack_into('<3f',raw,p[17]-p[16],*unit(cr));vs.append(m.add(i,raw))
     m.faces[i][k]=vs
 m.save()
def tri(m,i,ids,normal):
 a,b,c=[m.pos(i,j) for j in ids];n=np.cross(b-a,c-a)
 if np.linalg.norm(n)>1e-10:m.faces[i].append(ids if n@normal<0 else ids[::-1])
def quad(m,i,ids,n):
 tri(m,i,ids[:3],n);tri(m,i,[ids[0],ids[2],ids[3]],n)
def carve(m,i,fn):
 t=m.t(i);x=m.x(i)[t];k=fn(x,x.mean(1))
 m.faces[i]=t[~k].tolist();print(m.q.stem,i,'removed',sum(k))
def exterior():
 m=Edit(f)
 for i in (0,1,2,4,6,8,16,18):
  def discard(x,c):
   a,y,z=c.T
   k=(a<-1.14)&(z>.34)&(z<1.31)&(y<2.218)&(y>.30) if i in [0,1,2,6] else np.zeros(len(x),bool)
   if i==6:
    k&=(x[:,:,2].min(1)>.35)&(x[:,:,2].max(1)<1.28)
    k|=(x[:,:,0].max(1)<-1.25)&(x[:,:,2].min(1)>1.273)&(x[:,:,2].max(1)<2.254)&(x[:,:,1].max(1)<1.348)&(x[:,:,1].min(1)>.85)
   if i in (0,4,8,16,18):k|=(a<-1.22)&(z>1.59)&(z<1.94)&(y>.895)&(y<1.335)
   if i==6:
    sel=(x[:,:,0].max(1)<-1.24)&(x[:,:,1].min(1)>1.96)&(x[:,:,1].max(1)<2.214)&(x[:,:,2].min(1)>.36)&(x[:,:,2].max(1)<.392)&(np.ptp(x[:,:,1],axis=1)>.24)&(np.ptp(x[:,:,2],axis=1)>.03)
    single,=np.where(sel)[0]
    k[single]=False
   if i==16:k|=(a<-1.22)&(z>1.7)&(z<1.83)&(y>.70)&(y<.76)
   if i==16:k|=(z>6.3)&(y>3.1)&(abs(a)<.05)
   return k
  carve(m,i,discard)
 m.parts[19]=m.p[6].copy();m.parts[19][4]=19;m.refs[19]=m.refs[6].copy();m.faces[19]=[];m.rows[19]=[]
 p=m.x(6);n=m.x(6,17);UV=m.x(6,18,6)
 def edge(z,lo,hi):
  j=np.where((abs(p[:,2]-z)<.00012)&(p[:,0]<-1.18)&(p[:,1]>lo)&(p[:,1]<hi))[0]
  pts={}
  for k in sorted(j,key=lambda k:n[k,0],reverse=True):pts[tuple(p[k].round(5))]=k
  return sorted(pts.values(),key=lambda k:(round(float(p[k,1]),5),-p[k,0]))
 def bridge(a,b,i):
  assert len(a)==len(b),(len(a),len(b))
  # Match UV coordinates on each side, preserving all channels on adjacent panels.
  for j in range(len(a)-1):
   ids=[]
   for k in (a[j],a[j+1],b[j+1],b[j]):
    ids.append(m.add(i,m.rows[6][k]))
   quad(m,i,ids,np.array([-1,0,0]))
 low=[edge(z,.32,1.43) for z in (.3874,1.2743)]
 high=[[j for j in edge(z,1.433,2.214) if p[j,0]<-1.24 or p[j,1]<1.437] for z in (.3914,1.2703)]
 print('sections',list(map(len,low+high)))
 bridge(*low,6);bridge(*high,6)
 bridge(edge(1.2743,.85,1.348),edge(2.25347,.85,1.348),19)
 # Extend original recessed seam backing, with no overlap on either paint surface.
 for end,top in zip([low[0][-1],low[1][-1]],[high[0][0],high[1][0]]):pass
 ids=[m.add(6,m.rows[6][k]) for k in (low[0][-1],high[0][0],high[1][0],low[1][-1])]
 quad(m,6,ids,np.array([-1,0,0]))
 # seal the shadow volume along the former opening
 ids=[m.add(1,pack(m,1,[x,y,z],[-1,0,0],[])) for x,y,z in [(-1.2,.34,.387),(-1.235,2.195,.387),(-1.235,2.195,1.274),(-1.2,.34,1.274)]]
 quad(m,1,ids,np.array([-1,0,0]))
 save(m)
 m=Edit(warning);carve(m,0,lambda x,c:c[:,0]>9);save(m)
 m=Edit(door)
 for i in range(len(m.p)):
  t=m.t(i);z=m.x(i)[t,2];assert not np.any((z.min(1)<-2)&(z.max(1)>-2))
  m.faces[i]=t[z.max(1)<-2].tolist()
 save(m)
 q=v/'cabin/entrance_anim_121h4_uk.pma';d=q.read_bytes();assert d[216:226]==bytes(range(1,11))
 buf=bytearray(d[:216]+d[221:226]+np.frombuffer(d,'u1',offset=226).reshape(33,10,56)[:,5:].tobytes())
 struct.pack_into('<I',buf,8,5);struct.pack_into('<3I',buf,72,221,len(buf),len(buf)+396)
 put(path(q),buf)
if __name__=='__main__':stage.mkdir();exterior()



