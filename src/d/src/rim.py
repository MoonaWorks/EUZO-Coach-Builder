from rtbase import *
q=Path(os.environ['S11'])/'vehicle/bus/fusoace25/cabin/cab_121h4_uk.pmg'
c=M(q)
from collections import Counter
p=c.x(6);t=c.t(6);n=c.x(6,17)
x,y,z=p[t].mean(1).T
drop=np.zeros(len(t),bool)
for s,z0 in [(1,4.15),(-1,4.77)]:
 k=(s*x>1.20)&(y>.49)&(y<1.28)&(z>z0)&(z<5.79)
 drop|=k&((s*n[t,0].mean(1)<.93)|((y>.70)&(y<1.07)&(z>z0+.15)&(z<5.6)))
def loops():
 a,j=np.unique(p.round(5),axis=0,return_inverse=True)
 edges=Counter(tuple(sorted(e)) for f in j[t[~drop]] for e in zip(f,np.roll(f,1)))
 E=[e for e,num in edges.items() if num==1 and all(abs(X)>1.20 and .48<Y<1.3 and (4.14 if X>0 else 4.76)<Z<5.80 for X,Y,Z in a[list(e)])]
 while E:
  g=list(E.pop())
  while any(g[-1] in e for e in E):
   e=next(e for e in E if g[-1] in e);g.append(sum(e)-g[-1]);E.remove(e)
  yield [np.where(j==v)[0][0] for v in g]
if __name__=='__main__':
 for g in loops():print(len(g),g[0]==g[-1],*box(p[g]))
