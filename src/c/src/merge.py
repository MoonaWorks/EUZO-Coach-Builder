from guard import *
def merge(dst,*sources):
 dst=Path(dst);dst.mkdir()
 entries={}
 for s in sources:
  s=Path(s);assert s.is_dir()
  entries.update({q.relative_to(s):q for q in s.rglob('*') if q.is_file()})
 for k,q in entries.items():
  z=dst/k;z.parent.mkdir(exist_ok=True,parents=True);z.write_bytes(q.read_bytes())
if __name__=='__main__':merge(*sys.argv[1:])
