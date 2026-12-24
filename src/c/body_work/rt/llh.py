from stage import *
import hashlib
base.out=dst=out
a=edit('f_light')
assert list(a.p[:,1])==[14516,512,220,782,994,128,128] and a.h[5]==6
# Uniform BC3 masks, retaining both original Renault UV channels and colour texture.
def mask(name,value):
 stem=(rel.parent/('ace_'+name)).as_posix()
 buf=bytearray((root/rel.parent/'face_mask.dds').read_bytes()[:148])
 struct.pack_into('<III',buf,12,32,32,1024);struct.pack_into('<I',buf,28,6)
 block=struct.pack('<BB6xHHI',0,0,value,value,0)
 put(stem+'.dds',buf+block*sum(max(1,8>>k)**2 for k in range(6)))
 target=('/'+stem+'.dds').encode()
 put(stem+'.tobj',(root/rel.parent/'face_mask.tobj').read_bytes()[:40]+struct.pack('<Q',len(target))+target)
 mat=a.mat(4).replace('/vehicle/truck/renault_t/lights_mask_m.tobj','/'+stem+'.tobj').encode()
 h=hashlib.sha256(mat).hexdigest()[:16];name='automat/'+h[:2]+'/'+h+'.mat';put(name,mat);return '/'+name
a.refs[4]=[mask('off',0)]
hi=a.extra(a.p[4],mask('high',52<<5));low=a.extra(a.p[4],mask('low',25))
a.faces[4]=[]
for side in [-1,1]:
 t=a.t(4);t=t[a.x(4)[t[:,0],0]*side>0]
 lower=t[t[:,0]%497<243];upper=t[t[:,0]%497>=243]
 assert len(lower)==243
 a.faces[4].extend(upper.tolist())
 for k,tri in enumerate(lower):
  slot=hi if 72<=k<=90 else low if 161<=k<=179 or 189<=k<=200 else 4
  a.faces[slot].append(tri.tolist() if slot==4 else [a.add(slot,a.rows[4][j]) for j in tri])
 # Darken the silver cup at rest and light its facets with the amber bulb.
 for idx in range(5402,7002):
  j=idx+7258*int(side>0)
  assert a.x(0,18,2)[j,0]==.9375
  raw=bytearray(a.rows[0][j]);raw[24:28]=bytes([43,43,43,255]);U=.4375+int(side>0)
  struct.pack_into('<4f',raw,28,U,.5,U,.5);a.rows[0][j]=raw
# Keep the original blinker part selectors.
order=[0,1,2,3,4,hi,low,5,6]
a.rows,a.faces,a.parts=([seq[j] for j in order] for seq in (a.rows,a.faces,a.parts))
a.refs=a.refs[:5]+a.refs[7:]+a.refs[5:7]
a.parts[5][4]=5;a.parts[6][4]=6
a.save()
q=dst/rel;raw=q.read_bytes();h=np.frombuffer(raw,'i4',28)
md=bytearray(a.md[:164]);pool=bytearray()
for ref in a.refs[:7]:
 md+=struct.pack('<i',192+len(pool));pool+=ref[0].encode()+bytes(1)
struct.pack_into('<i',md,4,7);struct.pack_into('<i',md,32,len(pool));struct.pack_into('<i',md,60,192)
q.with_suffix('.pmd').write_bytes(md+pool)
def tok(s):return sum(('0123456789abcdefghijklmnopqrstuvwxyz_'.index(c)+1)*38**j for j,c in enumerate(s))
flares=bytearray();strings=bytearray()
def flare(name,p,unitname,theta=0):
 ref=('flare.vehicle.'+unitname).encode()+bytes(1)
 if ref not in strings:strings.extend(ref)
 flares.extend(struct.pack('<Q8fi',tok(name),*p,1.,cos(theta/2),0.,sin(theta/2),0.,strings.index(ref)))
for s in [-1,1]:
 flare('light_bl'+('l' if s<0 else 'r'),[s*1.153,.182,.071],'ace_lturn' if s<0 else 'ace_rturn',-s*.40)
for s in [-1,1]:flare('light_h_'+str(2+int(s>0)),[s*.936,.002,-.060],'high_beam_cw')
for s in [-1,1]:flare('light_h_'+str(int(s>0)),[s*1.014,.006,-.034],'headl_cw')
for s in [-1,1]:flare('ace_outer'+str(int(s>0)),[s*1.077,.014,-.002],'ace_low')
for s in [-1,1]:flare('ace_fog'+str(int(s>0)),[s*1.087,-.218,-.012],'ace_fog',-s*.10)
strings+=bytes(-len(strings)%4)
head=bytearray(raw[:184]);head[112:184]=a.d[112:184]
struct.pack_into('<i',head,20,10);struct.pack_into('<i',head,120,7);struct.pack_into('<i',head,128,10)
for j in [1,2]:
 struct.pack_into('<i',head,124+j*24,6+j);struct.pack_into('<i',head,132+j*24,10)
parts=np.frombuffer(raw,'i4',225,h[21]).copy().reshape(-1,25)
start=184+len(flares);vp=start+900+len(strings);delta=vp-h[24]
for part in parts:
 for j in range(16,25):
  if part[j]>=0:part[j]+=delta
struct.pack_into('<7i',head,84,start,start+900,len(strings),vp,h[25],h[26]+delta,h[27])
q.write_bytes(head+flares+parts.tobytes()+strings+raw[h[24]:])
units=['SiiNunit','{']
for side in ['left','right']:
 units.append('''flare_vehicle : flare.vehicle.ace_'''+side[0]+'''turn
{
 dir_type: wide
 light_type: '''+side+'''_blinker
 type: spot
 setup: candela_hue_saturation
 diffuse_color: (115, 38, 100)
 specular_color: (115, 38, 100)
 range: 10
 forward_distance: false
 inner_angle: 5
 outer_angle: 100
 fade_distance: 100
 fade_span: 50
 model: "/model/flare/vehicle_orange.pmd"
 default_scale: 0.42
 scale_factor: 6
 visual_offset: 0.12
 state_change_duration: 0.083
}''')
for unit,scale in [('ace_fog','0.41'),('ace_low','0.56')]:
 units.append('''flare_vehicle : flare.vehicle.'''+unit+'''
{
 dir_type: narrow
 flare_inner_angle: 14
 light_type: low_beam
 model: "/model/flare/vehicle_headl_cw.pmd"
 visual_offset: 0.18
 default_scale: '''+scale+'''
 scale_factor: 3
 scaling_start_distance: 0
 scaling_end_distance: 60
 state_change_duration: 0.083
}''')
put('unit/hookup/vehicle/flare/fusoace25_front.sii',('\n'.join(units+['}',''])).encode())
# Restore the disconnected factory left side repeater hookup.
c=get('cab');d=bytearray(c.d);pos=c.h[20]+29*44+40
assert d[pos:pos+4]==bytes([255]*4)
struct.pack_into('<i',d,pos,d.index(b'flare.vehicle.lblinkerl\0',c.h[22])-c.h[22])
put(path(c.q),d)
new=M(q);loc(new);print(new.p[:,[0,1,4]])
