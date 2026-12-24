from pathlib import Path
import sys,os
source=Path(__file__).resolve().parents[2]/'src'
sys.path.insert(0,str(source))
os.environ['BUILD_INPUT']='work/ready6'
from body_mesh import *
stage=Path(sys.argv[1])/'rev'
if Path(sys.argv[0]).stem=='flush':stage.mkdir(parents=True)
def inherit(d,q):
 dst=(d/path(q)).with_suffix('.pmd')
 if not dst.exists():
  with dst.open('xb') as f0:f0.write(q.with_suffix('.pmd').read_bytes())
if Path(sys.argv[0]).stem=='groove':inherit(stage/'handle',A)
if Path(sys.argv[0]).stem=='smooth':
 for q0 in [f,A,root/path(B)]:inherit(stage,q0)
sys.path.insert(0,str(source.parent/'body_work'))
