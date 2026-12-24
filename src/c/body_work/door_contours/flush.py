from prepare_door_contours import *
import body_mesh
body_mesh.out=stage
b=root/path(B);bum=Edit(b);bum.q=b;cab=Edit(f)
src=(source/'shape_cab.py').read_text()
exec(src[src.index('Y0='):src.index('def local')])
exec(src[src.index('ticks='):src.index('for side in [-1,1]:',src.index('ticks='))])
# preserve all optical surfaces and the existing horizontal lamp seals
for i in [0,2]:
 p=bum.x(i)+[0,.67833,0];t=bum.t(i);c=p[t].mean(1)
 x=abs(c[:,0]);y=c[:,1]
 cut=(y<.79)&(x<1.190)&((y>.60)|(x<1.094))
 if i==2:cut &= (x<.90)
 bum.faces[i]=t[~cut].tolist()
# Lower edge of painted panel. The left tow opening follows the photo.
def bottom(x):
 a=abs(x)
 return .448+.006*a*a+.04345*smooth((a-.66)/.434)+(0 if x<=0 else .061*min(smooth((x-.313)/.035),smooth((.585-x)/.018)))
def line(y):return .774+.292*(min(.79,y)-.79)
def surface(x,y):
 a=abs(x);h=y-bottom(x)
 d=dep(a,y)
 # lower return, rounded outer corners
 blend=smooth((1.094-a)/.14)
 d+=blend*(.012*(1-smooth(h/.024))-.009*smooth((.79-y)/.09))
 # number plate surround, plane has a rearward tilt
 dx=.270-.049*(.75-y)-a;dy=min(.763-y,y-.476)
 edge=(min(dx,dy)-max(0,.018-abs(dx-dy))**2/.072)/.027
 if edge>0:
  depth=.076
  d+=(depth-d)*smooth(edge)
 # asymmetric sloping recess and flared lower lip
 if a>.85 and y>.565:
  low=.586+.115*(a-.90)
  left=a-.875-.205*(y-.586)
  right=1.128-a
  up=.718-y
  def sm(p,q,w=.016):return min(p,q)-max(0,w-abs(p-q))**2/(4*w)
  margin=sm(sm(left,right),sm(y-low,up))
  t=smooth(margin/.024)
  surround=smooth((margin+.039)/.039)
  d+=surround*(dep(a,y)+.018*t-d)
 if a>.99 and y<.61:d+=(dep(a,y)-d)*smooth((a-.99)/.104)*smooth((.61-y)/.01)
 d+=.004*smooth((.009-abs(a-line(y)))/.007)
 return d
def newpoint(x,y,i,underside=0):
 dx=.0002
 z=surface(x,y)+underside
 n=unit(np.array([(surface(x+dx,y)-surface(x-dx,y))/(2*dx),(surface(x,y+dx)-surface(x,y-dx))/(2*dx),-1]))
 if underside:n=unit(np.array([0.,-1.,-.05]))
 uv=[69.382-4.03*x,1.035-3.86*y,.903745-.05303*x,1.0028-.10605*y,.90436-.05294*x,1.0012-.05294*y] if not i else [x,-y]
 if underside:
  if not i:uv[1]+=underside*3.86;uv[3]+=underside*.10605;uv[5]+=underside*.05294
  else:uv[1]+=underside
 return bum.add(i,pack(bum,i,[x,y-.67833,z],n,uv,125 if not i else 52))
def face(i,ids):
 for a,b0,c in [[0,1,2],[0,2,3]]:
  row=[ids[a],ids[b0],ids[c]];p,q,r=[bum.pos(i,k) for k in row];n=np.cross(q-p,r-p)
  if np.linalg.norm(n)>1e-10:bum.faces[i].append(row if n[2]+n[1]*.00001>0 else row[::-1])
xs=sorted(set(ticks+[.15,.19,.214,.225,.233,.242,.246,.256,.26,.267,.28,.313,.325,.339,.348,.56,.567,.575,.585,.81,.84,.878,.9,.914,.928,1.055,1.08,1.10,1.116,1.13,1.153]))
ys=[.60,.607,.614,.621,.627,.63,.636,.658,.681,.689,.695,.701,.708,.714,.718,.73,.741,.746,.751,.756,.761,.766,.774,.782,.79]
xs=sorted(set(xs+[j/1000 for j in range(855,1156,5)]+[j/1000 for j in range(210,271,4)]))
ys=sorted(set(ys+[j/1000 for j in range(600,751,5)]))
def coords(a,y,side):
 if a<0:a=line(y)+a+1
 return side*a,y
for side in [-1,1]:
 for lower in (True,False):
  columns=sorted([x for x in xs if x<=1.094 or not lower]+[.7+t for t in [-.009,-.005,-.002,.002,.005,.009]])
  def rows(a):
   if a>=.69 and a<=.71:a=a-.7-1
   if not lower:return [coords(a,y,side) for y in ys]
   lo=bottom(side*(.68 if a<0 else a))
   return [coords(a,lo+(.60-lo)*t,side) for t in [0,.025,.063,.11,.165,.21,.25,.29,.32,.355,.387,.43,.51,.61,.72,.84,.935,1]]
  for a,b1 in zip(columns,columns[1:]):
   l,r=rows(a),rows(b1)
   for j in range(len(l)-1):
    pts=[l[j],r[j],r[j+1],l[j+1]]
    X,Y=np.mean(pts,0);X=abs(X)
    if .918<X<1.094 and .63<Y<.695:continue
    i=0
    face(i,[newpoint(x,y,i) for x,y in pts])
   if lower:
    pts=[l[0],r[0]]
    i=0
    ids=[newpoint(x,y,i,dz) for dz in [0,.092] for x,y in pts]
    if side>0:ids=[ids[1],ids[0],ids[3],ids[2]]
    bum.faces[i].extend([[ids[0],ids[1],ids[3]],[ids[0],ids[3],ids[2]]])
# Corner roll into original side skin
for j,(X,Y,Z) in enumerate(bum.x(0)):
 x=abs(X);y=Y+.67833
 if x<1.09399 or y>.60001 or Z>.55 or (Z>.44 and bum.x(0,17)[j,2]>.98):continue
 z=bytearray(bum.rows[0][j])
 w=smooth((.55-Z)/.17)*smooth((.60-y)/.10)
 lift=(.010+.022*smooth((x-1.094)/.146))*w*smooth((x-1.094)/.035)
 struct.pack_into('<f',z,4,Y+lift*smooth((.574-y)/.035))
 n=np.array(struct.unpack_from('<3f',z,12))
 if Z<.32:
  blend=smooth((.32-Z)/.10)
  a=np.sign(X)*(.87+1.7*(x-1.094))
  c=unit(np.array([a,-.33-1.6*smooth((.555-y)/.061),-1.]))
  if x<1.16:
   t=smooth((x-1.094)/.066)
   a=1.094
   base=unit(np.array([np.sign(X)*(surface(a+.001,y)-surface(a-.001,y))/.002,(surface(a,y+.001)-surface(a,y-.001))/.002,-1.]))
   c=unit(t*c+(1-t)*base)
  n=unit(c*blend+n*(1-blend))
  struct.pack_into('<3f',z,12,*n)
  struct.pack_into('<3f',z,24,*unit(np.cross([0,1,0],n)))
 bum.rows[0][j]=z
# Replace trim surfaces in place with painted returns and silver lamp housing
light=Edit(root/path(L))
for m,i,k in [(bum,2,0),(light,1,2)]:
 m.parts[i]=m.parts[k].copy();m.parts[i][4]=i;m.refs[i]=m.refs[k].copy()
 for j,r in enumerate(m.rows[i]):
  p=np.array(struct.unpack_from('<3f',r));n=np.array(struct.unpack_from('<3f',r,12))
  x,y,z=p
  if abs(n[1])>.999999:n=unit(n+[.0001,0,0])
  if m is bum:
   y+=.67833
   uv=[69.382-4.03*x,1.035-3.86*y,.903745-.05303*x,1.0028-.10605*y,.90436-.05294*x,1.0012-.05294*y]
  else:uv=np.frombuffer(r,'<f4',2,28)*4
  m.rows[i][j]=pack(m,i,p,n,uv,125 if m is bum else 118)
for i in [1,2,3]:
 for j,r in enumerate(bum.rows[i]):
  x,y,z=struct.unpack_from('<3f',r)
  if .9179<abs(x)<1.0941 and .6299<y+.67833<.6951:
   rec=bytearray(r);struct.pack_into('<f',rec,8,z+.009);bum.rows[i][j]=rec
hatch=Edit(A);hatch.faces[0]=[]
def grip(x,y):
 a=(.062-abs(x)-.28*max(0,y-.8))/.016
 t=(.835-y)/.016
 return .024*smooth(min(a,t)-max(0,.55-abs(a-t))**2/2.2)
def recess(z):
 z=z.copy();x=z[0];y=z[1]+1.43352
 d=grip(x,y)
 if d>0:
  z[2]+=d
  if z[5]<-.25:
   z[3:6]=unit(z[3:6]+np.array([(grip(x+.001,y)-grip(x-.001,y))*500,(grip(x,y+.001)-grip(x,y-.001))*500,0]))
   z[6:9]=unit(np.cross([0,1,0],z[3:6]))
 return row(0,hatch,z)
for face0 in hatch.t(0):
 p=hatch.x(0)[face0]
 if p[:,0].min()>.07 or p[:,0].max()<-.07 or p[:,1].min()+1.43352>.84:
  hatch.faces[0].append(face0.tolist());continue
 pieces=[[data(0,hatch,j) for j in face0]]
 for axis,vals in [(0,[-.07,-.062,-.058,-.054,-.05,-.046,-.042,-.038,0,.038,.042,.046,.05,.054,.058,.062,.07]),(1,np.arange(.81,.842,.003)-1.43352)]:
  for val in vals:
   pieces=[r for poly in pieces for r in split(poly,lambda z:z[axis]-val) if len(r)>=3]
 for poly in pieces:emit(hatch,0,poly,recess)
from body_uv import repair,Atlas
atlas=Atlas();repair(bum,2,atlas)
for m in [bum,light]:m.save()
body_mesh.out=stage/'handle';hatch.save();body_mesh.out=stage
tex=src.split('light=Edit(L)')[0].replace('grey=32+13','grey=112+20').replace('8*rib+14','24*rib+20').replace('bowl=42+rib*56','bowl=110+rib*76').replace('led*380','led*610').replace('grey+33*red','grey+52*red').replace('led**2*1.25','led**2*1.35').replace('red),105','red),186').replace('48+22*rib+65*bulb,50+22*rib+65*bulb,51+22*rib+65*bulb','104+41*rib+65*bulb,106+41*rib+65*bulb,109+41*rib+65*bulb')
__name__="embedded"
exec(tex.replace("if __name__=='__main__':out.mkdir()",''))
texture(True);texture(False)

