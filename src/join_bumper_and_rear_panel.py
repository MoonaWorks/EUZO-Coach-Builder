"""Join the bumper and rear body surfaces and update topology."""
import argparse
import struct
from pathlib import Path

import numpy as np

from pmg import M, groups, unit

MODEL_PATHS = {
    'f_bumper': 'accessory/f_bumper/standard_paint.pmg',
    'r_panel': 'accessory/r_panel/standard.pmg',
    'r_bumper': 'accessory/r_bumper/standard_paint.pmg',
}
VEHICLE = Path('vehicle/bus/' + 'fusoace25')
BO = np.array([0, .48025042, -5.63618374])


def smooth(value):
    fraction = np.clip(value, 0., 1.)
    return fraction * fraction * (3 - 2 * fraction)


class Patch:
    def __init__(self, model, destination):
        self.model = model
        self.destination = destination
        self.raw = bytearray(model.d)

    def edit(self, piece, index, position, normal):
        model = self.model
        row = model.p[piece]
        offset = row[16] + index * row[15]
        normal = unit(normal)
        struct.pack_into('<6f', self.raw, offset, *position, *normal)
        if row[21] >= 0:
            tangent = model.x(piece, 21)[index]
            struct.pack_into('<3f', self.raw, row[21] + index * row[15], *unit(tangent - normal * (normal @ tangent)))

    def save(self):
        self.destination.parent.mkdir(parents=True, exist_ok=True)
        with self.destination.open('xb') as stream:
            stream.write(self.raw)


def front(b, destination):
 main = next(g for g, ids, points in groups(b,0,0) if len(ids)==11772)
 m=Patch(b,destination);p=b.x(0)+BO;idx=np.unique(b.t(0)[main])
 for s in [-1,1]:
  I=idx[(s*p[idx,0]>1.21)&(p[idx,2]>-5.49)]
  rows=[]
  for h in np.unique(p[I,1]):
   j=I[p[I,1]==h];j=j[np.argsort(p[j,2])]
   if len(j)>=12 and abs(abs(p[j[-12],0])-1.243)<.0001:rows.append(j[-12:])
  r=np.array(rows);Q=p[r].copy();H=Q[:,0,1];L=Q[:,:,2]-Q[:,:1,2]
  A=(1.2745-.041*np.maximum(0,(1.38-H)/.99)**1.78-1.243)[:,None]
  X=1.243+A*(1-np.exp(-L/np.maximum(.012,A/.72)))+np.maximum(.0,-A+.003)*.64*(1-np.exp(-L/.017))*np.exp(-L/.095)
  fac=smooth((H[:,None]-1.13)/.2187)
  Q[:,:,2]+=.047*fac*(1-smooth(L/.172))
  X+=fac*(1.243+.029*(1-np.exp(-L/.045))-X)
  X+=fac*.00245*np.exp(-((Q[:,:,2]+5.287)/.034)**2)*smooth(L/.055)
  Q[:,:,0]=s*X
  for i in idx[(s*p[idx,0]>1.075)&(s*p[idx,0]<1.24299)&(p[idx,1]>1.13)]:
   x,y,z=p[i];u=(abs(x)-1.075)/.168;v=(y-1.13)/.2187
   n=b.x(0,17)[i].copy();n[:2]-=n[2]*.047*np.array([s*6*u*(1-u)*smooth(v)/.168,smooth(u)*6*v*(1-v)/.2187])
   m.edit(0,i,[x,y,z+.047*smooth(u)*smooth(v)]-BO,n)
  for l,row in enumerate(r):
   for j,i in enumerate(row):
    dy=Q[min(l+1,len(r)-1),j]-Q[max(0,l-1),j];dz=Q[l,min(j+1,11)]-Q[l,max(0,j-1)]
    n=s*unit(np.cross(dy,dz))
    dup=idx[np.linalg.norm(p[idx]-p[i],axis=1)<.00001] if not j else [i]
    if not j:n=unit(n+unit(b.x(0,17)[dup].sum(0)))
    for v in dup:m.edit(0,v,Q[l,j]-BO,n)
  print(s,r.shape,Q[-1,-1])
 return m.save()
def rear(h, r, panel_destination, bumper_destination):
 m=Patch(h,panel_destination);p=h.x(0).astype(float);p[:,1]+=1.43352
 def depth(x,y):
  a=abs(x);t=y-.79;u=(a-(.774+.19*t-.04*t*t))/.031
  groove=.0055*max(0,1-u*u)**2*smooth((y-.785)/.034)
  low=.0308+.073*(a-.756)+.067*(a-.756)**2-.008*(y-.882)+.008*smooth((.86-y)/.055)
  high=.022+.058*(a-.82)+.011*(1-smooth((y-1.53)/.383))+.006*smooth((a-.91)/.115)*(1-smooth((y-1.64)/.27))
  return (high if y>1.4 else low)+groove
 for i,(x,y,z) in enumerate(p):
  a0=abs(x);n=h.x(0,17)[i]
  if not (.716<a0<1.04 and (.814<y<1.183 or 1.51<y<1.926)):continue
  f=smooth((a0-.716)/.049)*smooth((y-.814)/.036)*smooth((1.926-y)/.023)
  f*=smooth((1.183-y)/.116)*smooth((.909-a0)/.062) if y<1.4 else smooth((y-1.51)/.16)*smooth((1.024-a0)/.055)
  if f==0 or n[2]>-.70:continue
  d=depth(x,y);e=.0001
  if abs(z-d)>.017:continue
  N=unit(np.array([depth(x+e,y)-depth(x-e,y),depth(x,y+e)-depth(x,y-e),-2*e]))
  m.edit(0,i,[x,y-1.43352,z+f*(d-z)],n*(1-f)+N*f)
 # stitch open T edges using their exact intermediate vertices
 t=h.t(0).astype(int);E=np.vstack([t[:,[i,i-1]] for i in range(3)])
 E,c=np.unique(np.sort(E,axis=1),axis=0,return_counts=True);E=E[c==1]
 adj={}
 for i,j in E:adj.setdefault(i,set()).add(j);adj.setdefault(j,set()).add(i)
 splits={};uv=h.x(0,18,6)[:,2:4].astype(float)
 for i,j in E:
  x,y,z=(p[i]+p[j])/2
  if not (.70<abs(x)<1.04 and .824<y<1.92):continue
  d=p[j,:2]-p[i,:2];l=np.linalg.norm(d)
  if l<.002:continue
  chain=[i];u=0
  while len(chain)<80:
   opts=[]
   for k in adj[chain[-1]]:
    if k==j and len(chain)==1:continue
    a0=p[k,:2]-p[i,:2];v=a0@d/l**2
    if v<=u+.000001 or v>1.000001 or np.linalg.norm(a0-v*d)>.000003:continue
    if np.linalg.norm(uv[k]-uv[i]-v*(uv[j]-uv[i]))>.000003:continue
    if abs(p[k,2]-p[i,2]-v*(p[j,2]-p[i,2]))>.009:continue
    opts.append((v,k))
   if not opts:break
   u,k=min(opts);chain.append(k)
   if k==j:
    splits[i,j]=chain;splits[j,i]=chain[::-1];break
 T=[]
 for tri in t:
  stack=[list(tri)]
  while stack:
   A=stack.pop()
   for l in range(3):
    i,j,k=A[l:]+A[:l]
    if (i,j) in splits:
     C=splits[i,j];stack.extend([[a1,b1,k] for a1,b1 in zip(C,C[1:])]);break
   else:T.append(A)
 print('stitched',len(splits)//2,len(T)-len(t))
 data=np.array(T,'<u2').tobytes();m.raw[h.h[26]:]=data+bytes(-len(data)%4)
 struct.pack_into('<i',m.raw,108,len(m.raw)-h.h[26]);struct.pack_into('<i',m.raw,h.h[21],3*len(T))
 m.save()
 m=Patch(r,bumper_destination)
 for i,(x,y,z) in enumerate(r.x(0).astype(float)):
  Y=y+.67833;u=abs(x)-.774-.292*(Y-.79)
  if abs(u)>.0091 or Y>.79001 or r.x(0,17)[i,2]>-.5:continue
  old=.004*smooth((.009-abs(u))/.007)
  def surf(x,y):
   a=abs(x);lo=.448+.006*a*a+.04345*smooth((a-.66)/.434)
   return np.interp(y,[.48,.52,.60,.70,.78,.814],[.086,.068,.053,.034,.021,.014])+.025*(a/.82)**2+.012*(1-smooth((y-lo)/.024))-.009*smooth((.79-y)/.09)
  e=.0002
  m.edit(0,i,[x,y,z-old],[surf(x+e,Y)-surf(x-e,Y),surf(x,Y+e)-surf(x,Y-e),-2*e])
 m.save()

def run(source, destination):
    if source.resolve() == destination.resolve() or destination.exists():
        raise ValueError('Output directory already exists')
    models = {}
    outputs = {}
    for name, relative in MODEL_PATHS.items():
        path = source / (VEHICLE / relative)
        models[name] = M(path, md=b'')
        outputs[name] = destination / VEHICLE / relative
    front(models['f_bumper'], outputs['f_bumper'])
    rear(models['r_panel'], models['r_bumper'], outputs['r_panel'], outputs['r_bumper'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('generated_step22', type=Path)
    parser.add_argument('new_delta', type=Path)
    args = parser.parse_args()
    run(args.generated_step22, args.new_delta)

