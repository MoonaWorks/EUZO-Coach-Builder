from prepare_body_mesh import *
src=(Path(__file__).resolve().parents[2]/'src/shape_cab.py').read_text()
exec(src[src.index('Y0='):src.index('def local')])
exec(src[src.index('ticks='):src.index('for side in [-1,1]:',src.index('ticks='))])
def bottom(x):
 a=abs(x)
 return .448+.006*a*a+.04345*smooth((a-.66)/.434)+(0 if x<=0 else .061*min(smooth((x-.313)/.035),smooth((.585-x)/.018)))
def line(y):return .774+.292*(min(.79,y)-.79)
def surface(x,y):
 a=abs(x);h=y-bottom(x)
 d=dep(a,y)
 # lower return, rounded outer corners
 blend=smooth((1.094-a)/.12)
 d+=blend*(.018*(1-smooth(h/.032))-.009*smooth((.79-y)/.09))
 # number plate surround, plane has a rearward tilt
 dx=.270-.049*(.75-y)-a;dy=min(.763-y,y-.476)
 edge=(min(dx,dy)-max(0,.018-abs(dx-dy))**2/.072)/.027
 if edge>0:
  depth=.0525-.20*(y-.623)+.016
  d+=(depth-d)*smooth(edge)
 # asymmetric sloping recess and flared lower lip
 if a>.85 and y>.565:
  low=.587+.12*(a-.90)
  t=min((a-.878-.23*(y-.587))/.026,(1.123-a)/.023,(y-low)/.029,(.718-y)/.021)
  surround=smooth(min((a-.85)/.04,(1.16-a)/.045,(y-.565)/.029,(.76-y)/.046))
  if surround>0:
   d+=surround*(dep(a,y)-.013+.022*smooth(t)-d)
 if a>.99 and y<.615:d+=(dep(a,y)-d)*smooth((a-.99)/.104)*smooth((.615-y)/.015)
 d+=.006*smooth((.009-abs(a-line(y)))/.007)
 return d
def skirt(cab):
 for j,(x,y,z) in enumerate(cab.x(11)):
  if y<.54 and z>5.95:
   rec=bytearray(cab.rows[11][j]);d=6.418503-z
   floor=bottom(-x)
   struct.pack_into('<3f',rec,0,x,floor+.003+.45*(y-.49),6.418503-max(d,surface(-x,floor)+.091))
   cab.rows[11][j]=rec
 
