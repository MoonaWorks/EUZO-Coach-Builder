"""Shape the cab while preserving its paint charts and calibrating plate mounts."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import struct
import sys
import tempfile

from model_locators import locator_hooks

CAB = Path('vehicle/bus/fusoace25/cabin/cab_121h4_uk.pmg')
PLATE_HEIGHTS = {'f_lp':.47938230633735657,'r_lp':.9548002481460571}


def calibrate_plate_mounts(data):
    start,=struct.unpack_from('<I',data,80)
    data=bytearray(data)
    for index,(name,hook) in enumerate(locator_hooks(data)):
        if name in PLATE_HEIGHTS and hook in ('license.plate','license.plate_rear'):
            struct.pack_into('<f',data,start+44*index+12,PLATE_HEIGHTS[name])
    return data


def apply(code, step05, out):
    if not __debug__:
        raise ValueError('Existing geometry checks require Python assertions')
    if out.exists():
        raise ValueError('Cab output path must be new')
    out.parent.mkdir(parents=True,exist_ok=True)
    os.environ['BUILD_INPUT']=str(step05.resolve())
    sys.path.insert(0,str(code.resolve()/'body_work'))
    import shape_body
    import body_uv
    shape_body.atlas=body_uv.Atlas()

    def preserve_cab_charts(model, piece, atlas):
        if model.q.name!=CAB.name:
            body_uv.repair(model,piece,atlas)

    shape_body.repair=preserve_cab_charts
    with tempfile.TemporaryDirectory(prefix='euzo-cab-',dir=out.parent) as scratch:
        stage=Path(scratch)/'body'
        shape_body.run('shape_cab.py',stage)
        data=calibrate_plate_mounts((stage/CAB).read_bytes())
        with out.open('xb') as stream:
            stream.write(data)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('reference_code','generated_step05','new_cab'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    apply(args.reference_code,args.generated_step05,args.new_cab)


if __name__=='__main__':
    main()
