import sys,os
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parent))
from rim import *
import bpy
from mathutils import Vector,geometry
r=M(root/q.relative_to(os.environ['S11']))
bpy.ops.wm.read_factory_settings(use_empty=True)
def material(name,col):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);return m
white=material('White paint',(.91,.93,.96));dark=material('Recess',(.007,.009,.012));blade=material('Slats',(.062,.075,.086))
def mesh(name,P,F,mat,N=None,U=None,C=None):
 m=bpy.data.meshes.new(name);m.from_pydata([(a,-d,b) for a,b,d in P],[],F);m.update()
 o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o);m.materials.append(mat)
 if N is not None:
  for f in m.polygons:f.use_smooth=True
  m.use_auto_smooth=True;m.normals_split_custom_set_from_vertices([(a,-d,b) for a,b,d in N])
 if U is not None:
  ids=np.array(F).flatten()
  for j in range(3):
   layer=m.uv_layers.new(name='UV%d'%j);v=np.array(U)[ids,2*j:2*j+2].copy();v[:,1]=1-v[:,1];layer.data.foreach_set('uv',v.astype('f').ravel())
  layer=m.color_attributes.new(name='AO',type='BYTE_COLOR',domain='POINT')
  for a,b in zip(layer.data,C):a.color_srgb=(b/255,)*3+(1,)
 return o
P=list(p);N=list(n);U=list(c.x(6,18,6));C=list(np.ndarray((len(p),),'u1',c.d,c.p[6,19],(68,)))
D=[];B=[]
def quad(dst,*v):dst.append(v)
def surface(g,holes=[],lower=False):
 s=int(np.sign(p[g[0],0]));g=list(g)
 A=np.c_[p[g,1:],np.ones(len(g))];fit=np.linalg.lstsq(A,np.array(U)[g],rcond=None)[0]
 def sample(h,z,d=0):
  if lower:
   order=sorted(g,key=lambda i:p[i,1]);H=p[order,1]
   X=np.interp(h,H,abs(p[order,0]));ny=np.interp(h,H,n[order,1])
  else:
   # original upper side triangles
   for f in t[left]:
    w=np.linalg.solve(np.vstack([p[f,1:].T,np.ones(3)]),[h,z,1])
    if min(w)>-1e-5:break
   assert min(w)>-1e-5
   X=abs(w@p[f,0]);ny=w@n[f,1]
  return [s*(X-d),h,z],[s*np.sqrt(1-ny*ny),ny,0]
 ids=g.copy();rings=[list(range(len(g)))]
 for ring in holes:
  rr=[];back=[]
  for h,z in ring:
   v,no=sample(h,z);rr.append(len(ids));ids.append(len(P));P.append(v);N.append(no);U.append([h,z,1]@fit);C.append(120 if lower else 125)
   back.append(sample(h,z,.032 if lower else .012)[0])
  rings.append(rr)
  for j,k in enumerate(rr):
   quad(D,P[ids[rr[j-1]]],P[ids[k]],back[j],back[j-1])
  for j in range(1,len(rr)-1):
   if lower:break
   D.append((back[0],back[j],back[j+1]))
  if lower:
   for i in range(len(rr)//2-1):quad(D,back[i],back[i+1],back[-2-i],back[-1-i])
 pts=[Vector((float(P[i][1])*3,float(P[i][2]))) for i in ids]
 for ring in rings:
  if sum(pts[a].x*pts[b].y-pts[b].x*pts[a].y for a,b in zip(ring,ring[1:]+ring[:1]))<0:ring.reverse()
 v,e,fs,orig,_,regions=geometry.delaunay_2d_cdt(pts,[],rings,0,1e-7)
 out=[]
 for f,reg in zip(fs,regions):
  if reg!=[0]:continue
  a,b,d=[ids[orig[i][0]] for i in f];out.append([a,b,d] if s>0 else [a,d,b])
 print('panel',s,lower,len(g),len(out),flush=True)
 print(len(v),len(ids),len(regions),flush=True);assert len(out)==len(ids)+2*len(holes)-2
 return out,sample
F=[]
for loop in loops():
 g=loop[:-1];s=np.sign(p[g[0],0]);holes=[]
 if s>0:
  for lo,hi,count in [(.612,.877,18),(.901,1.211,21)]:
   heights=np.linspace(lo,hi,4)
   holes.append([(h,4.64) for h in heights]+[(h,5.676) for h in heights[::-1]])
 out,fn=surface(g,holes,True);F+=out
 if s>0:
  for lo,hi,count in [(.612,.877,18),(.901,1.211,21)]:
   for h in np.linspace(lo+.008,hi-.008,count):
    line=[(.006,.016),(.002,.002),(-.001,.002),(-.006,.016)]
    for (a,b),(j,k) in zip(line,line[1:]):
     quad(B,fn(h+a,4.64,b)[0],fn(h+a,5.676,b)[0],fn(h+j,5.676,k)[0],fn(h+j,4.64,k)[0])
K=(p[:,0]>1.25)&(p[:,2]>5.74)&(p[:,2]<5.94)&(p[:,1]>1.49)&(p[:,1]<2)
g=np.where(K)[0];g=g[np.unique(p[g],axis=0,return_index=True)[1]]
g=sorted(g,key=lambda i:np.arctan2(p[i,1]-1.74,p[i,2]-5.845))
F+=surface(g)[0]
left=(x< -1.25)&(y>1.47)&(y<1.967)&(z>5.665)&(z<6.10)&(p[t,1].max(1)<2.07)
g=np.unique(t[left]);g=sorted(g,key=lambda i:np.arctan2(p[i,1]-1.735,p[i,2]-5.89))
holes=[]
for row in range(11):
 h=1.557+.0172*row
 for j in range(6+row%2):
  z=5.906+(j-(5+row%2)/2)*.046
  holes.append([(h+a,z+b) for a,b in [(-.0058,-.016),(-.0058,.016),(-.003,.020),(.003,.020),(.0058,.016),(.0058,-.016),(.003,-.020),(-.003,-.020)]])
F+=surface(g,holes)[0]
new=len(F);F+=t[~(drop|left),::-1].tolist()
ids,idx=np.unique(F,return_inverse=True)
shell=mesh('06 | MAN paint',np.array(P)[ids],idx.reshape(-1,3).tolist(),white,np.array(N)[ids],np.array(U)[ids],np.array(C)[ids])
for f in shell.data.polygons:f.select=f.index<new
for label,arr,mat in [('14 | cavities',D,dark),('14 | louvres',B,blade)]:
 pts=[];faces=[]
 for v in arr:faces.append(list(range(len(pts),len(pts)+len(v))));pts.extend(v)
 mesh(label,pts,faces,mat)
for i in [0,2,7,8,10,11,12,13,15,17,27]:
 a=r.x(i);f=r.t(i);X,Y,Z=a[f].mean(1).T;f=f[(Z>3.7)&(Y<2.65)&(abs(X)>1.08)]
 if len(f):
  ids,j=np.unique(f,return_inverse=True);mesh('Context %d'%i,a[ids],j.reshape(-1,3)[:,::-1].tolist(),material(str(i),{13:(.034,.054,.075),12:(.56,.21,.04),2:(.15,.17,.18),8:(.055,.063,.07)}.get(i,(.026,.03,.035))))
bpy.context.view_layer.objects.active=shell
shell.select_set(True)
from rim import *
from stage import unit
f=root/q.relative_to(os.environ['S11']);r=Edit(f);old=Edit(q)
m=bpy.data.objects['06 | MAN paint'].data
def xyz(v):return np.array([v[0],v[2],-v[1]],'f')
left=(x< -1.25)&(y>1.47)&(y<1.967)&(z>5.665)&(z<6.10)&(p[t,1].max(1)<2.07)
K=(p[:,0]>1.25)&(p[:,2]>5.74)&(p[:,2]<5.94)&(p[:,1]>1.49)&(p[:,1]<2)
g=np.where(K)[0];g=g[np.unique(p[g],axis=0,return_index=True)[1]]
ids=np.unique(np.r_[t[~(drop|left)].flatten(),g,t[left].flatten(),np.concatenate(list(loops()))])
vs=np.array([xyz(v.co) for v in m.vertices])
assert np.array_equal(vs[:len(ids)],p[ids])
r.rows[6]=[old.rows[6][i] for i in ids]
m.calc_normals_split()
loops={l.vertex_index:l for l in m.loops}
for k in range(len(ids),len(vs)):
 l=loops[k];normal=unit(xyz(l.normal));tan=unit(np.cross(normal,[0,1,0]))*np.sign(normal[0])
 uv=[]
 for layer in m.uv_layers:
  a,b=layer.data[l.index].uv;uv.extend([a,1-b])
 ao=round(m.color_attributes['AO'].data[k].color_srgb[0]*255)
 r.rows[6].append(struct.pack('<10f4B6f',*vs[k],*normal,*tan,-1,ao,ao,ao,255,*uv))
r.faces[6]=[list(poly.vertices)[::-1] for poly in m.polygons]
assert np.array_equal(ids[np.array(r.faces[6][-len(t[~(drop|left)]):])],t[~(drop|left)])
r.rows[14]=[];r.faces[14]=[]
for name in ['14 | cavities','14 | louvres']:
 me=bpy.data.objects[name].data
 for face in me.polygons:
  nn=unit(xyz(face.normal));col=([125,98,57][face.index%3] if 'louvres' in name else (31 if abs(nn[0])>.9 else 62))
  ix=[r.add(14,struct.pack('<6f4B2f',*xyz(me.vertices[k].co),*nn,col,col,col,255,.5,.5)) for k in face.vertices]
  for j in range(1,len(ix)-1):r.faces[14].append([ix[j+1],ix[j],ix[0]])
r.save()
dest=out/path(f)
dest.with_suffix('.pmd').write_bytes(r.md)
a=Edit(dest);src=Edit(f)
for i in range(len(a.p)):
 if i not in [6,14]:assert a.rows[i]==src.rows[i] and a.faces[i]==src.faces[i],i
 assert a.t(i).max()<len(a.rows[i]) and np.isfinite(a.x(i)).all()
assert np.array_equal(a.x(6),vs)
assert a.d[:a.h[21]]==src.d[:src.h[21]] or a.d[112:a.h[21]]==src.d[112:src.h[21]]
for i in [6,14]:
 print('result',i,len(a.rows[i]),len(a.faces[i]),np.min(np.linalg.norm(a.x(i,17),axis=1)))
assert f.read_bytes()==src.d
print('OK',path(f))

