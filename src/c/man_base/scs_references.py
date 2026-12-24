from pathlib import Path
import re
def refs_of(p):
 data=p.read_bytes()
 extra=set()
 if p.suffix in ['.sii','.sui']:
  data=b'\n'.join(l.split(b'#')[0].split(b'//')[0] for l in data.splitlines())
  for tail in re.findall(rb'@include\s+"([^/][^"]+)"',data):
   folder=p.parent
   while folder.name not in ('def','ui','unit') and folder.parent!=folder:folder=folder.parent
   extra.add((p.parent.relative_to(folder.parent)/tail.decode()).as_posix())
  if b'$driver_type$' in data:data=b'\n'.join(data.replace(b'$driver_type$',x) for x in (b'man',b'woman'))
 return extra|{r.decode() for r in re.findall(rb'(?<![a-zA-Z0-9_])/([\w./-]+\.(?:pmd|pmg|pma|pmc|mat|dds|tobj|sii|sui|soundref))',data)}
