from prepare_body_mesh import *
out10=Path("work/chrome");out10.mkdir()
sm=u/'vehicle/bus/man_lions_24/accessory/s_badge/standard_chrome.pmg'
rel='vehicle/bus/fusoace25/accessory/s_badge/standard_chrome.pmg'
body_mesh.out=out10
body_mesh.path=lambda q:rel if q==sm else path(q)
m=Edit(sm);m.faces[0]=[]

glyph={'F':['00066665151454531310'],'U':['06011050616656511116'],'S':['006064141565660603535101'],'O':['0110506165561605','11155551'],'A':['0026466050422210','233543'],'E':['000666651514545313116160'],'R':['000656656453436050331310','14155554']}
for s in [-1,1]:
 def pt(t,h,d,n,c):
  return m.add(0,pack(m,0,[s*(1.256-.059*h+d),h+2.231-2.156399,-3.991+t+3.3271658],n,[t,h],c))
 def face(points,n,c):
  js=[pt(*u,n,c) for u in points]
  for k in range(1,len(js)-1):tri(m,0,[js[0],js[k],js[k+1]],np.array(n))
 contour=[(0,-.038),(.493,-.033),(.501,-.028),(.484,-.016),(.428,.012),(.38,.031),(.342,.036),(0,.043)]
 def ring(d,k):return [(.23+(x-.23)*k,y*k,d) for x,y in contour]
 a1=ring(-.005,1);b1=ring(.008,1);c1=ring(.012,.96)
 face(c1,[s,.059,0],143)
 for a2,b2 in [(a1,b1),(b1,c1)]:
  for k in range(len(a2)):
   p1,p2=a2[k-1],a2[k];face([p1,p2,b2[k],b2[k-1]],unit(np.array([s*(.001 if a2==a1 else .04),p1[0]-p2[0],p2[1]-p1[1]])),126)
 for j,letter in enumerate('FUSOAERO'):

  loops=[np.array(list(map(int,st))).reshape(-1,2) for st in glyph[letter]]
  def point(x,y,d):
   return (.032+.042*(j if s<0 else 7-j)+(.015 if (j>=4 if s<0 else j<4) else 0)+.0054*(x+.20*y if s<0 else 6-x-.20*y),-.017+.0054*y,d)
  for h in range(6):
   lines=[]
   for loop in loops:
    for (x,y),(xx,yy) in zip(loop,np.roll(loop,-1,0)):
     if min(y,yy)<=h<max(y,yy):
      a=x+(h-y)*(xx-x)/(yy-y);b=a+(xx-x)/(yy-y)
      lines.append(((a+b)/2,a,b))
     edge=np.array([xx-x,yy-y])
     if h==0 and np.linalg.norm(edge)>0:
      face([point(x,y,.012),point(xx,yy,.012),point(xx,yy,.014),point(x,y,.014)],unit(np.array([s*.05,x-xx,-s*(yy-y)])),107)
   lines.sort()
   for (_,a,b),(_,c,d) in zip(lines[::2],lines[1::2]):
    face([point(a,h,.014),point(c,h,.014),point(d,h+1,.014),point(b,h+1,.014)],[s,.059,0],39)
import body_uv
body_uv.repair(m,0,body_uv.Atlas())
m.save()
shutil.copyfile(sm.with_suffix('.pmd'),(out10/rel).with_suffix('.pmd'))
q=root/'def/vehicle/bus/fusoace25/accessory/s_badge/standard_chrome.sii';d=q.read_bytes();assert d.count(b'/vehicle/bus/man_lions_24/')==1
dst=out10/path(q);dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(d.replace(b'/vehicle/bus/man_lions_24/',b'/vehicle/bus/fusoace25/'))

