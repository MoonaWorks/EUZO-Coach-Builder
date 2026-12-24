"""Set the cab side panel edges and paint charts."""
import argparse
from pathlib import Path
import json,os,sys

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('workspace',type=Path)
args=p.parse_args()
os.chdir(args.workspace)
code=Path('body_work/interior_fit')
sys.path.insert(0,str(code.resolve()))
import context

CAB='vehicle/bus/fusoace25/cabin/cab_121h4_uk.pmg'
source=code/'fit_side_panels.py'
s=source.read_text(encoding='utf-8-sig')
changes=[
 ('edges.append(edge_ids(j,p,y))',
  'edges.append(sorted({round(float(y[k]),4):k for k in j}.values(),key=lambda k:y[k]))'),
 ('return edge_ids(ids,p,y)',
  'return sorted({round(float(y[k]),4):k for k in ids}.values(),key=lambda k:y[k])'),
 ('   q[3:6]=unit(q[3:6]);q[6:9]=unit(q[6:9]-q[3:6]*(q[3:6]@q[6:9]))\n',''),
 ("Path('work/ninefix')","Path('work/paint_cab_panels')"),
]
for current,variant in changes:
    if s.count(current)!=1:
        raise ValueError('Unexpected side panel template')
    s=s.replace(current,variant)
exec(compile(s,str(source),'exec'),dict(__name__='__main__',__file__=str(source)))
