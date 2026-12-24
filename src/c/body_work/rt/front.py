from stage import *
b=edit('f_bumper');g=edit('f_intake_cab');bar=edit('f_intake_bar')
ao=np.array([0,1.067674,-5.665009])
def vertex(a,i,p,n,col=128):
 x,y,z=p
 org=bo if a is b else go if a is g else ao
 return a.add(i,pack(a,i,p-org,unit(n),[.37+.005*x,.32-.006*y],col))
def strip(a,i,grid,ref,col=128):
 grid=np.array(grid)
 for r in range(len(grid)-1):
  for j in range(len(grid[0])-1):
   P=grid[[r,r+1,r+1,r],[j,j,j+1,j+1]]
   N=np.cross(P[2]-P[0],P[3]-P[1])
   if np.linalg.norm(N)<1e-11:continue
   if N@ref<0:N=-N
   quad(a,i,[vertex(a,i,p,N,col) for p in P],N)
def xyz(x,y,d):return np.array([x,y,skin(x,y)+d])
def top(x):return .905+.041*x*x+.036*(abs(x)/1.2)**6
def bottom(x):return np.interp(abs(x),[0,.32,.5,.61,.64,.66,.68,.71,.78,.87,.9,.912,.96,1.033,1.071,1.109,1.135,1.16],[.640,.649,.655,.660,.665,.674,.694,.740,.758,.779,.79,.84,.85,.875,.922,.963,.979,.992])
def low(x):return np.interp(abs(x),[0,.17,.35,.5,.65,.71,.747,.775,.80,.825],[.414,.415,.417,.42,.423,.427,.436,.462,.504,.561])
def high(x):return .558+.009*x*x
# intersect the bumper surface with the grille and lamp apertures
outline=np.array([[.850,.659],[.863,.650],[.985,.659],[1.088,.672],[1.121,.686],[1.175,.774],[1.188,.817],[1.188,.963],[1.176,1.001],[1.143,1.006],[1.106,.998],[.897,.856]])
def planes(poly):
 for p,q in zip(poly,np.roll(poly,-1,axis=0)):
  dx,dy=q-p
  yield lambda v,p=p,dx=dx,dy=dy:dy*(v[0]-p[0])-dx*(v[1]+bo[1]-p[1])
holes=[]
for s in [-1,1]:
 pol=outline*[s,1];holes.append(list(planes(pol[::s])))
def carve(half,bot,up):
 return [lambda v:v[0]-half,lambda v:-v[0]-half,lambda v:bot(v[0])-v[1]-bo[1],lambda v:v[1]+bo[1]-up(v[0])]
holes+=[carve(1.128,bottom,top),carve(.825,low,high)]
def emitpoly(poly):
 ids=[b.add(0,row(0,b,p)) for p in poly]
 for k in range(1,len(ids)-1):
  f=[ids[0],ids[k],ids[k+1]]
  if len(set(f))==3:b.faces[0].append(f)
p=b.x(0)+bo;t=b.t(0);x,y,z=p[t].mean(1).T
active=(abs(x)<1.215)&(y>.38)&(y<1.04)&(abs(z-np.array([skin(X,Y) for X,Y in zip(x,y)]))<.009)
b.faces[0]=t[~active].tolist()
cache={}
for tri in t[active]:
 polys=[[]]
 for k in tri:
  if k not in cache:cache[k]=data(0,b,k)
  polys[0].append(cache[k])
 for j,pl in enumerate(holes):
  if not polys:break
  if j<2 and (1-2*j)*p[tri,0].mean()>-.82:continue
  if j==3 and p[tri,1].min()>.57:continue
  if j!=3 and p[tri,1].max()<.635:continue
  new=[]
  for poly in polys:
   if any(all(fn(v)>0 for v in poly) for fn in pl):new.append(poly);continue
   outside,inside=partition(poly,pl);new.extend(outside)
  polys=new
 for poly in polys:emitpoly(poly)
# Curved shell and closed returns
g.faces=[[]];bar.faces=[[],[]]
xs=np.unique(np.r_[np.linspace(-1.128,1.128,145),[-.912,-.9,.9,.912]])
def profile(x):
 h=max(.001,top(x)-bottom(x));d=min(.012,h*.16);u=top(x);l=bottom(x)
 return [(l-.005,.004),(l-.002,-.003),(l+d*.2,-.006),(l+d,-.003),(l+1.5*d,.006),(l+h*.29,.013),(l+h*.52,.017),(u-h*.27,.012),(u-1.5*d,.005),(u-d,-.002),(u-.004,-.006),(u+.003,-.002),(u+.005,.005),(u+.005,.040),(l-.005,.040),(l-.005,.004)]
grid=np.array([[xyz(x,y,d) for y,d in profile(x)] for x in xs])
for i in range(15):
 ref=[0,-1,0] if i in [0,1,11,12] else [0,1,0] if i in [13,14] else [0,0,-1]
 if i==13:ref=[0,0,1]
 strip(g,0,grid[:,i:i+2],ref,105)
for s in [-1,1]:
 end=grid[0 if s<0 else -1]
 for k in range(1,len(end)-2):oriented(g,0,[vertex(g,0,p,[s,0,0]) for p in [end[0],end[k],end[k+1]]],[s,0,0])
# rolled upper lip and narrow polished lower edge, away from the optical guides
for i in [0,1]:
 lines=[]
 for x in xs:
  y=top(x) if not i else bottom(x)
  lines.append([xyz(x,y+v,d) for v,d in [(-.005,-.004),(-.003,-.008),(0,-.009),(.002,-.007),(.003,-.002)]])
 strip(bar,i,lines,[0,0,-1])
for t0 in [.24,.49,.74]:
 lines=[]
 for x in np.linspace(-.855,.855,89):
  y=bottom(x)+(top(x)-bottom(x))*t0
  lines.append([xyz(x,y+v,d) for v,d in [(-.009,.018),(-.004,.002),(.002,-.001),(.005,.002),(.008,.018)]])
 strip(g,0,lines,[0,0,-1],82)
# lens recesses, black inner walls and rear closure
for s in [-1,1]:
 center=np.array([1.04,.813])
 lines=[]
 for P,Q in zip(outline,np.roll(outline,-1,axis=0)):
  for t0 in np.arange(0,1,1/max(1,int(np.linalg.norm(P-Q)/.014))):
   pt=P+(Q-P)*t0
   lines.append([xyz(*((center+(pt-center)*scale)*[s,1]),d) for scale,d in [(1.025,.006),(1.012,-.002),(1,-.004),(.989,.002),(.989,.045),(.989,.207)]])
 lines.append(lines[0])
 for a0,a1 in zip(lines,lines[1:]):
  inward=np.r_[center*[s,1]-a0[2][:2],0]
  strip(b,1,[a0[:4],a1[:4]],[0,0,-1],70)
  strip(b,1,[a0[3:],a1[3:]],inward,45)
  oriented(b,1,[vertex(b,1,p,[0,0,-1],35) for p in [a0[-1],a1[-1],xyz(s*1.04,.813,.207)]],[0,0,-1])
# lower grille recessed mesh, retain the existing pattern
q=b.x(2)+bo
for k,(x,y,z) in enumerate(q):
 if y<.60:
  raw=bytearray(b.rows[2][k]);struct.pack_into('<f',raw,8,skin(x,y)+.039-bo[2]);b.rows[2][k]=raw
for k,(x,y,z) in enumerate(b.x(1)+bo):
 if abs(x)<.72 and y<.56:
  raw=bytearray(b.rows[1][k]);struct.pack_into('<f',raw,8,skin(x,y)+.009-bo[2]);b.rows[1][k]=raw
for fn,sign in [(low,1),(high,-1)]:
 strip(b,1,[[xyz(x,fn(x)+sign*v,d) for v,d in [(-.005,.004),(-.002,-.004),(.002,-.006),(.005,.001),(.007,.044)]] for x in np.linspace(-.825,.825,151)],[0,sign,-.2])
# deepen existing zigzag struts
from collections import Counter
edges=Counter()
for f0 in b.t(1):
 p=b.x(1)[f0]+bo
 if max(abs(p[:,0]))<.72 and max(p[:,1])<.56:
  for j in range(3):edges[tuple(sorted((f0[j-1],f0[j])))]+=1
for (j,k),count in edges.items():
 if count!=1:continue
 p,q=b.pos(1,j)+bo,b.pos(1,k)+bo
 N=np.cross(q-p,[0,0,1])
 if np.linalg.norm(N)<1e-8:continue
 strip(b,1,[[pt,pt+[0,0,.016]] for pt in [p,q]],N,76)
# fog surrounds only
for s in [-1,1]:
 p=b.x(1)+bo;ring=p[s*p[:,0]>1]
 lines=[]
 for pt in ring:
  delta=pt[:2]-[s*1.087,.512]
  lines.append([xyz(*(pt[:2]+unit(delta)*w),d) for w,d in [(-.002,-.008),(.001,-.014),(.004,-.015),(.008,-.010),(.013,-.003),(.016,.003)]])
 strip(b,1,lines+[lines[0]],[0,0,-1],92)
# painted curved side returns along the factory front edge
for s in [-1,1]:
 rows=[]
 edge=p0=b.x(0)+bo
 edge=edge[abs(edge[:,0]-s*1.243)<.00001];edge=edge[edge[:,1].argsort()]
 for x,y,z in edge:
  fac=np.interp(y,[.346,.5,.73,.95,1.2,1.35],[1.217,1.237,1.252,1.264,1.268,1.268])
  end=np.interp(y,[.346,.5,.73,.95,1.2,1.35],[-5.12,-5.202,-5.235,-5.236,-5.236,-5.236])
  line=[]
  for t0 in np.linspace(0,1,12):
   X=1.243+(fac-1.243)*t0+.013*sin(pi*t0)*(1-t0)**2
   Z=z+(end-z)*t0
   normal=unit([s,-.045,-((fac-1.243)+.013*(pi*cos(pi*t0)*(1-t0)**2-2*sin(pi*t0)*(1-t0)))/(end-z)])
   U=.9017-.05765*x-.005*x**7-s*(Z-z)*.077;V=.641-.1155*y
   raw=pack(b,0,np.array([s*X,y,Z])-bo,normal,[U*76.8,-12.8-4.43*y,U,V,U,.5+.5*V])
   line.append(b.add(0,raw))
  rows.append(line)
 for l,h in zip(rows,rows[1:]):
  for j in range(11):quad(b,0,[l[j],h[j],h[j+1],l[j+1]],[s,0,0])
for a in [g,bar,b]:save(a)
