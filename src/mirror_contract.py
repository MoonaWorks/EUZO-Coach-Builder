"""Map physical and F2 mirrors to the checked original side assignments."""
import re
import struct
from model_locators import locator_hooks

SIDE_CONTRACT = {'close_1x2':-1, 'far_1x2':1}
F2_CONTRACT = {'cam_d':-1,'cam_ds':-1,'cam_p':1,'cam_ps':1}


def physical_slots(geometry, descriptor, material_bytes):
    header=struct.unpack_from('<28i',geometry)
    if geometry[:4]!=bytes((21,103,109,80)) or struct.unpack_from('<I',descriptor,8)[0]!=1:
        raise ValueError('Unsupported mirror model format')
    table,=struct.unpack_from('<I',descriptor,56)
    records={}
    for i in range(header[1]):
        row=struct.unpack_from('<25i',geometry,header[21]+100*i)
        slot=table+4*row[4]
        offset,=struct.unpack_from('<I',descriptor,slot)
        material=descriptor[offset:].split(bytes(1),1)[0].decode('utf-8')
        kind=re.search(rb'/environment/mirror/(close_1x2|far_1x2)\.tobj',material_bytes(material.lstrip('/')))
        if kind is None:
            continue
        tag=kind[1].decode()
        mean=sum(struct.unpack_from('<f',geometry,row[16]+j*row[15])[0] for j in range(row[1]))
        if tag in records or not mean or row[3]!=1:
            raise ValueError('Ambiguous physical mirror: '+tag)
        records[tag]=(slot,-1 if mean<0 else 1)
    if records.keys()!=SIDE_CONTRACT.keys():
        raise ValueError('Incomplete physical mirrors')
    return records


def apply_physical(geometry, descriptor, material_bytes):
    records=physical_slots(geometry,descriptor,material_bytes)
    if all(records[tag][1]==side for tag,side in SIDE_CONTRACT.items()):
        return descriptor
    if not all(records[tag][1]==-side for tag,side in SIDE_CONTRACT.items()):
        raise ValueError('Unknown physical mirror configuration')
    first,second=(records[tag][0] for tag in SIDE_CONTRACT)
    updated=bytearray(descriptor)
    updated[first:first+4]=descriptor[second:second+4]
    updated[second:second+4]=descriptor[first:first+4]
    return bytes(updated)


def apply_f2(geometry):
    start,=struct.unpack_from('<I',geometry,80)
    locators=locator_hooks(geometry)
    offsets={name:start+44*i for i,(name,_) in enumerate(locators) if name in F2_CONTRACT}
    if offsets.keys()!=F2_CONTRACT.keys() or len(locators)!=4:
        raise ValueError('Unknown F2 locator configuration')
    if all(struct.unpack_from('<f',geometry,offsets[n]+8)[0]*side>0 for n,side in F2_CONTRACT.items()):
        return geometry
    if not all(struct.unpack_from('<f',geometry,offsets[n]+8)[0]*side<0 for n,side in F2_CONTRACT.items()):
        raise ValueError('Unknown F2 locator sides')
    updated=bytearray(geometry)
    for first,second in [('cam_d','cam_p'),('cam_ds','cam_ps')]:
        a,b=offsets[first],offsets[second]
        updated[a:a+8]=geometry[b:b+8]
        updated[b:b+8]=geometry[a:a+8]
    return bytes(updated)

def apply_front_mirror_uv(geometry, descriptor, material_bytes):
    """Restore V on the front 1x1 mirror only, leaving the side mirrors intact."""
    head = struct.unpack_from('<28i', geometry)
    table, = struct.unpack_from('<I', descriptor, 56)
    result = bytearray(geometry)
    matches = 0
    for i in range(head[1]):
        row = struct.unpack_from('<25i', geometry, head[21] + 100*i)
        offset, = struct.unpack_from('<I', descriptor, table + 4*row[4])
        path = descriptor[offset:].split(bytes(1), 1)[0].decode('utf-8')
        if b'/environment/mirror/front_1x1.tobj' not in material_bytes(path.lstrip('/')):
            continue
        if row[3] != 1 or row[0] != 243:
            raise ValueError('Unexpected front mirror UV layout')
        matches += 1
        for j in range(row[1]):
            at = row[18] + j*row[15] + 4
            v, = struct.unpack_from('<f', geometry, at)
            struct.pack_into('<f', result, at, 1.-v)
    if matches != 1:
        raise ValueError('Expected one front mirror surface')
    return bytes(result)


def apply_standard_cameras(geometry):
    """Mirror the two side camera transforms, preserving names and other views."""
    start, = struct.unpack_from('<I', geometry, 80)
    result = bytearray(geometry)
    needed = {'cam_d': 1, 'cam_p': -1}
    found = set()
    for i, (name, hook) in enumerate(locator_hooks(geometry)):
        if name not in needed:
            continue
        offset = start + 44*i + 8
        x, y, z, scale, qw, qx, qy, qz = struct.unpack_from('<8f', geometry, offset)
        if x*needed[name] <= 0 or scale != 1 or hook is not None:
            raise ValueError('Unexpected side camera transform: '+name)
        struct.pack_into('<8f', result, offset, -x, y, z, scale, qw, qx, -qy, -qz)
        found.add(name)
    if found != needed.keys():
        raise ValueError('Missing side camera transform')
    return bytes(result)
