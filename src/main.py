"""Offline ETS2 1.62 build controller. All paths relative to config.json."""
import sys,os,json,hashlib,shutil,tempfile,uuid,zipfile
from pathlib import Path
from extract_stock import ensure, entry, normal_path
from run_status import failure, status, tool
S=Path(__file__).resolve().parent
ROOT=S.parent
def require(ok,msg):
 if not ok:raise ValueError(str(msg))
def load(p):return json.loads(p.read_text('utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4194304),b''):h.update(b)
 return h.hexdigest()
def tree(d):return {p.relative_to(d).as_posix():sha(p) for p in d.rglob('*') if p.is_file()}
def config():
 serialized=os.environ.pop('EUZO_CONFIGURATION',None)
 raw=json.loads(serialized) if serialized is not None else load(ROOT/'config.json')
 require(raw.get('version')=='1.62','Only ETS2 1.62')
 require(isinstance(raw.get('stock',''),str),'Invalid stock setting')
 require(raw['stock'].strip(),'Missing stock base')
 keys='blender game user_data stock pix conversion work temp logs output'.split()
 for k in keys:require(isinstance(raw.get(k),str) and raw[k].strip(),'Set '+k+' in config.json')
 def configured_path(key):
  return normal_path((ROOT / normal_path(os.path.expandvars(raw[key]))).resolve())
 c={key:configured_path(key) for key in keys}
 if raw.get('extractor'):c['extractor']=configured_path('extractor')
 shared=c['stock']
 require(not shared.is_relative_to(ROOT) and not ROOT.is_relative_to(shared),'Stock must be separate')
 c['stock']=shared/'current'
 entry(c['stock'])
 protected=[c['game'],c['stock'],c['user_data'],c['conversion'],c['blender'].parent,c['pix']]
 stock=c['stock']
 require(stock!=Path(stock.anchor) and all(not stock.is_relative_to(v) and not v.is_relative_to(stock) for v in protected if v is not stock),'Unsafe stock directory')
 for k in keys[-4:]:
  d=c[k]
  require(d==ROOT/k and all(not d.is_relative_to(p) and not p.is_relative_to(d) for p in protected),'Unsafe directory: '+k)
  protected.append(d)
 return c
def check_tools(c):
 import numpy
 require(numpy.__version__=='1.23.5' and sys.version_info[:2]==(3,10),'Use Blender 3.6.23 Python and bundled NumPy')
 require(__debug__ and not os.getenv('PYTHONOPTIMIZE'),'Disable Python optimization')
 for k in ['game','conversion']:require(c[k].is_dir(),'Missing '+k)
 require((c['conversion']/'base').is_dir(),'Conversion Tools base missing')
 for q in (c['pix'], c['conversion']/'bin/win_x64/tools/resconvert.exe',
           c['blender'].parent/'3.6/datafiles/studiolights/world/studio.exr'):
  require(q.is_file(), 'Missing required tool or resource: '+q.name)
 require(shutil.which('powershell.exe'),'Windows PowerShell is required')
 tool(['powershell.exe','-NoProfile','-NonInteractive','-Command',"$ErrorActionPreference='Stop'; Add-Type -AssemblyName System.Drawing; $f=[Drawing.Font]::new('Yu Gothic UI',12); if($f.Name -ne 'Yu Gothic UI'){exit 2}"],stage="Checking required tools",target="Yu Gothic UI",heartbeat=False)
 require(b'Blender 3.6.23' in tool([c['blender'],'--version'],stage='Checking required tools',target=c['blender'],capture=True,heartbeat=False),'Blender 3.6.23 required')
 for name in load(S/'game_archives.json'):
  require((c['game']/name).is_file(), 'Missing game archive: '+name)

def mount(c,d):
 d.mkdir()
 args=[c['pix']]
 for k in ['base.scs','base_share.scs','base_vehicle.scs','dlc_bus.scs']:args+=['-b',c['game']/k]
 required=load(S/'reference_files.json')
 for k in required:
  mount_reference(d,args,k)
 mount_complete(d,args)
 for key in required:
  require((d/key).is_file(), 'Missing extracted reference: '+key)
def mount_reference(d,args,key):
 if (d/key).is_file():return
 white_flare_texture='model/flare/vehicle_flares_difopa'
 if key in (white_flare_texture+'.dds',white_flare_texture+'.tobj'):
  # HashFS stores this texture inside its TOBJ entry.
  operation=('-t','/'+white_flare_texture+'.tobj')
 else:
  operation=('-extract_f','/'+key)
 tool([*args,*operation,'-e',d],stage='Extracting build references',target=key)
def mount_complete(d,args):
 k='material/environment/interior_reflection_blurry2.dds'
 if not (d/k).exists():
  cube=d.parent/'floor'
  tool([*args,'-m','/vehicle/bus/man_lions_24/accessory/carpet/flooring_121h4_int','-e',cube],stage='Extracting build references',target=k)
  shutil.copyfile(cube/k,d/k)
def publish(d,q,hashes):
 require(os.name=='nt' and not q.is_symlink() and (not q.exists() or q.is_file()),'Invalid Windows output')
 tmp=q.with_name(uuid.uuid4().hex+'.part')
 with zipfile.ZipFile(tmp,'x',compression=zipfile.ZIP_STORED) as z:
  for k in sorted(hashes):
   info=zipfile.ZipInfo(k,(2020,1,1,0,0,0));z.writestr(info,(d/k).read_bytes())
 verify_archive(tmp,hashes)
 backup=None
 if q.exists():
  if sha(q)==sha(tmp):
   tmp.unlink()
   return verify_archive(q,hashes)
  import datetime
  folder=q.parent/'backup'
  folder.mkdir(exist_ok=True)
  require(folder.resolve()==folder and not folder.is_symlink(),'Invalid backup directory')
  stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
  backup=folder/(q.name+'.'+stamp+'.bak')
  q.rename(backup)
  status(f'[BUILD] Backup: {backup}')
 try:tmp.rename(q)
 except OSError:
  if backup and not q.exists():backup.rename(q)
  raise
 verify_archive(q,hashes)
def verify_archive(q,hashes):
 with zipfile.ZipFile(q) as z:
  require(z.namelist()==sorted(hashes) and all(hashlib.sha256(z.read(k)).hexdigest()==h for k,h in hashes.items()),'Output exists with different content')
EARLY = ('body_panels', 'body_accessories', 'door_contours', 'interior_fit', 'front_body')
LATE = [
 ('cab_lighting','shape_front_cab',False), ('turn_signals','turnfix',False),
 ('mirror_options','only',False), ('cab_paint_uv','export_cab_mesh',True),
 ('cab_details','finish_cab_uv',False), ('cab_geometry','align_cab_normals',False),
 ('roof_panels','build_roof',True), ('roof_seams','join_roof_seams',True),
 ('rear_lights','trim_vents_and_lights',False), ('exterior_fit','fit_exterior_surfaces',False),
 ('interior_details','finish_interior',False), ('vehicle_options','finish_vehicle',False),
]

def build(c):
 total = 5 + len(EARLY) + len(LATE)
 completed = 0
 stage = 'Opening build workspace'
 target = c['work']

 def step(name, path):
  nonlocal completed, stage, target
  completed += 1
  stage, target = name, path
  status(f'[BUILD] Step {completed} / {total} | {stage}')

 env=dict(os.environ,STOCK=str(c['stock']),CONVERSION=str(c['conversion']),
          BLENDER=str(c['blender']),PIX=str(c['pix']),PYTHONDONTWRITEBYTECODE='1')
 for k in ('PYTHONPATH','BUILD_INPUT','LIGHT_PASS','PHASE_IN','PHASE_OUT','ATTEMPT','PYTHONHOME','PYTHONOPTIMIZE'):
  env.pop(k,None)
 def call(cwd,*args,**settings):
  tool([sys.executable,'-B',*args], env=dict(env,**settings), cwd=cwd,
       stage=stage, target=target)
 work=c['work']
 try:
  require(safe_entry(work),'Unsafe build workspace')
  with workspace_lock(work):
   w=Path(tempfile.mkdtemp(prefix='build-',dir=work))
   status(f'[BUILD] Workspace: {w}')
   mounts=w/'references'
   step("Extracting build references", mounts)
   mount(c,mounts)
   env.update(STOCK_CHECK=str(mounts),PYTHONPATH=os.pathsep.join((str(S/'compat'),str(S))),
              TEMP=str(c['temp']),TMP=str(c['temp']))
   man=S/'c/man_base'
   base=w/'man_base'
   base.mkdir()
   step('Generating MAN base', base)
   call(base,man/'generate_man_base.py',base/'scratch','--game',c['game'])
   fitted=w/'man_fitted'
   fitted.mkdir()
   step('Fitting MAN base', fitted)
   call(fitted,man/'late.py',base/'scratch')
   stable,=fitted.glob('uk-*/Project/fitted_man')
   env['MAN']=str(stable)
   early=w/'coach_body'
   shutil.copytree(S/'c',early)
   for key in EARLY:
    step(key.replace('_', ' '), early)
    call(early,S/'early.py','.',STEP=key)
   previous=early/'work/candidatemarkers1'
   env['ELEVEN']=str(previous)
   for key,script,blend in LATE:
    folder=w/key
    step(key.replace('_', ' '), folder)
    folder.mkdir()
    call(S/'d','-c',
         'from pipeline import run, Path; import sys; run(Path(sys.argv[1]),sys.argv[2],sys.argv[3],sys.argv[4],sys.argv[5]=="1")',
         folder,key,previous,script,str(int(blend)))
    previous=folder/key
   from finish_euzo import OUTPUT, run as finish_euzo
   final=w/'finished'
   step('Finalizing EUZO coach', final)
   final.mkdir()
   candidate=finish_euzo(previous,c['stock'],mounts,c['blender'],final,early/'work')
   target=c['output']/OUTPUT
   step('Packaging and verifying MOD', target)
   files=tree(candidate)
   require('manifest.sii' in files and 'mod_description.txt' in files,'Incomplete MOD')
   publish(candidate,target,files)
   status(f'[BUILD] MOD generation completed.\n[BUILD] Output: {target}')
 except Exception as error:
  failure(stage, target, error)
  print(f'[BUILD] Failed in {stage}.', file=sys.stderr, flush=True)
  raise

def safe_entry(path):
 return (not path.is_symlink() and path.resolve()==path
         and not (getattr(path.lstat(),'st_file_attributes',0) & 1024))

from contextlib import contextmanager

@contextmanager
def workspace_lock(work):
 lock=work/'.builder.lock'
 with lock.open('x'):
  pass
 try:
  yield
 finally:
  lock.unlink()

def main(cmd):
 label=cmd.upper()
 stage='Checking configuration'
 target=ROOT/'config.json'
 try:
  c=config()
  status(f'[{label}] Checking configuration... OK')
  stage='Checking required tools'
  check_tools(c)
  status(f'[{label}] Checking required tools... OK')
  stage, target='Preparing stock', c['stock']
  ensure(c,S,label)
  stage='Preparing runtime directories'
  for key in ['work','temp','logs','output']:
   target=c[key]
   target.mkdir(exist_ok=True,parents=True)
  if cmd=='setup':
   status('[SETUP] Ready to build.')
   return 0
 except Exception as error:
  failure(stage,target,error)
  print(f'[{label}] Error in {stage}: {type(error).__name__}: {error}',file=sys.stderr,flush=True)
  return 1
 try:
  build(c)
 except Exception as error:
  print(f'[BUILD] {type(error).__name__}: {error}',file=sys.stderr,flush=True)
  return 1
 return 0


if __name__=='__main__':
 sys.exit(main(sys.argv[1]))
