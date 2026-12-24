from mesh import *

def repair(root):
 for name in ['standard_paint_int','standard_plastic_int']:
  path=root/'vehicle/bus/man_lions_uk/accessory/mirror'/(name+'_uk.pmg')
  b,h,parts=geom(path);refs0=refs(path);slots={}
  for part in parts:
   slot=int(part[4])
   material=(stock/refs0[slot]).read_text()
   if '/environment/mirror/' not in material:continue
   tensor=material.split('/environment/mirror/')[1].split('.tobj')[0]
   slots[tensor]=slot
   assert part[3]==1 and part[21]<0
   x=arr(b,part,16,3);uv=arr(b,part,18,2)
   assert np.corrcoef(x[:,0],uv[:,0])[0,1]<-.95
   assert np.corrcoef(x[:,1],uv[:,1])[0,1]>.9
   uv[:,0]=1-uv[:,0]
   if tensor=='far_1x2':assert x[:,0].mean()<0
   if tensor=='close_1x2':assert x[:,0].mean()>0
  assert set(slots)=={'front_1x1','close_s_1x1','far_1x2','close_1x2'}
  path.write_bytes(b)
  md=path.with_suffix('.pmd');raw=bytearray(md.read_bytes())
  assert struct.unpack_from('<I',raw,8)[0]==1
  loc=struct.unpack_from('<I',raw,56)[0]
  i,j=[loc+4*slots[k] for k in ['far_1x2','close_1x2']]
  raw[i:i+4],raw[j:j+4]=raw[j:j+4],raw[i:i+4]
  md.write_bytes(raw)
