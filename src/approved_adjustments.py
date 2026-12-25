"""Apply the approved door, DRL and lighting adjustments to generated EUZO files."""

import json
from pathlib import Path
import struct

import numpy as np

from model_locators import locator_hooks
from pmg import M


HERE = Path(__file__).resolve().parent
VEHICLE = Path("vehicle/bus/euzocoach")
DOOR = VEHICLE / "cabin/doors_121h4_uk.pmg"
HEADLAMP = VEHICLE / "accessory/f_light/standard_led.pmg"
CAB = VEHICLE / "cabin/cab_121h4_uk.pmg"
HOOKS = Path("unit/hookup/vehicle/flare/euzocoach_side_plate.sii")


def uv_patch(model, piece, updates, expected_faces):
    touched = np.isin(model.t(piece), list(updates))
    if (touched.any(axis=1) != touched.all(axis=1)).any() or touched.all(axis=1).sum() != expected_faces:
        raise ValueError(f"Unexpected face coverage in {model.q.name}")
    result = bytearray(model.d)
    stride = int(model.p[piece, 15])
    start = int(model.p[piece, 18]) + 8
    for index, uv in updates.items():
        struct.pack_into("<2f", result, start + stride * int(index), *uv)
    return result


def door_uv(model):
    piece = 2
    keys = np.column_stack((model.x(piece), model.uv(piece, 1)))
    updates = {}
    records = json.loads((HERE / "approved_door_uv.json").read_text(encoding="utf8"))
    for before, after in records:
        vertices = np.flatnonzero(np.max(np.abs(keys - before), axis=1) < 2e-6)
        if not len(vertices):
            raise ValueError("Could not match an approved door UV vertex")
        for vertex in vertices:
            if vertex in updates and not np.allclose(updates[vertex], after, atol=1e-7, rtol=0):
                raise ValueError("Conflicting approved door UV coordinates")
            updates[vertex] = after
    if len(updates) != 57:
        raise ValueError("Unexpected approved door UV vertex count")
    return uv_patch(model, piece, updates, expected_faces=27)


def drl_uv(model):
    uv = model.uv(0, 1)
    vertices = np.flatnonzero(np.isin(uv[:, 0], [.5625, 1.5625]) & (uv[:, 1] == .5))
    positions = model.x(0)[vertices, 0]
    if len(vertices) != 4668 or sum(positions < 0) != 2334 or sum(positions > 0) != 2334:
        raise ValueError("Unexpected Y-shaped DRL geometry")
    return uv_patch(model, 0, dict.fromkeys(vertices, (4.5625, .5)), expected_faces=9328)


def unit(vector):
    return vector / np.linalg.norm(vector)


def rotate(quaternion, vector):
    scalar, axis = quaternion[0], quaternion[1:]
    return vector + 2 * np.cross(axis, np.cross(axis, vector) + scalar * vector)


def aim(direction):
    forward = np.array((0., 0., -1.))
    direction = unit(direction)
    return unit(np.r_[1 + forward @ direction, np.cross(forward, direction)])


def plate_model(root, country, extension):
    return root / VEHICLE / f"accessory/r_{country}_plate/r_{country}_plate.{extension}"


def cab_lights(root, model):
    header = model.h.copy()
    hooks = locator_hooks(model.d)
    by_name = {name: (int(header[20]) + 44 * index, hook)
               for index, (name, hook) in enumerate(hooks)}
    prefix = bytearray(model.d[:header[22]])
    pool = bytearray(model.d[header[22]:header[24]])

    def transform(name):
        offset, _ = by_name[name]
        values = np.array(struct.unpack_from("<8f", prefix, offset + 8))
        return values[:3], values[3], values[4:]

    def attach(name, expected, hook, direction):
        offset, old_hook = by_name[name]
        if old_hook != expected:
            raise ValueError(f"Unexpected lamp hookup for {name}: {old_hook}")
        key = hook.encode("ascii") + b"\0"
        if key not in pool:
            pool.extend(key)
        struct.pack_into("<4f", prefix, offset + 24, *aim(direction))
        struct.pack_into("<i", prefix, offset + 40, pool.index(key))

    origin, scale, rotation = transform("r_jp_plate")
    for name, country in (("lp171", "jp"), ("lp173", "uk")):
        center = M(plate_model(root, country, "pmg")).x(0).mean(0)
        target = origin + rotate(rotation, center * scale)
        position, _, _ = transform(name)
        attach(name, "flare.vehicle.lp", "flare.vehicle.euzo_plate", target - position)
    for name in ("side171", "side173"):
        position, _, _ = transform(name)
        direction = np.array((np.sign(position[0]) * .66, -1., 0.))
        attach(name, "flare.vehicle.parkl", "flare.vehicle.euzo_side", direction)

    pool += bytes(-len(pool) % 4)
    delta = len(pool) - int(header[24] - header[22])
    header[23] = len(pool)
    header[24] += delta
    header[26] += delta
    prefix[:112] = header.tobytes()
    for index in range(header[1]):
        offset = int(header[21]) + 100 * index
        entry = np.frombuffer(prefix, dtype="<i4", count=25, offset=offset)
        offsets = entry[16:25]
        offsets[offsets >= 0] += delta
    return prefix + pool + model.d[model.h[24]:]


def plate_material(path):
    material = path.read_bytes()
    if b'eut2.dif.rfx' not in material or b'.tobj" }' not in material:
        raise ValueError(f"Unexpected rear plate material: {path.name}")
    return (material.replace(b'eut2.dif.rfx', b'eut2.dif.spec.rfx')
            .replace(b' diffuse :', b' additional_ambient : 0\n reflection : 0\n diffuse :')
            .replace(b'.tobj" }', b'.tobj"\n  u_address : clamp\n  v_address : clamp\n }'))


def apply(root):
    """Modify only the freshly generated MOD before its reference validation."""
    updates = {
        root / DOOR: door_uv(M(root / DOOR)),
        root / HEADLAMP: drl_uv(M(root / HEADLAMP)),
        root / CAB: cab_lights(root, M(root / CAB)),
    }
    for country in ("jp", "uk"):
        path = plate_model(root, country, "mat")
        updates[path] = plate_material(path)
    hook_path = root / HOOKS
    if hook_path.exists():
        raise ValueError(f"Duplicate side and plate lamp definition: {hook_path}")
    hook_path.parent.mkdir(parents=True, exist_ok=True)
    hook_path.write_bytes((HERE / HOOKS.name).read_bytes())
    for path, data in updates.items():
        path.write_bytes(data)
