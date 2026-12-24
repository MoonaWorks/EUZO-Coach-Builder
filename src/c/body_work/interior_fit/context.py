from pathlib import Path
import sys,os
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder.parents[1]/'src'))
sys.path.insert(0,str(folder.parent))
from guard import *
def stage_input(step):
 r=Path('work')/('assembled'+str(step))
 os.environ['BUILD_INPUT']=str(r)
if __name__=='__main__':
 r=Path('work/assembled7');r.mkdir()
 files={}
 for base in map(Path,['work/ready6','work/r73/rev','work/r73/test2']):
  files.update({q.relative_to(base):q for q in base.rglob('*') if q.is_file() and 'handle' not in q.relative_to(base).parts})
 for k,q in files.items():
  dst=r/k;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(q.read_bytes())
