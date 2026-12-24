import bpy as b,numpy as np,sys,json,os,struct
from math import *
from mathutils import Vector
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from rtbase import u,M,groups
base=u/'vehicle/truck/renault_t/accessory'
m=M(base/'f_light_chs/stock_evo.pmg')
def ref(m,i):
 p=struct.unpack_from('<i',m.md,56)[0];return m.md[struct.unpack_from('<i',m.md,p+4*m.p[i,4])[0]:].split(bytes(1))[0].decode()
preview=False
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
sc.render.engine='CYCLES';sc.cycles.samples=10 if preview else 36
sc.cycles.use_denoising=True;sc.cycles.max_bounces=6;sc.cycles.transparent_max_bounces=12
sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='Filmic';sc.view_settings.look='Medium High Contrast'
sc.render.film_transparent=False
sc.world=b.data.worlds.new('Light booth');sc.world.use_nodes=True
tree=sc.world.node_tree;nodes=tree.nodes;link=tree.links.new
def connect(a,k,c,j):link(a.outputs[k],c.inputs[j])
env=nodes.new('ShaderNodeTexEnvironment');env.image=b.data.images.load(str(Path(b.app.binary_path).parent/'3.6/datafiles/studiolights/world/studio.exr'))
bg=nodes.get('Background');connect(env,0,bg,0);bg.inputs[1].default_value=.55
mix=nodes.new('ShaderNodeMixShader');sky=nodes.new('ShaderNodeBackground');sky.inputs[0].default_value=(.037,.048,.067,1)
connect(nodes.new('ShaderNodeLightPath'),0,mix,0);connect(bg,0,mix,1);connect(sky,0,mix,2);connect(mix,0,nodes.get('World Output'),0)
mats=[(u/ref(m,i)[1:]).read_text() for i in range(8)]
def mat(name,c,metal=0,r=.25,src=None,lum=0):
 m=b.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1)
 sh=m.node_tree.nodes.get('Principled BSDF')
 for k,v in [('Base Color',(*c,1)),('Metallic',metal),('Roughness',r),('Emission',(*c,1)),('Emission Strength',lum)]:sh.inputs[k].default_value=v
 if src!=None:m['SCS_source']=mats[src]
 return m
glass=mat('Clear cover | SCS glass',(.48,.54,.60),.46,.075,1)
t=glass.node_tree;sh=t.nodes.get('Principled BSDF');tr=t.nodes.new('ShaderNodeBsdfTransparent');mix=t.nodes.new('ShaderNodeMixShader')
fr=t.nodes.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.235
for a,c,i in [(fr,mix,0),(tr,mix,1),(sh,mix,2),(mix,t.nodes.get('Material Output'),0)]:t.links.new(a.outputs[0],c.inputs[i])
glass.blend_method='BLEND'
def xyz(p,i,name):
 a,y,z=(p*[-1000,1000,1000]).T
 h=y-.249*(a-760);t=(a-760)/360
 X=12+.84*(a-760)+.27*(h+85)-.75*np.maximum(a-1060,0)
 X-=.12*np.maximum(h-20,0)*np.clip((a-870)/200,0,1)
 w=np.clip((a-884)/162,0,1)
 Y=321-.158*(a-760)-1.26*(h+90)-np.maximum(h-9,0)*(1.07*w-.94)
 Y-=.19*np.maximum(0,10-h)
 Y+=.28*np.maximum(0,8-h)
 Y-=.9*np.maximum(0,-92-h) if i==6 else 0
 Z=(z-.00088*(a-768)**2-54)*.78
 if i in [1,5] and len(p)==32:
  X=281+1.29*(y-114)+.1*(a-1150)
  Y=88-(a-1150)*.74
  Z=(z-340)*.46+49
  X-=5;Y+=11
 if len(p) in (70,76):
  Y=194-.094*(a-760)-.54*(h+2)-7*np.sin((a-740)/362*pi)
  X=44+.665*(a-760)+.14*h
  Z=20+.31*(z-.00087*(a-770)**2-55)
 if name=='Rise':
  r=(a-740)/362
  X=140+123*r-.235*(h-9)*np.clip(r*7,.18,1)+8*r*(1-r)
  Y=167-114*r-.28*(h-9)*np.clip(r*7,.18,1)+9*r*(1-r)
  Z=18+27*r+.13*(z-.00087*(a-775)**2-60)
 if i==6:
  X+=np.maximum(0,775-a)*.64
  Y-=np.maximum(Y-259,0)*.237
 if i in [0,6,7]:
  X-=np.maximum(0,(Y-229)/65)**3*np.maximum(0,X-227)*.16
  Y+=np.clip((74-Y)/65,0,1)*(np.maximum(0,X-267)*.32)
  X-=np.maximum(0,a-1110)*.22
  if i==0:Y-=np.maximum(0,Y-248)*.075
  X-=np.clip((156-Y)/80,0,1)*np.maximum(0,1-abs(X-222)/86)*25
 if i in [0,6,7]:
  X-=.21*np.maximum(0,X-283)*np.clip((85-Y)/48,0,1)
  Y+=.55*np.maximum(0,31-Y)
 Y-=.212*np.maximum(0,Y-204)
 X-=.0011*np.maximum(0,Y-184)**2*np.clip((X-190)/80,0,1)
 return np.stack([(X-165)*.00116,(Z+X**2*.00076-59)*.00116,(170-Y)*.00116],1)-[0,0,0]

def obj(i,g,name,lum):
 t=m.t(i);t=t[np.isin(t[:,0],g)];idx=np.full(m.p[i,1],-1);idx[g]=np.arange(len(g))
 v=xyz(m.x(i)[g],i,name);me=b.data.meshes.new(name);me.from_pydata(v.tolist(),[],idx[t[:,::-1]].tolist());me.update()
 o=b.data.objects.new(name,me);sc.collection.objects.link(o)
 o['source']='renault_t/accessory/f_light_chs/stock_evo';o['part']=i
 for k in range(m.p[i,3]):
  uv=me.uv_layers.new(name='SCS UV '+str(k));a=m.x(i,18,2*m.p[i,3])[g,2*k:2*k+2].copy();a[:,1]=1-a[:,1];uv.data.foreach_set('uv',a[idx[t[:,::-1]]].astype('f').ravel())
 if i==0:me.materials.append(glass);o.visible_shadow=False
 else:
  ma=mat(name,(.6,.62,.64),.58 if i==5 else .33,.19 if i!=6 else .36,i);me.materials.append(ma)
  tr=ma.node_tree;sh=tr.nodes.get('Principled BSDF')
  def tex(n):
   t=tr.nodes.new('ShaderNodeTexImage');t.image=b.data.images.load(str((base.parent/(n+'.dds')).resolve()),check_existing=True);return t
  tex0=tex('lights_color_m' if i<6 else 'paint_color_m')
  tr.links.new(tex0.outputs[0],sh.inputs['Base Color'])
  if i==5:
   mask=tex('lights_mask_m');mask.image.colorspace_settings.name='Non-Color'
   sep=tr.nodes.new('ShaderNodeSeparateRGB');tr.links.new(mask.outputs[0],sep.inputs[0])
   sh.inputs['Emission'].default_value=(1,.25,.025,1) if len(g)==32 else (.8,.92,1,1)
   mul=tr.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=lum
   tr.links.new(sep.outputs[{32:0,70:2,243:2,254:1}[len(g)]],mul.inputs[0]);tr.links.new(mul.outputs[0],sh.inputs['Emission Strength'])
 me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
 if i==5 and len(g)==32:
   tint=tr.nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=.91;tint.inputs[2].default_value=(1,.31,.056,1);tr.links.new(tex0.outputs[0],tint.inputs[1]);tr.links.new(tint.outputs[0],sh.inputs[0])
 if i in [1,2]:o.hide_render=True;o.hide_set(True)
for i in (0,1,2,5,6,7):
 for g in groups(m,i):
  if m.x(i)[g,0].mean()<0:obj(i,g,str(i)+'_'+str(len(g)),4 if len(g)==70 else .44 if len(g)==32 else 0)
def group(n):
 global coll
 coll=b.data.collections.new(n);sc.collection.children.link(coll)
obj(5,next(g for g in groups(m,5) if len(g)==70 and m.x(5)[g,0].mean()<0),'Rise',5)
group('06  |  Studio')
def point(o,p):
 o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def area(pos,w,h,pow):
 d=b.data.lights.new('Softbox','AREA');d.energy=pow;d.shape='RECTANGLE';d.size=w;d.size_y=h
 o=b.data.objects.new('Softbox',d);coll.objects.link(o);o.location=pos;point(o,(0,0,0))
area((-.36,-.55,.54),.46,.08,7)
area((.48,-.08,.2),.13,.63,4)
area((0,-.42,-.41),.43,.045,2)
def cam(name,deg,el):
 d=b.data.cameras.new(name);d.type='ORTHO';d.clip_start=.01
 o=b.data.objects.new(name,d);coll.objects.link(o)
 v=Vector((sin(radians(deg)),-cos(radians(deg)),sin(radians(el)))).normalized();o.location=v*2;point(o,(0,0,0));b.context.view_layer.update()
 verts=[o.matrix_world.inverted()@p.co for ob in sc.objects if ob.type=='MESH' for p in ob.data.vertices]
 lo=np.min(verts,axis=0);hi=np.max(verts,axis=0);mid=(lo+hi)/2
 o.location+=o.rotation_euler.to_matrix()@Vector((mid[0],mid[1],0))
 d.ortho_scale=max(hi-lo) *1.13 if deg==0 else max((hi-lo)[:2])*1.13
 return o
cams=[cam('Front',0,0),cam('Quarter',42,9),cam('Side',90,0)]
sc.camera=cams[0]
sc.render.resolution_x=sc.render.resolution_y=500 if preview else 1200

import bpy,bmesh,os
from mathutils import Vector
s=bpy.context.scene
O=bpy.data.objects
c=O['Front'];s.camera=c
k=c.data.ortho_scale/940
def pos(x,z,d=0):return Vector((c.location.x+(x-470)*k,d,c.location.z+(470-z)*k))
lens=O['0_256']
def depth(v):
 h,p,*_=lens.ray_cast(lens.matrix_world.inverted()@Vector((v.x,-1,v.z)),(0,1,0))
 return (lens.matrix_world@p).y if h else .34*v.x+.009
for n in ['5_70','Rise','2_76']:
 O[n].hide_render=True;O[n].hide_set(True)
def mat(n,col,met,rough):
 m=bpy.data.materials.new(n);m.use_nodes=True
 a=m.node_tree.nodes['Principled BSDF'].inputs
 a['Base Color'].default_value=(*col,1);a['Metallic'].default_value=met;a['Roughness'].default_value=rough
 return m
black=mat('Recess',(.009,.012,.017),.34,.31)
metal=mat('Polished surround',(.48,.54,.62),.94,.17)
opal=mat('Optical guide',(.47,.57,.63),.16,.24)
a=opal.node_tree.nodes['Principled BSDF'].inputs
a['Emission'].default_value=(.77,.92,1,1)
a['Clearcoat'].default_value=.38
def solid(name,pts,d,t,r,m):
 b=bmesh.new()
 f=b.faces.new([b.verts.new(pos(*p)) for p in pts])
 ret=bmesh.ops.extrude_face_region(b,geom=[f])
 for v in ret['geom']:
  if isinstance(v,bmesh.types.BMVert):v.co.y+=t
 bmesh.ops.recalc_face_normals(b,faces=list(b.faces))
 if r:bmesh.ops.bevel(b,geom=list(b.edges),offset=r,segments=4,affect='EDGES',clamp_overlap=True)
 for axis in [0,2]:
  no=Vector();no[axis]=1
  for i in range(-17,18):
   bmesh.ops.bisect_plane(b,geom=list(b.verts)+list(b.edges)+list(b.faces),dist=.000001,plane_co=no*i*.01,plane_no=no)
 for v in b.verts:v.co.y+=depth(v.co)+d
 bmesh.ops.triangulate(b,faces=list(b.faces))
 # Sort triangles and vertex incidence before computing split normals.
 def key(v):return tuple(round(float(c),7)+0. for c in v.co)
 order=sorted(b.verts,key=key)
 ids={v:i for i,v in enumerate(order)}
 assert len(set(map(key,order)))==len(order)
 def ring(f):
  a=tuple(ids[v] for v in f.verts)
  return min(a,a[1:]+a[:1],a[2:]+a[:2])
 mesh=bpy.data.meshes.new(name)
 mesh.from_pydata([key(v) for v in order],[],sorted(map(ring,b.faces)))
 b.free();mesh.update()
 o=bpy.data.objects.new(name,mesh);s.collection.objects.link(o);mesh.materials.append(m)
 for f in mesh.polygons:f.use_smooth=True
 # export uses unmodified mesh
 return o
solid('Inner dark housing',[(151,484),(450,427),(560,333),(705,202),(812,138),(810,384),(777,489),(747,563),(308,602),(142,589)],.046,.009,0,black)
solid('Y reflector',[(149,542),(177,488),(208,477),(374,440),(420,425),(460,405),(492,378),(675,193),(707,167),(747,147),(809,133),(776,164),(740,189),(716,218),(537,418),(683,416),(738,411),(776,399),(806,374),(800,408),(782,439),(754,458),(707,469),(505,475),(456,479),(222,531)],.009,.009,.002,metal)
guide=solid('fusoace25 DRL Y',[(165,531),(190,499),(215,490),(379,452),(424,438),(467,416),(501,387),(684,201),(716,175),(749,158),(784,148),(751,171),(723,197),(709,214),(525,416),(521,425),(526,431),(681,429),(740,423),(782,408),(795,395),(784,422),(766,440),(741,451),(705,456),(504,462),(451,467),(218,519)],.003,.011,.0026,opal)
# Transfer two donor UV sets by nearest surface, retaining donor meshes for export preparation
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
src=[]
for n in ['5_70','Rise']:
 o=O[n];q=[o.matrix_world@v.co for v in o.data.vertices];fs=[list(f.vertices) for f in o.data.polygons]
 src.append((BVHTree.FromPolygons(q,fs),o,q))
g=guide.data
uv=[g.uv_layers.new(name='SCS UV '+str(j)) for j in range(2)]
for l in g.loops:
 v=g.vertices[l.vertex_index].co
 p,_,idx,dist,o,q=min([(*tree.find_nearest(v),o,q) for tree,o,q in src],key=lambda a:a[3])
 f=o.data.polygons[idx];w=poly_3d_calc([q[i] for i in f.vertices],p)
 for j in range(2):uv[j].data[l.index].uv=sum((o.data.uv_layers[j].data[i].uv*t for i,t in zip(f.loop_indices,w)),Vector((0,0)))
s.render.resolution_x=s.render.resolution_y=940
s.render.image_settings.file_format='PNG'
s.cycles.samples=12;s.cycles.use_denoising=True;s.cycles.device='CPU'

import bpy,sys,os,math

from rtbase import *
from mathutils import Vector
from math import sin,cos,pi
O=bpy.data.objects
for o in O:
 if o.type=='MESH':o.modifiers.clear()
# Keep MAN part/variant and flare names, switch material slots to Renault layouts
m.rows=[[] for i in range(7)];m.faces=[[] for i in range(7)]
for j,i in enumerate([5,0,6,7,5,5,5]):
 m.parts[j]=r.p[i].copy();m.parts[j][4]=j if j<5 else 0
 m.refs[j]=[materialref(r,r.p[i,4])]
lamp=r.mat(1)
for a,b in [('lights_color_m','face_base'),('lights_mask_m','face_mask')]:
 lamp=lamp.replace('/vehicle/truck/renault_t/'+a,'/'+rel.parent.as_posix()+'/'+b)
import hashlib
h=hashlib.sha256(lamp.encode()).hexdigest()[:16]
key='automat/'+h[:2]+'/'+h+'.mat';put(key,lamp.encode());m.refs[0]=['/'+key]
def lens(x,z):
 hit,p,*_=O['0_256'].ray_cast(Vector((x,-1,z)),(0,1,0))
 return p.y if hit else .054+(x-.13)
# Turn signal reflector with stepped facets, socket and rounded amber bulb
def lathe(name,profile,N=32,facet=False):
 vs=[];fs=[]
 for j,(radius,d) in enumerate(profile):
  for k in range(N):
   a=k*2*pi/N;dx=radius*cos(a);z=.092+radius*sin(a)*(1.26 if facet else 1)
   x=.13+dx*.76+(z-.092)*.14
   vs.append((x,lens(x,z)+d+(.0008*(k%2) if facet else 0),z))
   if j:
    i=(j-1)*N+k;t=(j-1)*N+(k+1)%N
    fs.append((i,i+N,t+N,t))
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
 for f0 in me.polygons:f0.use_smooth=not facet
 ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob)
lathe('Cup',[(.0002,.034),(.010,.034),(.012,.028),(.014,.028),(.015,.031),(.019,.025),(.022,.019),(.025,.011),(.026,.006),(.029,.006),(.029,.018)],40,True)
lathe('Bulb',[(.0001,.004),(.004,.0048),(.008,.008),(.010,.013),(.010,.019),(.008,.024),(.007,.03),(.0001,.032)])
lathe('Filament',[(.0001,.0035),(.003,.0037),(.005,.0046),(.007,.0059)])
origin=np.array([1.042,.09,-.034])
def transform(v,s):
 x,y,z=v;return np.array([s*x,z,y])
def export(name,j,s,cell=None):
 ob=O[name];me=ob.data;me.calc_loop_triangles();me.calc_normals_split()
 for tri in me.loop_triangles:
  face=[]
  for k in tri.loops:
   l=me.loops[k];p=transform(me.vertices[l.vertex_index].co,s)+origin*[s,1,1]
   n=transform(l.normal,s)
   if cell!=None:
    a=(cell+.5)/8+(4 if cell==4 else int(s>0) if cell==3 else 0)
    uv=[a,.5,a,.5]
   else:
    uv=[]
    for layer in me.uv_layers:
     a,b=layer.data[k].uv
     if uv and s>0 and a<1:a+=1
     uv.extend([a,1-b])
   raw=struct.pack('<6f4B%df'%len(uv),*p,*n,128,128,128,255,*uv)
   assert len(raw)==m.parts[j][15]
   face.append(m.add(j,raw))
  if len(set(face))==3:m.faces[j].append(face[::-1] if s<0 else face)
for s in (-1,1):
 for n,j in [('0_256',1),('6_4',2),('6_32',2),('6_74',2),('7_391',3),('5_243',4),('5_254',4)]:export(n,j,s)
 for n,c in [('Y reflector',7),('Inner dark housing',6),('fusoace25 DRL Y',4),('Cup',7),('Bulb',3)]:export(n,0,s,c)
 export('Filament',5+int(s>0),s,3)
 for j,(x,z) in enumerate([(.13,.092),(-.107,-.088),(.032,-.074)]):
  struct.pack_into('<3f',m.loc,44*(2*j+int(s>0))+8,s*(origin[0]+x),origin[1]+z,origin[2]+lens(x,z)-.016)
m.save()
q=out/rel
raw=bytearray(q.read_bytes());raw[112:184]=m.d[112:184];q.write_bytes(raw)
md=bytearray(m.md[:164]);pool=bytearray()
for ref in m.refs[:5]:md+=struct.pack('<i',184+len(pool));pool+=ref[0].encode()+bytes(1)
struct.pack_into('<i',md,32,len(pool));q.with_suffix('.pmd').write_bytes(md+pool)
a=M(q)
for i in range(7):
 assert np.isfinite(a.x(i)).all() and a.t(i).max()<len(a.x(i))
 print(i,len(a.x(i)),a.x(i).min(0),a.x(i).max(0),materialref(a,a.p[i,4]))
