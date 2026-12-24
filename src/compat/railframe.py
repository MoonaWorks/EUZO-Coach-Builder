"""Interior anim only. Measure deformation in the reference bind frame."""
import numpy as np,json
from pathlib import Path
def frame(m,i,points,offset):
    spec=json.loads(Path(__file__).with_name('rail.json').read_text())
    p=m.p[i]
    def slots(col):return np.ndarray((p[1],4),'u1',m.d,p[col],(p[15],1))
    ids=slots(22);weights=slots(23)
    out=points.copy()
    for name,ref in spec['bind'].items():
        n=int(name);start=int(m.h[18])+200*n
        if m.d[start:start+8].hex()!=ref['name']:raise ValueError('Bone changed')
        mat=np.frombuffer(m.d,'<f4',16,start+8).reshape(4,4).astype(float)
        T=np.asarray(ref['basis'])@np.linalg.inv(mat)
        mask=((ids==n)&(weights>0)).any(1)
        if not np.all((ids[mask,0]==n)&(weights[mask,0]==255)):raise ValueError('Ambiguous skin')
        out[mask]=(points[mask]-offset)@T[:3,:3].T+T[:3,3]+offset
    return out

