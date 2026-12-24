from context import stage_input
stage_input(7)
from fit_door_seams import *
def clip(m,i,off,bounds):
 lo,hi=np.array(bounds)-off
 t=m.t(i);x=m.x(i)[t];sel=(x.max(1)>lo).all(1)&(x.min(1)<hi).all(1)
 m.faces[i]=t[~sel].tolist()
 for face in t[sel]:
  poly=[data(i,m,j) for j in face]
  parts,inner=partition(poly,[fn for ax in [2,0,1] for fn in [lambda z,a=ax:lo[a]-z[a],lambda z,a=ax:z[a]-hi[a]]])
  if len(inner)<3:m.faces[i].append(face.tolist());continue
  for piece in parts:emit(m,i,piece,lambda z:row(i,m,z))
def fill(m,i,off,verts,n):
 p=m.x(i)+off;n=np.array(n,dtype=float)
 ids=[]
 for x,y,z in verts:
  v0=np.array([x,y,z])
  near=np.linalg.norm(p-v0,axis=1)
  k=np.argmin(near+np.maximum(0,1-m.x(i,17)@n)*.2)
  if m.p[i,18]<0:uv=[]
  else:
   if not ids:uv0=m.x(i,18,2)[k];origin=v0
   uv=uv0+[(z-origin[2])*1.3,((x-origin[0]) if n[1] else (origin[1]-y))*1.3]
  b=bytearray(m.rows[i][k]);struct.pack_into('<6f',b,0,*(v0-off),*n)
  if m.p[i,21]>=0:struct.pack_into('<4f',b,24,0,0,1,1)
  if len(uv):struct.pack_into('<2f',b,m.p[i,18]-m.p[i,16],*uv)
  ids.append(m.add(i,b))
 quad(m,i,ids,n)
def floors():
 for q,o in [(inter,extoff),(inside,intoff)]:
  m=Edit(q)
  if q==inter:
   for i in (1,3,4):
    clip(m,i,o,[[-1.28,.27,.35],[-.128,1.515,1.335]])
   for i,y in [(1,1.507),(3,1.502),(4,1.507)]:
    fill(m,i,o,[[-1.218,y,.35],[-.128,y,.35],[-.128,y,1.335],[-1.218,y,1.335]],[0,1,0])
   # inside face of the closed painted panel
   fill(m,1,o,[[-1.218,1.507,.35],[-1.218,1.507,1.335],[-1.20,2.216,1.335],[-1.20,2.216,.35]],[1,0,0])
  else:
   for i in (2,5,7,8,9,10):
    clip(m,i,o,[[-1.19,.28,.374],[-.142,1.514,1.34]])
   fill(m,9,o,[[-1.21,1.507,.374],[-.142,1.507,.374],[-.142,1.507,1.34],[-1.21,1.507,1.34]],[0,1,0])
   carve(m,16,lambda x,c:(c[:,2]>10.5)&(abs(c[:,0]+.685)<.05)&(c[:,1]>.84))
  save(m)
def defs():
 base=root/'def/vehicle/bus/fusoace25'
 for q in [base/'cabin/121h4.sii',base/'data.sii',base/'accessory/r_badge/standard_chrome.sii',root/'def/vehicle/bus_dealer/man/fusoace25_121h4_440.sii',root/'def/vehicle/bus_desktop/fusoace25.sii']:
  d=q.read_bytes()
  if q.name=='121h4.sii':
   assert d.count(b'doors: 2')==1;new=d.replace(b'doors: 2',b'doors: 1')
  elif q.name=='data.sii':new=b''.join(l for l in d.splitlines(True) if b'/accessory/r_badge/' not in l)
  elif q.name=='standard_chrome.sii':
   new=d[:d.index(b'\tname:')]+b'\texterior_model: "/vehicle/bus/fusoace25/accessory/int_display/empty_uk.pmd"\n}\n}\n'
  else:
   new=re.sub(rb'(?m)^[ \t]*accessories\[\]: \.r_badge[ \t]*\r?\n',b'',d)
   new=re.sub(rb'vehicle_addon_accessory\s*:\s*\.r_badge\s*\{[^}]+\}',b'',new)
   assert b'r_badge' not in new
  assert d!=new
  put(path(q),new)
if __name__=='__main__':floors();defs()
