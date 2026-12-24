from shape_body import *
def join(m,bt,seam):
 # Use the actual outer lip polyline, including its nonuniform sampling.
 for side in [-1,1]:
  def along(p):return side*p[0]
  def on(p):return .81999<=along(p)<=1.19001 and abs(p[1]+.67833-seam(p[0]))<1e-6
  knots={}
  for j in set(sum(m.faces[0],[])):
   p=m.pos(0,j)
   if on(p):
    key=round(along(p),6)
    if key in knots:assert np.linalg.norm(p-knots[key])<2e-6
    knots[key]=p
  keys=sorted(knots);assert len(keys)>=27 and keys[0]==.82 and keys[-1]==1.19,keys
  original={i:m.pos(bt,i) for i in set(sum(m.faces[bt],[]))}
  def interp(x):
   j=np.clip(np.searchsorted(keys,x),1,len(keys)-1)
   a,b=[knots[k] for k in keys[j-1:j+1]]
   return a+(b-a)*np.clip((x-along(a))/(along(b)-along(a)),0,1)
  def put(i,p):
   r=bytearray(m.rows[bt][i]);struct.pack_into('<3f',r,0,*p);struct.pack_into('<2f',r,28,p[0],-p[1]-.67833);return m.add(bt,r)
  mapping={i:put(i,interp(along(p))) for i,p in original.items() if on(p)}
  fresh=[]
  for face in m.faces[bt]:
   ids=[mapping.get(i,i) for i in face]
   if sum(i in mapping for i in face)!=2:fresh.append(ids);continue
   j=next(j for j,i in enumerate(face) if i not in mapping)
   a,b=face[j-2],face[j-1];l,r=along(original[a]),along(original[b])
   order=[k for k in keys if min(l,r)+1e-6<k<max(l,r)-1e-6]
   chain=[mapping[a]]+[put(a,knots[k]) for k in (order if l<r else order[::-1])]+[mapping[b]]
   fresh.extend([[ids[j],v,w] for v,w in zip(chain,chain[1:])])
  m.faces[bt]=fresh
