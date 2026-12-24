from prepare_body_mesh import *
body_mesh.out=Path('work/cut');body_mesh.out.mkdir()
for q,i,j,s in [(f,6,0,1)]:
 source=out10/path(q)
 if q==door:m=Edit(q)
 else:
  shutil.copyfile(q.with_suffix('.pmd'),source.with_suffix('.pmd'))
  m=Edit(source);m.q=q
 t=m.t(i);w=m.x(i)[t];x,y,z=w.mean(1).T
 sel=(s*x>1.21)&(z<-4.412)&(y>.52)&(y<1.36)
 m.faces[i]=t[~sel].tolist()
 zz=[-5.35,-5.22,-5.03,-4.88,-4.755,-4.68,-4.62,-4.57,-4.52,-4.46,-4.4]
 heights=[.677,.684,.695,.709,.729,.747,.776,.823,.899,1.03,1.239] if s<0 else [.72,.731,.756,.78,.807,.829,.861,.906,.975,1.078,1.248]
 def vertex(p):
  raw=bytearray(row(i,m,p))
  if q==door:raw[68:76]=weights
  return raw
 def dark(p):
  raw=vertex(p);raw[40:44]=bytes([56,56,56,255]);return raw[:52]+raw[68:]
 for face in t[sel]:
  weights=m.rows[i][face[0]][68:76]
  if q==door:assert all(m.rows[i][k][68:76]==weights for k in face)
  poly=[data(i,m,k)[:17].tolist()+list(data(i,m,k)[-4:]) for k in face]
  poly=[np.array(vv,float) for vv in poly]
  if max(vv[1] for vv in poly)<min(heights):m.faces[i].append(face.tolist());continue
  for limit in zz[1:]+[0]:
   seg,poly=split(poly,lambda p:p[2]-limit)
   if len(seg)>=3:
    paint,border=split(seg,lambda p:p[1]-np.interp(p[2],zz,heights))
    emit(m,i,paint,vertex);emit(m,j,border,dark)
   if not poly:break
 m.save()
