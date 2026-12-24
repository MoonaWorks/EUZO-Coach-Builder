"""Fit the lower rear underskirt to the cab."""
import argparse
from hashlib import sha256
from pathlib import Path
import struct
import numpy as np
from pmg import M


def clamp(a):return min(1,max(0,a))
def smooth(a):
 t=clamp(a);return t*t*(3-2*t)
def dep(x,y):
 x=abs(x)
 edge=np.interp(y,[.48,.60,.70,.84,1.03,1.25,1.43,1.65,1.897],[.29,.236,.213,.191,.171,.158,.154,.145,.152])
 center=np.interp(y,[.48,.52,.60,.70,.78,.814,1.18,1.60,1.897],[.086,.068,.053,.034,.021,.014,.011,.009,.007])
 base=center+.025*min(x/.82,1)**2
 if x>.82:
  t=(x-.82)/.37
  base+=(edge-base)*(.19*t+.81*t**3.8)
 if y>1.77:
  top=np.interp(x,[.82,.93,1.006,1.025,1.06,1.088,1.123,1.145,1.173,1.19],[.022,.028,.032,.035,.039,.057,.076,.099,.125,.152])
  base+=(top-base)*smooth((y-1.77)/.127)
 return base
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

def apply(source,destination):
    cab=M(source,md=b'')
    raw=bytearray(cab.d)
    part=cab.p[11]
    for index,(x,y,z) in enumerate(cab.x(11)):
        if y<.54 and z>5.95:
            distance=6.418503-z
            floor=bottom(-x)
            struct.pack_into('<3f',raw,part[16]+index*part[15],
                             x,floor+.003+.45*(y-.49),6.418503-max(distance,surface(-x,floor)+.091))
    destination.parent.mkdir(parents=True,exist_ok=True)
    with destination.open('xb') as stream:
        stream.write(raw)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('generated_cab',type=Path)
    p.add_argument('new_cab',type=Path)
    args=p.parse_args()
    apply(args.generated_cab,args.new_cab)

