from stage import *
# Remove the option from new vehicle configurations, support existing saves.
defs=root/'def/vehicle'
for q in defs.rglob('*.sii'):
 if 'fusoace25' not in str(q):continue
 d=q.read_bytes()
 if q.parent.name in ['warnsticker','bus_panel','f_badge']:
  d=re.sub(rb'((?:exterior|interior)_model:\s*)".*?"',rb'\1"/vehicle/share/models/accessory/generic/empty.pmd"',d)
 elif b'.bus_panel' in d or b'.warnsticker' in d:
  d=re.sub(rb'(?m)^[ \t]*accessories\[\]:\s*\.(?:bus_panel|warnsticker)[ \t]*\r?\n',b'',d)
  d=re.sub(rb'(?m)^vehicle_addon_accessory : \.(?:bus_panel|warnsticker) \{[^}]*\}\r?\n?',b'',d)
 if d!=q.read_bytes():put(path(q),d)
d=edit('doors')
# Reuse perimeter nodes and their original skin weights
loop=[(-46981,9105),(-46800,9169),(-46200,9382),(-45700,9560),(-45446,9650),(-45200,9737),(-45137,9760),(-45137,10041),(-45137,10639),(-45200,10615),(-45700,10427),(-46200,10238),(-46800,10011),(-46981,9943),(-47116,9558)]
def slot(n,uv):
 i,=[i for i,a in enumerate(d.p) if a[0]==3*n and a[3]==uv]
 return i
frame=slot(573,1);paint=slot(190,3);trim=slot(122,1);signal=slot(458,2)
assert frame==1
ids=[]
for z,y in loop:
 for i in (frame,paint):
  p=d.x(i);hits=np.where((abs(p[:,2]*10000-z)<1)&(abs(p[:,1]*10000-y)<1)&(p[:,0]<-1.25))[0]
  if len(hits):
   j,=hits
   if i==paint:
    raw=d.rows[i][j];j=d.add(frame,raw[:40]+bytes([56,56,56,255])+raw[44:52]+raw[-8:])
   ids.append(int(j));break
 else:raise ValueError((z,y))
assert len(set(ids))==15 and len({d.rows[1][j][-8:] for j in ids})==1
center=bytearray(d.rows[1][ids[1]]);struct.pack_into('<3f',center,0,*np.mean([d.pos(1,t) for t in ids],0))
struct.pack_into('<2f',center,44,*np.mean([struct.unpack_from('<2f',d.rows[1][t],44) for t in ids],0))
k=d.add(1,center)
for j,b in enumerate(ids):oriented(d,1,[k,ids[j-1],b],[-1,0,0])
t=d.t(trim);d.faces[trim]=t[d.x(trim)[t,:,] .mean(1)[:,0]>-1.25].tolist()
save(d)
c=edit('cab')
# right indicator, matching the moving left leaf, with original right-hand optical orientation
j=c.extra(c.p[12],materialref(d,d.p[signal,4]))
for i in [1,12,13,24]:
 t=c.t(i);x,y,z=c.x(i)[t].mean(1).T
 sel=(x>1.22)&(abs(z+4.016)<.08)&(abs(y-1.033)<.058)
 drop=sel.copy()
 if i==12:drop|=(abs(x)>1.25)&(abs(z+4.014)<.071)&(abs(y-.835)<.014)
 c.faces[i]=t[~drop].tolist()
 dest=j if i==12 else i
 for tri in t[sel]:
  face=[]
  for idx in tri:
   raw=bytearray(c.rows[i][idx]);X,Y,Z=c.x(i)[idx]
   P=[1.249+(X-1.265)*.60+.067*(Y-1.033),.589+(Y-1.033)*.81,-4.694+(Z+4.0164)*1.86]
   J=np.array([[.60,.067,0],[0,.81,0],[0,0,1.86]])
   struct.pack_into('<6f',raw,0,*P,*unit(np.linalg.solve(J.T,c.x(i,17)[idx])))
   if i==12:
    struct.pack_into('<3f',raw,24,*unit(J@c.x(i,21)[idx]))
    struct.pack_into('<2f',raw,44,1.4375+.45*(P[2]+4.694),.5-6*(P[1]-.589))
   face.append(c.add(dest,raw))
  c.faces[dest].append(face)
 print(i,sum(sel),sum(drop))
struct.pack_into('<3f',c.loc,44*28+8,1.282,.589,-4.694)
save(c)
# rigid body transform only
a=edit('f_light')
for i in range(7):
 for k,p in enumerate(a.x(i)):
  s=np.sign(p[0]);raw=bytearray(a.rows[i][k]);struct.pack_into('<6f',raw,0,*move(p,s),*(rot(s)@a.x(i,17)[k]));a.rows[i][k]=raw
for i in range(6):
 off=44*i+8;p=np.array(struct.unpack_from('<3f',a.loc,off));s=np.sign(p[0]);struct.pack_into('<3f',a.loc,off,*move(p,s))
save(a)
q=out/path(a.q);raw=bytearray(q.read_bytes());raw[112:184]=a.d[112:184];q.write_bytes(raw)
assert len(a.p)==7
assert not q.with_suffix('.pmd').exists()
