from base import *
import hashlib,posixpath
N='fusoace25'
A='def/vehicle/bus/man.lions_uk/'
V='vehicle/bus/man_lions_uk/'
U=next(k for k in F if k.startswith('ui/'))
M=b''.join(f.read_bytes() for f in F.values() if f.suffix=='.pmd')
R={}
for k,f in F.items():
 if k.startswith('automat/') and k.encode() in M:
  h=hashlib.sha256((N+k).encode()).hexdigest()[:16]
  R[k]=f'automat/{h[:2]}/{h}.mat'
 elif k.startswith(V):R[k]='vehicle/bus/'+N+'/'+k[len(V):]
 elif k.startswith(A):R[k]='def/vehicle/bus/'+N+'/'+k[len(A):]
 elif k.startswith(('def/camera/','def/vehicle/bus_dealer/')):R[k]=k.replace('man_lions_uk',N)
 elif k==U:R[k]='ui/dashboard/fusoace25_cam_mirrors.sii'
O={}
def add(k,b):
 assert k not in O and not (u/k).exists()
 O[k]=b
def paths(t):
 return re.sub(r'/(?:def/)?vehicle/bus/(?:man\.lions_uk|man_lions_uk)/',lambda m:m[0].rsplit('/',2)[0]+'/'+N+'/',t).replace('/'+U,'/'+R[U])
for k,n in R.items():
 b=F[k].read_bytes()
 if k in D:
  lines=[]
  for l in D[k].splitlines():
   if l.lstrip().startswith('#') and 'man.lions_uk' in l:continue
   if '121h4_uk.man.lions_24.cabin' in l:
    assert 'suitable_for' in l and '121h4.man.lions_uk.cabin' in D[k]
    continue
   if k==A+'data.sii' and l.strip().startswith('info[]'):
    l='\tinfo[]: "'+('FUSO' if 'brand_' in l else 'Aero Ace 2025' if 'series_' in l else 'FUSO Aero Ace 2025')+'"'
   if l.startswith('@include') and k.startswith('def/camera/'):l=l.replace('man_lions_uk',N)
   lines.append(re.sub(r'(?<!\w)man\.lions_uk(?!\w)',N,paths(l)))
  b=('\n'.join(lines)+'\n').encode()
  if 'dealer/' in k:add('def/vehicle/bus_desktop/fusoace25.sii',b)
 elif k.endswith('.mat'):b=paths(b.decode()).encode()
 elif k.endswith('.pmd'):
  def mat(m):
   a=m[1].decode()
   return b'/'+R.get(a,a).encode()
  c=re.sub(rb'/([\w/.-]+\.mat)(?=\x00)',mat,b)
  assert len(b)==len(c)
  b=c
 elif k.endswith('.tobj'):
  assert struct.unpack_from('<Q',b,40)[0]==len(b)-48
  x=paths(b[48:].decode()).encode()
  b=b[:40]+struct.pack('<Q',len(x))+x
 add(n,b)
add('manifest.sii',F['manifest.sii'].read_text().replace('.man_lions_uk','.fusoace25').replace("MAN Lion's Coach UK","FUSO Aero Ace 2025").encode())
add('mod_description.txt',b'FUSO Aero Ace 2025 for ETS2 1.62. Requires Coaches DLC.\r\n')
ids=[]
missing=set()
for k,b in O.items():
 assert b'man.lions_uk' not in b and b'man_lions_uk' not in b,k
 if k.endswith('.pmd'):
  for a in re.findall(rb'/([\w/.-]+\.mat)',b):
   assert a.decode() in O or (u/a.decode()).exists(),a
   assert a.decode() not in F
 if k.endswith('.tobj'):assert b[49:].decode() in O
 if k.startswith(('def/','automat/')):
  s=b.decode()
  ids.extend(re.findall(r'(?m)^\w+[ \t]*:[ \t]*([a-z0-9_]+(?:\.[a-z0-9_]+)+)',s))
  for l in s.splitlines():
   if l.strip().startswith('#'):continue
   for a in re.findall(r'(?:^|["|])(/[^"\s|#]+\.[a-z0-9]+)',l):
    for sex in ['man','woman']:
     x=a[1:].replace('$driver_type$',sex)
     if x not in O and not (u/x).exists():missing.add(x)
   for a in re.findall(r'@include\s+"([^"/][^"]*)"',l):
    x=posixpath.normpath(posixpath.join(posixpath.dirname(k),a))
    if x not in O and not (u/x).exists():missing.add(x)
print(len(O),len(ids),[x for x,c in collections.Counter(ids).items() if c>1],set(t for x in ids for t in x.split('.') if len(t)>12),sorted(missing))
assert all(x.startswith(('asset/','material/','sound/','system/')) for x in missing)
for a,n in R.items():
 if a.endswith(('.pmg','.pma','.pmc','.dds')):assert O[n]==F[a].read_bytes()
 if a.endswith('.pmd'):
  b=O[n]
  for i,j in R.items():
   if i.startswith('automat/'):b=b.replace(j.encode(),i.encode())
  assert b==F[a].read_bytes()
 if a.endswith('.tobj'):assert O[n][:40]==F[a].read_bytes()[:40]
s='\n'.join(b.decode() for k,b in O.items() if k.startswith('def/'))
print([l for l in s.splitlines() if 'man.lions_24' in l][:8])
print(set(re.findall(r'(?:suitable_for|conflict_with)\[\]:\s*"([^"]+)"',s))-set(ids))
print([x for x in ids if N not in x][:8])
print([l for l in s.splitlines() if 'lions_24' in l and '_uk.' in l][:5])
print(len([k for k in O if k.startswith('automat')]),len(F))
assert len(ids)==len(set(ids)) and all(re.fullmatch('[a-z0-9_]{1,12}',t) for x in ids for t in x.split('.'))
assert not set(re.findall(r'(?:suitable_for|conflict_with)\[\]:\s*"([^"]+)"',s))-set(ids)
assert not (set(O)&set(F))-{'manifest.sii','mod_description.txt'}
assert all(k not in F for k in missing)
out=Path('work')
target=out/'delta';target.mkdir(parents=True,exist_ok=False)
for k,b in O.items():
 f=target/k
 f.parent.mkdir(exist_ok=True,parents=True)
 f.write_bytes(b)
 assert f.read_bytes()==b

