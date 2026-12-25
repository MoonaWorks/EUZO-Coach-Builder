"""Apply the exterior and interior edits and assemble the EUZO MOD tree."""
import json
from pathlib import Path
import struct
import sys

from run_status import tool
from door_insert_uv import run as insert_uv
from door_sticker_uv import run as sticker_uv
from door_interior import CLIPS, recover
from euzo_textures import render_badge, render_plates
import build_paint_geometry,finish_exterior,tempfile
from finalize_euzo import SOURCE_ID, apply
from approved_adjustments import apply as apply_approved_adjustments

HERE = Path(__file__).resolve().parent
VEHICLE = Path('vehicle/bus') / SOURCE_ID
CAB = VEHICLE / 'cabin/cab_121h4_uk.pmg'
DOOR = VEHICLE / 'cabin/doors_121h4_uk.pmg'
INTERIOR = VEHICLE / 'interior/model'
OUTPUT = 'EUZO_AERO_ACE.scs'


def door_overrides(source, scratch):
    # Apply both UV edits to the same door mesh.
    # Merge only disjoint attribute bytes. The source geometry stays read-only.
    base = (source / DOOR).read_bytes()
    insert, sticker = (scratch / name for name in ('insert.pmg', 'sticker.pmg'))
    insert_uv(source / DOOR, insert)
    sticker_uv(source / DOOR, sticker)
    result = bytearray(base)
    touched = set()
    for patch in (insert, sticker):
        data = patch.read_bytes()
        if len(data) != len(base):
            raise ValueError('Door UV edit changed record layout')
        for index, (old, new) in enumerate(zip(base, data)):
            if old != new:
                if index in touched:
                    raise ValueError('Door UV edits overlap')
                touched.add(index)
                result[index] = new
    return bytes(result)


def run(source, stock, mounts, blender, scratch, early):
    textures = scratch / 'textures'
    textures.mkdir()
    render_plates(textures)
    render_badge(textures)
    tool([str(blender), '--background', '--factory-startup',
                    '--python-exit-code', '1', '--python', str(HERE / 'euzo_textures.py'),
                    '--', 'grid', str(textures)], stage='Rendering texture grid', target=textures)
    skeleton = (source / INTERIOR / 'anim_uk.pmg').read_bytes()
    with tempfile.TemporaryDirectory(prefix='eu3-') as tmp:
        tool([sys.executable, '-B', HERE/'build_paint_geometry.py', early, stock, tmp, blender],
             stage='Building paint geometry', target=early)
        exterior=finish_exterior.finish(source,Path(tmp),scratch/'exterior')
    overrides = {
        **exterior,
        DOOR.as_posix(): door_overrides(source, scratch),
        **{(INTERIOR / clip).as_posix():
           recover(clip, (source / INTERIOR / clip).read_bytes(), skeleton) for clip in CLIPS},
    }
    destination = scratch / 'euzocoach'
    apply(source, textures, destination, stock, overrides)
    apply_approved_adjustments(destination)
    verify_references(destination, stock, mounts)
    for path in destination.rglob('*'):
        if path.suffix.lower() in ('.sii', '.sui', '.mat', '.pmd', '.tobj', '.soundref'):
            if SOURCE_ID.encode() in path.read_bytes().lower() or SOURCE_ID in path.name.lower():
                raise ValueError('Old vehicle ID in the generated MOD: ' + path.name)
    return destination


def verify_references(destination, stock, mounts):
    sys.path.insert(0, str(HERE / 'c/man_base'))
    from scs_references import refs_of

    roots = (destination, stock, mounts)
    files = {p.relative_to(destination).as_posix() for p in destination.rglob('*') if p.is_file()}
    pending = list(sorted(files))
    for key in pending:
        path = next((root / key for root in roots if (root / key).is_file()), None)
        if path is None:
            raise ValueError('Unresolved SCS reference: ' + key)
        if path.suffix.lower() in ('.pmd', '.sii', '.sui', '.mat', '.tobj'):
            for dependency in sorted(refs_of(path) - files):
                files.add(dependency)
                pending.append(dependency)

