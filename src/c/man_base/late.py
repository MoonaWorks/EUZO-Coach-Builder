"""Fit the right-hand-drive MAN body, cameras, and controls."""
from pathlib import Path
import os,sys,shutil,struct,subprocess,tempfile
import numpy as np
here=Path(__file__).resolve().parent
vehicle=Path('vehicle/bus/man_lions_uk')
defs=Path('def/vehicle/bus/man.lions_uk')
cab=vehicle/'cabin/cab_121h4_uk.pmg'
stock=Path(os.environ['STOCK'])
def model(v):return Path('Project')/v
def clone(v,w):return shutil.copytree(model(v),model(w))
def use(n,*args):subprocess.run([sys.executable,'-B',here/(n+'.py'),*args],check=True)
def replace(p,*pairs):
 b=p.read_bytes()
 for old,new in pairs:
  assert old.encode() in b,(p,old)
  b=b.replace(old.encode(),new.encode())
 p.write_bytes(b)
def pmg(p):
 b=bytearray(p.read_bytes());h=np.frombuffer(b,'<i4',28)
 assert b[:4]==b'\x15gmP'
 return b,h,np.frombuffer(b,'<i4',h[1]*25,h[21]).reshape(-1,25)
def door(d):
 p=d/vehicle/'cabin/doors_121h4_uk.pmg'
 b,h,parts=pmg(p)
 assert (h[1],h[3])==(15,11)
 for k,count in [(11,8),(7,609),(5,90)]:
  row=parts[k]
  def attr(j,n):return np.ndarray((row[1],n),'<f4',b,row[j],(row[15],4))
  x=attr(16,3);normal=attr(17,3)
  mask=(x[:,2]<-4)&(x[:,1]>.85)&(x[:,1]<1.2)
  if k==5:mask&=x[:,2]<-4.65
  assert mask.sum()==count
  x[mask,0]=-2.48-x[mask,0];normal[mask,0]*=-1
  if k!=5:
   x[mask,2]=-9.208-x[mask,2];normal[mask,2]*=-1
   if row[21]>=0:attr(21,4)[mask,1::2]*=-1
  else:
   # Printed surfaces face the interior. Reverse winding for the reflection.
   x[mask,2]+=.15468
   tri=np.frombuffer(b,'<u2',row[0],row[24]).reshape(-1,3)
   assert not np.any(mask[tri].any(1)!=mask[tri].all(1))
   t=mask[tri].all(1);tri[t]=tri[t,::-1]
   for start in (4,8,12,94,98):
    q=x[start:start+4,2];q[:]=q.max()+q.min()-q
    normal[start:start+4,2]*=-1
    t=(tri>=start).all(1)&(tri<start+4).all(1);tri[t]=tri[t,::-1]
  bounds=row[5:15].view('f4')
  bounds[4:7]=x.min(0);bounds[7:]=x.max(0);bounds[:3]=(bounds[4:7]+bounds[7:])/2
  bounds[3]=np.linalg.norm(x-bounds[:3],axis=1).max()+1e-5
 p.write_bytes(b)
def token(name):
 return sum(('0123456789abcdefghijklmnopqrstuvwxyz_'.index(c)+1)*38**i for i,c in enumerate(name))
def plates(p):
 b,h,parts=pmg(p);assert h[5]==64 and h[21]-h[20]==64*44
 extra=bytearray()
 for side,offset in [('f',.18),('r',-.18)]:
  j,=[i for i in range(h[20],h[21],44) if struct.unpack_from('<Q',b,i)[0]==token(side+'_lp')]
  extra+=struct.pack('<Q',token(side+'_jp_plate'))+b[j+8:j+40]+struct.pack('<i',-1)
  struct.pack_into('<f',b,j+16,struct.unpack_from('<f',b,j+16)[0]+offset)
 at=h[21];h[5]+=2;h[[21,22,24,26]]+=len(extra)
 struct.pack_into('<I',b,h[19]+16,66)
 offsets=parts[:,16:25];offsets[offsets>=0]+=len(extra)
 p.write_bytes(b[:at]+extra+b[at:])
def camera(d):
 units=d/'def/camera/units'
 replace(units.parent/'camera_storage.man_lions_uk.sii',(' @include "units/interior_man_lions_uk.sui"'.strip(),'@include "units/interior_man_lions_uk.sui"\n@include "units/window_man_lions_uk.sui"'))
 replace(units/'interior_man_lions_uk.sui',('mouse_left_limit: 190','mouse_left_limit: 220'),('end_azimuth: 190','end_azimuth: 220'),('outside: true','outside: false'))
 win=units/'window_man_lions_uk.sui'
 shutil.copyfile(stock/'def/camera/units/window_basic.sui',win)
 replace(win,('camera.window.basic','camera.window.man.lions_uk'),('(-0.85,','(2.15,'),('right_limit: -30.0','right_limit: -210.0'),('left_limit: 210.0','left_limit: 30.0'),('right_default: 180','right_default: -190'))
 replace(d/defs/'data.sii',('camera.window.basic','camera.window.man.lions_uk'))
 ui='ui/dashboard/man_lions_24_cam_mirrors'
 replace(d/defs/'accessory/int_display/digital.sii',(ui+'.sii',ui+'_uk.sii'))
 (d/'ui/dashboard').mkdir(parents=True,exist_ok=True)
 shutil.copyfile(stock/(ui+'.sii'),d/(ui+'_uk.sii'))
def wiper(p):
 b,h,_=pmg(p)
 assert h[3]==72
 for i in (62,66):
  pos=h[18]+200*i
  assert struct.unpack_from('<I',b,pos+196)[0]==i-1
  m=np.frombuffer(b,'<f4',40,pos+8)
  m[:16].reshape(4,4)[:3,:2]*=-1
  m[16:32].reshape(4,4)[:2]*=-1
  m[33:35]*=-1
  w,x,y,z=m[36:40]
  m[36:40]=np.array([z,-y,x,-w])*(1 if i==66 else -1)
  assert np.allclose(m[:16].reshape(4,4)@m[16:32].reshape(4,4),np.eye(4),atol=2e-6)
 p.write_bytes(b)
def display(p):
 b,h,parts=pmg(p);q=parts[1];assert q[1]==8 and q[3]==1
 u=np.ndarray((8,),'<f4',b,q[18],(q[15],))
 u[:4]=4.5-u[:4];u[4:]=5.5-u[4:]
 p.write_bytes(b)
def main():
 source=Path(sys.argv[1]).resolve()/'work'
 dest=Path(tempfile.mkdtemp(prefix='uk-',dir=Path.cwd()))
 print(dest.name,flush=True);os.chdir(dest);Path('work').mkdir()
 shutil.copytree(source/'accessory_stage'/'configured_man',model('configured_man'))
 d=clone('configured_man','door_man');door(d)
 use('prepare_door_appearance');use('fit_mirrors')
 d=clone('mirror_man','plate_man');plates(d/cab)
 replace(d/defs/'interior/standard_121h4.sii',('left_hand_traffic: true','left_hand_traffic: false'))
 camera(clone('plate_man','camera_man'));use('wrap_paint_uv',model('paint_man'))
 from door_uv import rebuild
 from mirror_uv import repair
 rebuild(model('paint_man'));repair(model('paint_man'))
 shared=model('paint_man')/'def/vehicle/bus/man.lions_24/accessory'
 for name,price,level in [('r_panel/standard_paint',1480,7),('tank/525l',1300,7),('tank/525l_185l',2050,14)]:
  dst=shared/(name+'.sii');dst.parent.mkdir(parents=True,exist_ok=True)
  if not dst.exists():shutil.copyfile(stock/dst.relative_to(model('paint_man')),dst)
  replace(dst,(f'price: {price}','price: 1'),(f'unlock: {level}','unlock: 0'))
 d=clone('paint_man','sticker_wiper_man')
 use('align_sticker_uv')
 shutil.copytree('work/door_sticker_overrides',d,dirs_exist_ok=True)
 assert any((source/'pix').rglob('wiper_anim.pia'))
 use('restore_wiper_animation');use('attach_wiper_controls')
 # Keep both animation properties on separate lines for parsing.
 d=clone('sticker_wiper_man','wiper_bind_man');wiper(d/vehicle/'interior/model/anim_uk.pmg')
 d=clone('wiper_bind_man','fitted_man');display(d/vehicle/'accessory/int_display/digital_int_uk.pmg')
 print('done',dest.name)
if __name__=='__main__':main()

