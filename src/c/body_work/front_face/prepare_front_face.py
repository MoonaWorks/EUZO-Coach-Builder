import sys,os
from pathlib import Path
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder.parents[1]/'src'))
os.environ['BUILD_INPUT']='work/tenB'
from body_mesh import *
import body_mesh,shutil
src=root;dst=body_mesh.out=Path(sys.argv[-1]);dst.mkdir()
A=Path('vehicle/bus/fusoace25/accessory')
body_mesh.path=lambda q:q.relative_to(dst if dst in q.parents else src).as_posix()
models={}
for name in 'badge bumper intake_bar intake_cab light logo wnd_frame'.split():
 folder='f_'+name
 q,=((u/'vehicle/bus/man_lions_24/accessory'/folder).glob('*.pmg'))
 target=dst/A/folder/q.name;target.parent.mkdir(exist_ok=True,parents=True)
 for a0 in q.parent.glob(q.stem+'.pm?'):shutil.copyfile(a0,target.with_suffix(a0.suffix))
 for t in (src/'def'/A/folder).glob('*.sii'):
  raw=t.read_bytes();new=raw.replace(b'exterior_model: "/vehicle/bus/man_lions_24/',b'exterior_model: "/vehicle/bus/fusoace25/')
  assert raw!=new;put(t.relative_to(src),new)
 models[name]=Edit(target)

