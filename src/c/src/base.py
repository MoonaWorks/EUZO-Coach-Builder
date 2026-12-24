from guard import *
import re,collections
p=Path(sys.argv[1])
print(door_plan(p/door))
u=stock
F={f.relative_to(p).as_posix():f for f in p.rglob('*') if f.is_file()}
D={k:f.read_text('utf-8-sig') for k,f in F.items() if k.startswith('def/')}
