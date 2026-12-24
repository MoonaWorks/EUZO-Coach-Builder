from fit_front_options import *
def vert(i,p,n,uv=None,col=128):
 if uv is None:uv=[.5,.5]
 return c.add(i,pack(c,i,np.array(p),unit(n),uv,col))
def rect(i,ps,n,col=128):
 quad(c,i,[vert(i,p,n,None,col) for p in ps],n)
def block(i,lo,hi,col=128):
 for ax in range(3):
  for s in [-1,1]:
   n=np.eye(3)[ax]*s;vs=[]
   for j,k in [(0,0),(1,0),(1,1),(0,1)]:
    p=np.array(lo,float)
    for h0,flag in [(ax,s>0),((ax+1)%3,j),((ax+2)%3,k)]:
     if flag:p[h0]=hi[h0]
    vs.append(p)
   rect(i,vs,n,col)
# Retain original camera attitude and relative optical centre.
offset=np.array([0,3.393,6.419])-np.array(struct.unpack_from('<3f',c.loc,8))
struct.pack_into('<3f',c.loc,8,0,3.393,6.419)
for i in (1,4,7):
 g=next(g for g in groups(c,i) if abs(c.x(i)[g,0].mean())<.05 and 2.2<c.x(i)[g,1].mean()<2.31 and c.x(i)[g,2].mean()>6.4)
 for j in g:
  raw=bytearray(c.rows[i][j]);struct.pack_into('<3f',raw,0,*(c.x(i)[j]+offset));c.rows[i][j]=raw
# mounting foot, recessed back, two sides and silver cap; underside stays open
block(7,[-.073,3.344,6.268],[.073,3.432,6.374])
block(7,[-.081,3.368,6.36],[.081,3.449,6.375])
for s in [-1,1]:block(7,[.077*s-.005,3.371,6.368],[.077*s+.005,3.450,6.442])
block(8,[-.084,3.448,6.314],[.084,3.467,6.453],212)
block(7,[-.081,3.438,6.371],[.081,3.448,6.449])
# New front-wheel repeaters; same lamp material as the preserved forward side units.
def loop(i,s,halfW,halfH,r,depth,col=128,tilt=0):
 ids=[]
 for u0,v0,start in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
  for th in np.linspace(start,start+90,6)*pi/180:
   z=u0*(halfW-r)+r*cos(th);y=v0*(halfH-r)+r*sin(th)
   xyz=[s*(1.266+.023*y+depth),1.145+y,-2.04+z]
   n=[s,-.023+tilt*sin(th),tilt*cos(th)]
   uv=[.5+int(s>0)+z*7.4,.5-y*11,.012+z*.05,.012+y*.05] if i==27 else [.5+z,.5+y]
   ids.append(vert(i,xyz,n,uv,col))
 return ids
for s in [-1,1]:
 for i,profiles in [(7,[(.072,.049,.017,-.004,100,1),(.072,.049,.017,.005,120,.6),(.064,.041,.014,.011,155,.3),(.059,.036,.012,.009,95,0)]),(27,[(.060,.037,.012,.006,86,.8),(.051,.029,.01,.004,110,.5),(.025,.015,.008,.008,143,.1)]),(13,[(.061,.038,.013,.007,128,1),(.058,.035,.012,.016,128,.6),(.048,.028,.01,.019,128,.2),(.025,.014,.008,.021,128,.1)])]:
  prev=None
  for spec in profiles:
   ring=loop(i,s,*spec)
   if prev:
    for j in range(len(ring)):quad(c,i,[prev[j-1],prev[j],ring[j],ring[j-1]],[s,0,0])
   prev=ring
  if i!=7:
   k=vert(i,[s*(1.266+(.022 if i==13 else .010)),1.145,-2.04],[s,0,0],[.5+int(s>0),.5,.012,.012] if i==27 else [.5,.5])
   for j in range(len(ring)):oriented(c,i,[k,ring[j-1],ring[j]],[s,0,0])
def tok(s):return sum(('0123456789abcdefghijklmnopqrstuvwxyz_'.index(ch)+1)*38**j for j,ch in enumerate(s))
for s in [-1,1]:
 j=29 if s<0 else 28
 rec=bytearray(c.loc[j*44:j*44+44]);struct.pack_into('<Q3f',rec,0,tok('ace_blsl' if s<0 else 'ace_blsr'),s*1.295,1.145,-2.04)
 struct.pack_into('<4f',rec,24,.70710678,0,-s*.70710678,0)
 c.loc.extend(rec)
# Photo left is the entrance side (-X); right is the driver's side.
def remove(i,test):
 tr=c.t(i);x,y,z=c.x(i)[tr].mean(1).T;k=test(x,y,z)
 print('removed',i,sum(k));c.faces[i]=tr[~k].tolist()
remove(11,lambda x,y,z:(abs(x)>1.15)&(z>4)&(z<5.97)&(y<1.36))
for i in [0,10]:remove(i,lambda x,y,z:(x>1.25)&(y>1.49)&(y<2.01)&(z>5.74)&(z<5.94))
c.faces[14]=[];c.refs[14]=[materialref(c,7)]
# Recover existing paint UV planes, including mirrored second side.
def paint(s,y,z,xx,normal=None):
 if s<0:uv=[21.694369+4.063405*z,-36.842395+4.063406*y,.28228932+.05287345*z,1.00311824-.10574691*y]
 else:uv=[21.695135+4.061244*z,1.117506-4.061235*y,.28229935+.05284532*z,.015242+.1056904*y]
 return vert(6,[s*xx,y,z],normal if normal is not None else [s,-.035,0],uv+[uv[2],.5+.5*uv[3]])
def profile(y):
 return np.interp(y,[.485,.529,.61,.687,.785,.86,.99,1.025,1.15,1.244,1.348],[1.234,1.239,1.245,1.25,1.255,1.258,1.263,1.264,1.267,1.2695,1.271])
def upper(y):return np.interp(y,[1.47,1.719,1.967,2.06],[1.270,1.26865,1.2635,1.2603])
def patch(s,Y,Z,fn):
 if Y[1]<=Y[0] or Z[1]<=Z[0]:return
 rows=[]
 for y in np.linspace(*Y,2+int((Y[1]-Y[0])/.045)):
  rows.append([paint(s,y,z,fn(y),[s,-(fn(y+.001)-fn(y-.001))*500,0]) for z in Z])
 for l,h0 in zip(rows,rows[1:]):quad(c,6,l+h0[::-1],[s,0,0])
# cap original vertical upper opening at its original perimeter
p=c.x(6);ks=np.where((p[:,0]>1.26)&(p[:,2]>5.75)&(p[:,2]<5.94)&(p[:,1]>1.50)&(p[:,1]<2))[0]
pts=np.unique(p[ks].round(6),axis=0)
cy,cz=1.73,5.84
vs=[paint(1,Y,Z,X) for X,Y,Z in sorted(pts,key=lambda v:np.arctan2(v[1]-cy,v[2]-cz))]
ctr=paint(1,cy,cz,upper(cy))
for j in range(len(vs)):oriented(c,6,[ctr,vs[j-1],vs[j]],[1,0,0])
# local panel clipping
def emit(m,i,poly,make):
 if len(poly)<3:return
 js=[m.add(i,make(z)) for z in poly]
 for j in range(1,len(js)-1):
  face=[js[0],js[j],js[j+1]]
  p,q,r=[m.pos(i,k) for k in face]
  if np.linalg.norm(np.cross(q-p,r-p))>1e-11:m.faces[i].append(face)



def cut(s,Y,Z):
 planes=[lambda v:Y[0]-v[1],lambda v:v[1]-Y[1],lambda v:Z[0]-v[2],lambda v:v[2]-Z[1]]
 fs=c.faces[6];p=np.array([c.pos(6,k) for k in range(len(c.rows[6]))]);q=p[fs]
 k=(q[:,:,0].mean(1)*s>1.18)&(q[:,:,1].min(1)<Y[1])&(q[:,:,1].max(1)>Y[0])&(q[:,:,2].min(1)<Z[1])&(q[:,:,2].max(1)>Z[0])
 c.faces[6]=[face for face,use in zip(fs,k) if not use]
 for face in np.array(fs)[k]:
  poly=[data(6,c,j) for j in face];outside,inner=partition(poly,planes)
  if len(inner)<3:c.faces[6].append(face.tolist());continue
  for part in outside:emit(c,6,part,lambda z:row(6,c,z))
Y=(.508,1.264)
for s,z0 in [(-1,4.775),(1,4.157)]:
 cut(s,Y,(z0,5.816))
 if s<0:patch(s,Y,(z0,5.816),profile)
 else:
  patch(s,Y,(z0,4.958),profile)
  patch(s,(.508,.585),(4.958,5.816),profile)
  patch(s,(.866,.892),(4.958,5.816),profile)
  patch(s,(1.226,1.264),(4.958,5.816),profile)
cut(-1,(1.565,1.737),(5.694,6.023))
def recess(s,Y,Z,fn,deep):
 def P(y,z,d):return [s*(fn(y)-d),y,z]
 for y0,y1 in zip(np.linspace(*Y,9),np.linspace(*Y,9)[1:]):
  rect(14,[P(y0,Z[0],deep),P(y1,Z[0],deep),P(y1,Z[1],deep),P(y0,Z[1],deep)],[s,0,0],32)
  for z,n in zip(Z,[1,-1]):rect(14,[P(y0,z,0),P(y0,z,deep),P(y1,z,deep),P(y1,z,0)],[0,0,n],60)
 for y,n in zip(Y,[1,-1]):rect(14,[P(y,Z[0],0),P(y,Z[1],0),P(y,Z[1],deep),P(y,Z[0],deep)],[0,n,0],74)
for bottom,top,count in [(.585,.866,17),(.892,1.226,20)]:
 recess(1,(bottom,top),(4.958,5.816),profile,.029)
 for y in np.linspace(bottom+.006,top-.006,count):
  z0,z1=4.958,5.816
  line=[(profile(y)-.015,y+.006),(profile(y)-.001,y+.002),(profile(y)-.001,y-.001),(profile(y)-.015,y-.006)]
  for k in range(3):
   X,T=line[k];x,t=line[k+1]
   rect(14,[[X,T,z0],[X,T,z1],[x,t,z1],[x,t,z0]],[1,1-k,0],[140,108,64][k])
 for z in [5.04,5.38,5.728]:
  block(14,[profile(bottom)-.025,bottom,z-.002],[profile(bottom)-.014,top,z+.002],56)
# left: short staggered slots with painted webs and a recessed dark backing
recess(-1,(1.565,1.737),(5.694,6.023),upper,.014)
for j in range(10):
 y=1.565+.0172*j
 patch(-1,(y,y+.005),(5.694,6.023),upper)
 for z in np.arange(5.694+.025*(j%2),6.024,.05):
  patch(-1,(y+.005,y+.0172),(z,min(z+.005,6.023)),upper)
  rect(14,[[-upper(y),y+.005,z],[-upper(y)+.009,y+.005,z],[-upper(y)+.009,y+.005,min(z+.05,6.023)],[-upper(y),y+.005,min(z+.05,6.023)]],[0,1,0],62)

c.save()
q=dst/path(c.q);buf=bytearray(q.read_bytes())
struct.pack_into('<i',buf,20,69);struct.pack_into('<i',buf,128,69);struct.pack_into('<i',buf,84,136+69*44)
# Legacy writer assumes a fixed locator table size; place the piece table after the two new records.
table=bytes(buf[c.h[21]:c.h[21]+len(c.parts)*100])
buf[c.h[20]:c.h[20]+len(c.loc)]=c.loc
buf[c.h[21]+88:c.h[21]+88+len(table)]=table
struct.pack_into('<i',buf,88,c.h[22]+88);q.write_bytes(buf)
