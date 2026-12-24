from mask11 import *
cab=Edit(f)
from math import sqrt,exp,cos,sin,pi
off=dict(badge=(.976849,-5.684879),logo=(.711428,-5.691001),intake_cab=(.612518,-5.691001),intake_bar=(1.067674,-5.665009),wnd_frame=(1.240863,-5.61296),bumper=(.48025,-5.636184),light=(.7311,-5.6021))
def origin(n):return np.array([0,*off[n]])
def skin(x,y):
 a=abs(x)
 return -5.697+.058*a*a+.115*(a/1.2)**8+.115*max(0,y-.94)+.048*exp(-((y-.345)/.088)**2)
def paint(x,y):
 a=.90170-.05765*x-.005*x**7;b=.641-.1155*y
 return [a*76.8,-b*0+(-12.8-4.43*y),a,b,a,.5+b*.5]
def node(n,i,x,y,d=0,mode='',c=128):
 m=models[n];p=[x,y,skin(x,y)+d]-origin(n)
 normal=[(skin(x+.0001,y)-skin(x-.0001,y))*5000,(skin(x,y+.0001)-skin(x,y-.0001))*5000,-1]
 stride=m.parts[i][15]
 if stride==68:uv=paint(x,y)
 elif stride==60:uv=[(names.index(mode)+.5)/8+(4 if mode=='day' else int(x>0)),.5,.925,.395]
 else:uv=[.45+x*.1,.4-y*.1]
 return m.add(i,pack(m,i,p,normal,uv,c))
def poly(n,i,pts,d=0,mode='',c=128):
 m=models[n];ids=[node(n,i,*p[:2],d+(p[2] if len(p)>2 else 0),mode,c) for p in pts]
 for j in range(1,len(ids)-1):
  tri=[ids[0],ids[j],ids[j+1]];a,b,e=[m.pos(i,k) for k in tri];cross=np.cross(b-a,e-a)
  if abs(cross[2])>1e-10:m.faces[i].append(tri if cross[2]<0 else tri[::-1])
def strip(n,i,lines,d=0,mode='',c=128):
 for a,b in zip(lines,lines[1:]):poly(n,i,[a[0],a[1],b[1],b[0]],d,mode,c)
def band(n,i,pts,w,d=0,mode='',c=128):
 pts=np.array(pts,float);v1=np.gradient(pts,axis=0);v1=v1[:,::-1]*[-1,1];v1=v1/np.linalg.norm(v1,axis=1)[:,None]*w/2
 strip(n,i,list(zip(pts-v1,pts+v1)),d,mode,c)
def ring(x,y,w,h,r=.48,s=1,tilt=0):
 return [(s*(x+w/2*np.sign(cos(a))*abs(cos(a))**r),y+h/2*np.sign(sin(a))*abs(sin(a))**r+tilt*np.sign(cos(a))*abs(cos(a))**r) for a in np.linspace(0,2*pi,33)]
def clear(m,i):
 m.faces[i]=[]
def rec(m,i,k,p):
 b=bytearray(m.rows[i][k]);struct.pack_into('<3f',b,0,*p);m.rows[i][k]=b
b,w,l,g,t,e,o=[models[q] for q in ['bumper','wnd_frame','light','intake_cab','intake_bar','badge','logo']]
for m in [l,g,t,e,o]:
 for i in range(len(m.p)):clear(m,i)
# Existing corner returns stay at original side boundaries
for i in range(4):
 p=b.x(i)+origin('bumper');cent=p[b.t(i)].mean(1);keep=(abs(cent[:,0])>1.175)|(cent[:,2]>-5.31)
 b.faces[i]=b.t(i)[keep].tolist() if i==0 else []
 if i==0:
  for k,(x,y,z) in enumerate(p):
   if abs(x)<1.244 and z<-5.25:rec(b,i,k,[x,y,max(z,skin(x,y)+.025)]-origin('bumper'))
for i in [0,1]:
 p=w.x(i)+origin('wnd_frame')
 for k,(x,y,z) in enumerate(p):
  if y<1.34 and abs(x)<1.244:rec(w,i,k,[x,y,max(z,skin(x,y)+.022)]-origin('wnd_frame'))
# Reassign front roof trim triangles to factory paint
m=cab;i=7;faces=m.t(i);cent=m.x(i)[faces].mean(1)
sel=(cent[:,1]>3.09)&(cent[:,2]<-3.56)&(abs(cent[:,0])<1.195)
m.faces[i]=faces[~sel].tolist()
for face in faces[sel]:
 ids=[]
 for k in face:
  x,y,z=m.x(i)[k];a=(z+5.13)*.053+.011;b0=.51-x*.101
  ids.append(m.add(6,pack(m,6,[x,y,z],m.x(i,17)[k],[a*76.8,-b0*38.4,a,b0,a,.5+.5*b0])))
 m.faces[6].append(ids)
# plate mounting locator and registration locator
for j in [47,64]:
 pos=np.frombuffer(cab.loc,'f4',3,44*j+8);pos[:]+=[-.435,-.023,-.055]
cab.q=src/f.relative_to(root);cab.save()
# resurface central bumper and shape fog recesses
for s in (-1,1):
 lines=[]
 for a in np.linspace(0,1.243,96):
  x=s*a;top=1.269-.017*a*a+.106*max(0,(a-.978)/.265)**1.55
  bottom=.346+.014*a*a+.029*(a/1.243)**12
  line=[]
  for j in range(65):
   y=bottom+(top-bottom)*j/64
   r=(((a-1.087)/.096)**4+((y-.512-.16*(a-1.087))/.069)**4)**.25
   dep=.008*max(0,min(1,(.562-y)*80,(y-.415)*80,(.81-a)*50))+.020*max(0,min(1,(1.3-r)/.44))
   seam=abs(a-(.79+.47*(y-.93)))
   dep+=.003*max(0,1-seam/.012)
   line.append((x,y,dep))
  lines.append(line)
 for ll,rr in zip(lines,lines[1:]):strip('bumper',0,list(zip(ll,rr)))
 band('bumper',2,[(s*a,.93+(a-.79)/.47) for a in np.linspace(.79,.947,14)],.004,-.002)
 # upper grille
 xx=[0,.15,.32,.50,.61,.64,.66,.68,.71,.78,.90,1.03,1.12,1.17,1.19]
 yy=[.641,.644,.649,.655,.66,.665,.673,.694,.74,.758,.785,.81,.85,.919,.985]
 def upper(a):return .902+.086*(a/1.19)**2
 strip('intake_cab',0,[((s*a,y),(s*a,upper(a))) for a,y in zip(xx,yy)],-.006)
 band('intake_bar',0,[(s*a,upper(a)) for a in np.linspace(0,1.19,48)],.009,-.009)
 band('bumper',1,[(s*.705,.74),(s*.804,upper(.804))],.006,-.011)
 # intake below
 strip('bumper',2,[((s*a,y),(s*a,.558+.009*a*a)) for a,y in [(0,.414),(.17,.415),(.35,.417),(.5,.42),(.65,.423),(.71,.427),(.747,.436),(.775,.462),(.80,.504),(.825,.561)]],-.012,'',40)
 for j in range(3):
  for a in np.arange(.15,.742,.071):
   y=.441+j*.042
   if a>.704 and j==0:continue
   band('bumper',1,[(s*(a-.03),y+.014),(s*a,y+.014),(s*(a+.016),y-.006),(s*(a+.04),y-.006)],.006,-.016,'',75)
 poly('bumper',1,[(0,.414),(s*.134,.416),(s*.105,.554),(0,.554)],-.019)
 # fog bezel
 pts=ring(1.087,.512,.159,.096,.45,s,.014)
 poly('bumper',1,pts[:-1],.002)
 band('bumper',3,pts,.004,-.002)
for i in [4,5,6]:
 p=b.x(i)+origin('bumper')
 for k,(x,y,z) in enumerate(p):
  a=np.sign(x)*1.087+(x-np.sign(x)*1.121)*.94;h0=.512+(y-.47)*.82
  rec(b,i,k,[a,h0,skin(a,h0)-.017+(z+5.419)*.31]-origin('bumper'))
  if i==5:
   row0=bytearray(b.rows[i][k]);struct.pack_into('<2f',row0,44,int(x>0)+.6875,.5);b.rows[i][k]=row0
b.refs[5]=[lampref]

# blank destination plate on former badge material
white=mat(e.mat(0).replace('0.033105','0.860000').replace('eut2.dif.spec.weight.add.env.rfx','eut2.dif.spec.weight.add.env.rfx').replace('1.000000 , 1.000000 , 1.000000','0.760000 , 0.760000 , 0.760000').replace('env_factor : { 0.760000 , 0.760000 , 0.760000 }','env_factor : { 0.020000 , 0.020000 , 0.020000 }'))
e.refs[0]=[white]
strip('badge',0,[((x,.772-.082*max(0,1-(x/.407)**16)**.22), (x,.772+.082*max(0,1-(x/.407)**16)**.22)) for x in np.linspace(-.407,.407,57)],-.017,'',184)
# spaced chrome lettering
for x,letter in zip([.53,.177,-.177,-.53],'FUSO'):
 def stroke(p):band('logo',0,[(x-a*.054,1.014+h*.021) for a,h in p],.009,-.009)
 if letter=='F':stroke([(-.94,-1),(-.94,.95),(1,.95)]);stroke([(-.95,.05),(.71,.05)])
 if letter=='U':stroke([(-.91,1),(-.91,-.38),(-.8,-.77),(-.51,-.95),(.51,-.95),(.8,-.77),(.91,-.38),(.91,1)])
 if letter=='S':stroke([(.93,.95),(-.59,.95),(-.85,.77),(-.9,.44),(-.81,.14),(-.55,0),(.55,0),(.81,-.14),(.9,-.44),(.85,-.77),(.59,-.95),(-.94,-.95)])
 if letter=='O':band('logo',0,ring(x,1.014,.104,.04,.56),.009,-.009)
l.refs[0]=[lampref]
for s in [-1,1]:
 # reshape lens and black surround in matched longitudinal sections
 stations=[(.858,.65,.653),(.877,.654,.702),(.912,.66,.792),(.944,.665,.805),(1.034,.682,.834),(1.078,.69,.893),(1.125,.7,.963),(1.155,.718,.985),(1.178,.751,.99),(1.194,.807,.993),(1.205,.97,.995)]
 for i,dep in [(3,-.012),(1,-.044)]:
  strip('light',i,[((s*x,y),(s*x,z)) for x,y,z in stations],dep,'',44 if i==3 else 128)
 band('light',2,[(s*x,y) for x,y,z in stations],.005,-.019)
 for j,a in enumerate([.937,1.021,1.105]):
  y=.732+.014*j
  outer=ring(a,y,.081,.111,.39,s,.006)
  inner=ring(a,y+.005,.063,.082,.45,s,.005)
  strip('light',4,list(zip([(x,h,0) for x,h in outer],[(x,h,.009) for x,h in inner])),-.026,'',158)
  poly('light',3,inner[:-1],-.02,'',46)
  mode=['high','low_mid','low_outer'][j]
  poly('light',0,ring(a,y+.011,.059,.051,.42,s,.004)[:-1],-.03,mode)
  band('light',2,[(s*(a-.032),y+.032),(s*(a+.032),y+.036)],.009,-.031)
 # amber reflector and indicator
 poly('light',2,ring(1.164,.90,.066,.136,.64,s,.008)[:-1],-.022)
 poly('light',0,ring(1.164,.90,.048,.093,.74,s,.005)[:-1],-.031,'turn')
 poly('light',5 if s<0 else 6,ring(1.164,.90,.048,.093,.74,s,.005)[:-1],-.033,'turn')
 for pts in [[(.911,.798),(.953,.811),(1.003,.82),(1.061,.825),(1.121,.824),(1.16,.832),(1.187,.851)],[(1.008,.82),(1.042,.836),(1.068,.861),(1.097,.903),(1.126,.951),(1.143,.974)]]:
  line=[(s*x,y) for x,y in pts]
  band('intake_bar',1,line,.029,-.034)
  band('light',0,line,.012,-.039,'day')
 for j,(a,y) in enumerate([(1.164,.9),(.937,.743),(1.065,.764)]):
  struct.pack_into('<3f',l.loc,(2*j+int(s>0))*44+8,*([s*a,y,skin(a,y)-.048]-origin('light')))
for name,m in models.items():
 orig=m.md
 m.save()
 if name=='light':
  q=m.q;raw=bytearray(q.read_bytes());raw[112:184]=m.d[112:184]
  for idx,part in enumerate(m.p):struct.pack_into('<i',raw,m.h[21]+100*idx+16,part[4]);q.write_bytes(raw)
  # five materials for seven pieces
  md=bytearray(orig);ref=materialref(m,0).encode();assert len(ref)==len(lampref);q.with_suffix('.pmd').write_bytes(md.replace(ref,lampref.encode()))





