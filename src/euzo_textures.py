"""Generate the independent EUZO textures using Blender's bundled Python."""
import argparse
from pathlib import Path
import struct

import numpy as np


def write_dds(path, bgra, mipmaps=False):
    height, width, channels = bgra.shape
    if channels != 4 or bgra.dtype != np.uint8 or min(height, width) <= 0:
        raise ValueError('Expected a nonempty BGRA8 image')
    count = max(height, width).bit_length() if mipmaps else 1
    header = [124, 0x100F | (0x20000 if mipmaps else 0), height, width, width * 4, 0, count]
    header += [0] * 11 + [32, 65, 0, 32, 0xff0000, 0xff00, 0xff, 0xff000000]
    header += [0x401008 if mipmaps else 0x1000, 0, 0, 0, 0]
    with path.open('xb') as stream:
        stream.write(b'DDS ' + struct.pack('<31I', *header))
        for level in range(count):
            stream.write(bgra.tobytes())
            if level + 1 == count:
                break
            h, w, _ = bgra.shape
            sy, sx = (2 if h > 1 else 1), (2 if w > 1 else 1)
            bgra = np.rint(bgra.reshape(h//sy, sy, w//sx, sx, 4).mean(axis=(1, 3))).astype(np.uint8)


def read_bmp(path, width, height):
    data = path.read_bytes()
    offset, = struct.unpack_from('<I', data, 10)
    w, h, planes, bits = struct.unpack_from('<iiHH', data, 18)
    if data[:2] != b'BM' or (w, h, planes, bits) != (width, height, 1, 32):
        raise ValueError('Unexpected bitmap layout')
    return np.frombuffer(data, np.uint8, w*h*4, offset).reshape(h,w,4)[::-1].copy()


def render_plates(out):
    script = Path(__file__).with_name('draw_plates.ps1')
    import tempfile
    from run_status import tool
    with tempfile.TemporaryDirectory(dir=out) as temp:
        temp = Path(temp)
        import os
        source = script.read_text(encoding='utf-8-sig').splitlines()[1:]
        command = '$Destination = $env:EUZO_PLATE_DIR' + chr(10) + chr(10).join(source)
        tool(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', command],
             env=dict(os.environ, EUZO_PLATE_DIR=str(temp.resolve())),
             stage='Rendering plates and wordmarks', target=out)
        for name, width, height in [('plate_jp',512,256),('plate_uk_front',2048,512),('plate_uk_rear',2048,512),('badge_front_text',1024,128),
                                   ('badge_rear_text',1024,128),('badge_side_text',1024,128)]:
            image = read_bmp(temp / (name + '.bmp'), width, height)
            if name.startswith('plate_'):
                image[...,3] = 255
            elif image[...,3].min() != 0 or image[...,3].max() != 255:
                raise ValueError('Wordmark alpha channel was lost: ' + name)
            write_dds(out / (name + '.dds'), image, mipmaps=name.startswith('badge_'))


def render_badge(out):
    # Draw one central diamond and four smaller surrounding diamonds.
    resolution, samples = 256, 4
    axis = (np.arange(resolution*samples)+.5)/(resolution*samples)-.5
    x, y = np.meshgrid(axis, axis)
    mask = np.zeros_like(x,dtype=bool)
    for dx, dy in [(-.211,0),(.211,0),(0,-.211),(0,.211)]:
        mask |= abs(x-dx)+abs(y-dy) <= .201
    alpha = np.rint(255*mask.reshape(resolution,samples,resolution,samples).mean(axis=(1,3)))
    pixels = np.full((resolution,resolution,4), 235, dtype=np.uint8)
    pixels[...,3] = alpha.astype(np.uint8)
    write_dds(out/'badge_yotsubishi.dds', pixels, mipmaps=True)


def render_grid(out):
    import bpy
    width, height = 4096, 2048
    image = bpy.data.images.new('EUZO Color Grid', width, height, alpha=False)
    image.generated_type = 'COLOR_GRID'
    values = np.empty(width*height*4, dtype=np.float32)
    image.pixels.foreach_get(values)
    bgra = np.rint(np.clip(values.reshape(height,width,4)[::-1,:,[2,1,0,3]],0,1)*255).astype(np.uint8)
    bgra[...,3] = 255
    write_dds(out/'bl_grid.dds', bgra, mipmaps=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target', choices=['grid','plates','badge'])
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    args.destination.mkdir(parents=True, exist_ok=True)
    {'grid':render_grid,'plates':render_plates,'badge':render_badge}[args.target](args.destination)


if __name__ == '__main__':
    import sys
    if '--' in sys.argv:
        sys.argv = [__file__, *sys.argv[sys.argv.index('--')+1:]]
    main()

