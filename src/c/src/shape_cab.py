from body_mesh import *
if __name__=='__main__':out.mkdir()
# BC3 atlas: brake/tail, direction, reverse and passive reflector
base=(v/'cabin/upper_tail.dds').read_bytes()
prefix='vehicle/bus/fusoace25/accessory/r_light/rear6'
def texture(mask):
 hdr=bytearray(base[:148]);struct.pack_into('<II',hdr,12,2048,2048);struct.pack_into('<I',hdr,28,12)
 y,x=np.mgrid[:512,:512]
 k=(y//256)*2+x//256
 U=(x%256-127.5)/204.8;V=(y%256-127.5)/204.8
 col=np.round(U*3)
 dx=U*3-col;dy=(V*6+.5+.38*(col==0))%1-.5
 rr=dx**2+(dy*1.8)**2
 dots=np.minimum.reduce([(dx-.145*np.cos(t))**2+(dy*1.8-.145*np.sin(t))**2 for t in np.arange(6)*np.pi/3]+[rr])
 led=np.exp(-dots/.004)+.38*np.exp(-rr/.048)
 rad=(U*1.95)**2+(V*np.where(k==1,2.65,1.38))**2
 bulb=np.exp(-rad*3.6)
 rib=(.5+.5*np.cos(V*117+U**2*15))**3
 grey=32+13*np.cos(dx*6)+8*rib+14*np.exp(-rr/.085)
 bowl=42+rib*56+57*np.exp(-((V-.206)**2*48+U**2*6))+12*np.cos(U*57)
 if mask:
  colors=[(0,np.minimum(255,led*380),0,np.minimum(163,led*223)),(110+145*np.sqrt(bulb),0,0,0),(0,0,78+177*np.sqrt(bulb),0),(0,0,0,0)]
 else:
  red=np.minimum(1,led**2*1.25)
  colors=[(grey+33*red,grey*(1-.85*red),grey*(1-.76*red),105),(bowl*(1-.70*bulb)+37*bulb,bowl*(1-.82*bulb)+20*bulb,bowl*(1-.96*bulb)+4*bulb,188),(48+22*rib+65*bulb,50+22*rib+65*bulb,51+22*rib+65*bulb,165),(122+32*rib,19,23,195)]
 ar=np.stack([np.choose(k,c) for c in zip(*colors)],-1).astype(float)
 for level in range(12):
  r,g,b,a=np.moveaxis(np.clip(ar,0,255),2,0)
  C=(np.rint(r/255*31).astype(int)<<11)+(np.rint(g/255*63).astype(int)<<5)+np.rint(b/255*31).astype(int)
  blocks=np.zeros((*a.shape,16),'u1');blocks[:,:,0]=np.rint(a)
  blocks[:,:,8]=blocks[:,:,10]=C%256;blocks[:,:,9]=blocks[:,:,11]=C//256
  hdr.extend(blocks.tobytes())
  n=len(ar)//2
  if n:ar=ar.reshape(n,2,n,2,4).mean((1,3))
  if mask and n<=1:ar*=0
 name=prefix+('_mask' if mask else '_color')
 put(name+'.dds',hdr);target=('/'+name+'.dds').encode();put(name+'.tobj',baseobj[:40]+struct.pack('<Q',len(target))+target)
 return '/'+name+'.tobj'
baseobj=(v/'cabin/upper_tail.tobj').read_bytes()
light=Edit(L);bum=Edit(B);cab=Edit(f)
lampmat=mat(light.mat(0).replace('/vehicle/bus/man_lions_24/lights_difspec.tobj',texture(False)).replace('/vehicle/bus/man_lions_24/lights_mask.tobj',texture(True)))
door=M(v/'cabin/doors_121h4_uk.pmg')
silver_id,=[i for i,p in enumerate(door.p) if p[0]==180 and door.x(i)[:,1].mean()<1 and 'alu_base_01_tile_difspec' in door.mat(p[4])]
silver=mat(door.mat(door.p[silver_id,4]));plastic=mat(light.mat(1));paint=mat(bum.mat(0))
light.refs[0]=[lampmat];light.refs[1]=[plastic];light.refs[2]=[silver]
light.parts[2]=cab.p[11].copy();light.parts[2][4]=2


bi=bum.extra(light.p[0],lampmat);bt=bum.extra(light.p[1],plastic)
bum.refs[0]=[paint,mat((u/bum.refs[0][1][1:]).read_bytes())]
def lamp(m,i,z,k,U,V,side):
 a=(2 if side>0 else 3)+.25+.50*(k%2)+.40*(U-.5)
 b=.25+.50*(k//2)+.40*(V-.5)
 return pack(m,i,z[:3],z[3:6],[a,b,.012+.002*U,.012+.002*V])
hatch=Edit(A)
light.faces=[[],[],[]]
Y0=.600;YT=1.897;W=1.190
def clamp(a):return min(1,max(0,a))
def smooth(a):
 t=clamp(a);return t*t*(3-2*t)
def seam(x):
 x=abs(x)
 return .790+.021*(x/.82)**2 if x<=.82 else .811+.085*((x-.82)/.37)**2+.042*(x-.82)
def dep(x,y):
 x=abs(x)
 edge=np.interp(y,[.48,.60,.70,.84,1.03,1.25,1.43,1.65,1.897],[.29,.236,.213,.191,.171,.158,.154,.145,.152])
 center=np.interp(y,[.48,.52,.60,.70,.78,.814,1.18,1.60,1.897],[.086,.068,.053,.034,.021,.014,.011,.009,.007])
 base=center+.025*min(x/.82,1)**2
 if x>.82:
  t=(x-.82)/.37
  base+=(edge-base)*(.19*t+.81*t**3.8)
 if y>1.77:
  top=np.interp(x,[.82,.93,1.006,1.025,1.06,1.088,1.123,1.145,1.173,1.19],[.022,.028,.032,.035,.039,.057,.076,.099,.125,.152])
  base+=(top-base)*smooth((y-1.77)/.127)
 return base
def local(m,x,y,z):
 return [x,y-(1.43352 if m is hatch else 1.12193 if m is light else .67833),z-(.1 if m is light else 0)]
def world(m,z):
 return (z[0],z[1]+(1.43352 if m is hatch else .67833 if m is bum else 0),z[2] if m is not cab else 6.418503-z[2])
def editface(m,i,planes,accept,change):
 m.faces[i]=[]
 for face in m.t(i):
  if not accept(m.x(i)[face]):m.faces[i].append(face.tolist());continue
  p=[data(i,m,k) for k in face]
  outp,inner=partition(p,planes)
  if len(inner)<3:outp=[p]
  for poly in outp:emit(m,i,poly,lambda z:row(i,m,change(z.copy())))
def adjust(m,z):
 X,Y,Z=world(m,z);x=abs(X)
 if m is hatch:
  fac=clamp((1.113-Y)/.253);z[1]-=fac*(.056-.012*(x/.82)**2)
  if abs(x-.82)<1e-5 and Y<YT-.00001:
   yy=max(seam(.82),z[1]+1.43352)
   z[1]=yy-1.43352;z[2]=dep(x,yy)
  if Y<1.113:
   z[[12,14,16]]+=(Y-z[1]-1.43352)*np.array([3.86,.10605,.05294])
 if (m is bum or m is cab) and abs(x-W)<1e-5 and Y0-.00001<=Y<=YT+.00001:
  z[2]=dep(x,Y) if m is bum else 6.418503-dep(x,Y)
 if abs(Y-YT)<.00001 and .82-1e-5<=x<W+.00001:
  z[2]=dep(x,Y) if m is hatch else 6.418503-dep(x,Y)
 if m is bum and abs(x-1.094)<.00001 and Y<.60:z[2]=dep(x,Y)
 if abs(Y-.600)<.00001 and .86<=x<W+.00001 and m is bum:z[2]=dep(x,Y)
 if m is cab and abs(Y-.49)<1e-5 and x<=1.094:
  z[1]+=.042*smooth((x-.86)/.234);z[2]=6.418503-dep(x,z[1])
 return z
for side in [-1,1]:
 pass
# Trim only the rear-facing skins; keep the central stamped faces intact.
def trim_region(m,i,kind):
 m.faces[i]=[]
 for face in m.t(i):
  p=m.x(i)[face];X=p[:,0];Y=p[:,1]+(1.43352 if m is hatch else .67833 if m is bum else 0)
  if (m is cab and (p[:,2].max()<6.04 or Y.min()>YT or (i==6 and Y.max()<1.4) or (i!=6 and Y.max()<.49))) or (kind=='hatch' and max(abs(X))<.819 and min(Y)>1.113):
   m.faces[i].append(face.tolist());continue
  poly=[data(i,m,j) for j in face]
  parts=[poly]
  if kind=='hatch':
   for side in [-1,1]:
    nxt=[]
    for part in parts:
     if max(side*z[0] for z in part)<.82:nxt.append(part);continue
     outp,ins=partition(part,[lambda z:.82-side*z[0],lambda z:z[1]+1.43352-YT])
     nxt+=outp if len(ins)>=3 else [part]
    parts=nxt
  else:
   if kind=='corner':planes=[lambda z:z[1]-YT,lambda z:6.04-z[2],lambda z:z[0]-W,lambda z:-z[0]-W]
   elif kind=='lower':planes=[lambda z:.49-z[1],lambda z:z[1]-.705,lambda z:6.225-z[2],lambda z:z[0]-1.094,lambda z:-z[0]-1.094]
   else:planes=[lambda z:z[0]-W,lambda z:-z[0]-W,lambda z:Y0-z[1]-.67833]
   outp,ins=partition(poly,planes);parts=outp if len(ins)>=3 else [poly]
   if kind=='bumper':
    nxt=[]
    for part in parts:
     outp,ins=partition(part,[lambda z:z[0]-1.094,lambda z:-z[0]-1.094])
     nxt+=outp if len(ins)>=3 else [part]
    parts=nxt
  for part in parts:emit(m,i,part,lambda z:row(i,m,adjust(m,z.copy())))
trim_region(hatch,0,'hatch');trim_region(cab,6,'corner');trim_region(bum,0,'bumper')
for i in (11,12):trim_region(cab,i,'lower')
# Remaining reflector tips outside the center trim take its unlit finish.
xx=cab.x(12);kept=[]
for face in cab.faces[12]:
 p=np.array([cab.pos(12,j) for j in face])
 if p[:,2].min()>6.28 and abs(p[:,0]).max()<.91 and p[:,1].min()>.53 and p[:,1].max()<.59:
  emit(cab,11,[data(12,cab,j) for j in face],lambda z:pack(cab,11,z[:3],z[3:6],[z[0],z[1]],92))
 else:kept.append(face)
cab.faces[12]=kept
def normal(x,y):
 return unit(np.array([(dep(x+.0002,y)-dep(x-.0002,y))/.0004,(dep(x,y+.0002)-dep(x,y-.0002))/.0004,-1.]))
def vertex(m,i,x,y,dz=0,kind='paint',a=0,b=0):
 z=dep(x,y)+dz;p=local(m,x,y,z);n=normal(x,y)
 if kind=='paint':
  uv=[69.382-4.03*x,1.035-3.86*y,.903745-.05303*x,1.0028-.10605*y,.90436-.05294*x,1.0012-.05294*y]
  rec=pack(m,i,p,n,uv,125)
 elif kind=='silver':rec=pack(m,i,p,n,[-x*4,-y*4],122)
 elif kind=='rubber':rec=pack(m,i,p,n,[x,-y],44)
 else:rec=lamp(m,i,np.r_[p,n],kind,a,b,x)
 return m.add(i,rec)
def quad(m,i,vs):
 for tri0 in [(0,1,2),(0,2,3)]:
  ids=[vs[k] for k in tri0];p,q,r=[m.pos(i,k) for k in ids];n=np.cross(q-p,r-p)
  if np.linalg.norm(n)>1e-10:m.faces[i].append(ids if n[2]>=0 else ids[::-1])
def grid(m,i,U,V,func):
 prev=None
 for b in V:
  row0=[func(a,b) for a in U]
  if prev:
   for j in range(1,len(U)):quad(m,i,[prev[j-1],prev[j],row0[j],row0[j-1]])
  prev=row0
def Xlamp(a,y):return 1.011+.013*(y-.85)+a*.103
def bottom(a):
 return seam(Xlamp(a,.87))+.009+.060*a**4
def top(a):return 1.896-.035*a**5
us=np.array([0,.035,.068,.15,.28,.42,.55,.68,.81,.9,.94,.97,1])
for side in [-1,1]:
 # Edge rows of the existing hatch, lens and bumper share the same section.
 for wing,m in [(0,hatch),(1,bum)]:
  def wingpt(a,b):
   y=bottom(wing)+(top(wing)-bottom(wing))*b
   x=Xlamp(wing,y)*(1-a)+(.82 if not wing else W)*a
   y=y*(1-a)+(seam(.82 if not wing else W)+(YT-seam(.82 if not wing else W))*b)*a
   return vertex(m,0,x*side,y)
  grid(m,0,np.linspace(0,1,9),np.linspace(0,1,36),wingpt)
 xs=np.linspace(0,1,9)
 for wing in [1]:
  grid(bum,0,xs,[0,1],lambda a,b:vertex(bum,0,side*(Xlamp(wing,top(wing))*(1-a)+W*a),YT if b else top(wing)*(1-a)+YT*a))
 grid(bum,0,us,[0,1],lambda a,b:vertex(bum,0,side*Xlamp(a,top(a)),YT if b else top(a)))
 # curved lower housing lip
 grid(bum,0,us,[0,.5,1],lambda a,b:vertex(bum,0,side*Xlamp(a,bottom(a)),(1-b)*seam(Xlamp(a,bottom(a)))+b*bottom(a)))
 for wing in (0,1):
  grid(bum,0,xs,[0,1],lambda a,b:vertex(bum,0,side*(Xlamp(wing,bottom(wing))*(1-a)+(W if wing else .82)*a),seam(Xlamp(wing,bottom(wing))*(1-a)+(W if wing else .82)*a) if not b else bottom(wing)*(1-a)+seam(W if wing else .82)*a))
 for k,y0,y1 in [('rubber',None,.008),(0,.008,1.203),('rubber',1.203,1.21),(1,1.21,1.406),('rubber',1.406,1.414),('silver',1.414,-.007),('rubber',-.007,None)]:
  for aa,ab in zip(us,us[1:]):
   typ='rubber' if aa<.068 or ab>.94 else k
   index=1 if typ=='rubber' else 2 if typ=='silver' else 0
   def lens(a,b):
    lo=bottom(a) if y0 is None else (bottom(a)+.008 if y0==.008 else top(a)-.007 if y0<0 else y0)
    hi=top(a) if y1 is None else (bottom(a)+.008 if y1==.008 else top(a)-.007 if y1<0 else y1)
    y=lo+(hi-lo)*b
    return vertex(light,index,side*Xlamp(a,y),y,-.005*np.sin(np.pi*a)*min(1,(y-bottom(a))/.025,(top(a)-y)/.025),typ,(a-.068)/.872,b)
   grid(light,index,[aa,ab],np.linspace(0,1,12 if typ!='rubber' or k!='rubber' else 2),lens)
# Re-form the horizontal bumper runs, the license pocket and the two outboard recesses.
ticks=sorted(set([0,.105,.205,.217,.222,.229,.238,.25,.32,.41,.51,.6,.86,.89,.907,.918,.924,.956,.99,1.015,1.021,1.044,1.069,1.088,1.094,1.105,1.124,1.145,1.17,W]))
def joint(y):return .657+.39*(y-.49)
def bumperZ(x,y):
 border=min((.249-x)/.022,(y-.492)/.015,(.764-y)/.018)
 pocket=smooth(border)*.012
 shoulder=smooth(min((x-.892)/.028,(1.116-x)/.028,(y-.612)/.018,(.717-y)/.018))*.009
 depth=.006*smooth(1-abs(x-joint(y))/.009)
 return pocket+shoulder+depth
for side in [-1,1]:
 Y=[.49,.496,.503,.51,.535,.563,.584,.60,.61,.621,.63,.636,.658,.681,.689,.695,.704,.715,.725,.735,.746,.755,.764,.77,.776,.781,.785,.79]
 for j in range(len(Y)-1):
  ya,yb=Y[j:j+2]
  def cols(y):
   return sorted(ticks+[joint(y)+k for k in [-.009,-.002,.002,.009]])
  for xa,xb,xc,xd in zip(cols(ya),cols(ya)[1:],cols(yb)[1:],cols(yb)):
   x=(xa+xb+xc+xd)/4;y=(ya+yb)/2
   if x>1.094 and y<.60:continue
   k='paint';i=0
   if .63<y<.695 and .918<x<1.094:
    k='rubber';i=bt
    if .636<y<.689:
     if .924<x<1.015:k=2;i=bi
     elif 1.021<x<1.088:k=3;i=bi
   if abs(x-joint(y))<.0021 or (x<.229 and .496<y<.746):k='rubber';i=bt
   def frame(x,y):
    if y<.60:y+=.042*smooth((x-.86)/.234)*(.60-y)/.11
    return vertex(bum,i,side*x,y,bumperZ(x,y),k,(x-(.924 if k==2 else 1.021))/(.091 if k==2 else .067),(y-.636)/.053)
   quad(bum,i,[frame(xa,ya),frame(xb,ya),frame(xc,yb),frame(xd,yb)])
 for xa,xb in zip(cols(.79),cols(.79)[1:]):
  for t0,t1,d0,d1 in [(0,.74,0,0),(.74,.87,0,.003),(.87,.95,.003,.009),(.95,1,.009,0)]:
   def cap(x,t,dz):
    y=.79+(seam(x)-.79)*t
    return vertex(bum,bt if t0>=.87 else 0,side*x,y,dz+bumperZ(x,.79)*(1-t),'rubber' if t0>=.87 else 'paint')
   quad(bum,bt if t0>=.87 else 0,[cap(xa,t0,d0),cap(xb,t0,d0),cap(xb,t1,d1),cap(xa,t1,d1)])
for j in range(8):
 offset=j*44;X=struct.unpack_from('<f',light.loc,offset+8)[0];side=np.sign(X)
 Y=[1.115,1.115,1.024,1.024,1.309,1.309,.662,.662][j]
 X=.965 if j>=6 else Xlamp(.5,Y)
 Z=dep(X,Y)-.108
 struct.pack_into('<3f',light.loc,offset+8,side*X,Y-1.12193,Z)
glass=mat(light.mat(2))
for m,i,trim in [(light,0,1),(bum,bi,bt)]:
 gi=m.extra(light.p[2],glass);edges={};outer={}
 for face in m.faces[i]:
  for a,b in zip(face,face[1:]+face[:1]):
   key=tuple(sorted([a,b]))
   if key in edges:del edges[key]
   else:edges[key]=(a,b)
 for j in set(sum(m.faces[i],[])):
  rec=bytearray(m.rows[i][j]);p=m.pos(i,j);n=np.array(struct.unpack_from('<3f',rec,12))
  outer[j]=m.add(gi,pack(m,gi,p,n,[p[0],-p[1]]))
  struct.pack_into('<f',rec,8,p[2]+.006)
  m.rows[i][j]=rec
 for face in m.faces[i]:m.faces[gi].append([outer[j] for j in face])
 for a,b in edges.values():
  p,q=m.pos(i,a),m.pos(i,b);d=np.array([0,0,.006]);n=unit(np.cross(q-p,d))
  if abs(n[1])>.999:n=unit(n+[.002,0,0])
  ids=[m.add(trim,pack(m,trim,z,n,[z[0],z[1]],48)) for z in [q,p,p-d,q-d]]
  m.faces[trim]+=[ids[:3],[ids[0],ids[2],ids[3]]]
for m in [light,bum,cab,hatch]:m.save()
for q in [B,L]:
 k='def/vehicle/bus/fusoace25/accessory/'+q.parent.name+'/'+q.stem+'.sii'
 old=(root/k).read_bytes();ref=('/'+q.relative_to(u).as_posix()[:-1]+'d').encode()
 assert old.count(ref)==1
 put(k,old.replace(ref,('/'+path(q)[:-1]+'d').encode()))

