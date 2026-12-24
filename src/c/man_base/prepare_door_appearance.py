import os
import os
from pathlib import Path
import re
import shutil

root = Path(os.environ['STOCK'])
project = Path('Project').resolve()
stock = Path(os.environ['STOCK'])
base = project / 'door_man'
output = project / 'styled_man'
stage = Path('work/styled_man')
bus = Path('def/vehicle/bus')
shared = bus / 'man.lions_24'
independent = bus / 'man.lions_uk'
categories = ['head_light'] + ['accessory/' + name for name in (
    'f_bumper', 'r_bumper', 'f_light', 'r_light', 'f_intake_cab', 'f_intake_bar',
    'f_badge', 'f_logo', 'f_wnd_frame', 'r_badge', 'r_logo', 'r_panel', 's_badge',
    'f_mudflap', 'r_mudflap', 'warnsticker', 'bus_panel', 'tank', 'steering_w',
)]
assert not output.exists()
shutil.copytree(base, stage)
references = {}
removed = set()
restored = 0
for category in categories:
    for path in (stage / shared / category).glob('*.sii'):
        relative = path.relative_to(stage)
        if path.stem.endswith('_uk'):
            replacement = relative.with_name(path.stem.removesuffix('_uk') + '.sii')
            assert (stock / replacement).is_file(), replacement
            references['/' + relative.as_posix()] = '/' + replacement.as_posix()
            removed.add(relative)
            path.unlink()
            continue
        original = (stock / relative).read_bytes()
        if relative.name == 'dead_angle_warning_121h4.sii':
            original, count = re.subn(
                rb'(\tsuitable_for\[\]: "121h4\.man\.lions_24\.cabin")(\r?\n)',
                rb'\1\2\tsuitable_for[]: "121h4_uk.man.lions_24.cabin"\2', original)
            assert count == 1
            path.write_bytes(original)
        else:
            path.unlink()
    for path in (stage / independent / category).glob('*.sii'):
        source = stock / shared / category / path.name
        original = source.read_text(encoding='utf-8-sig')
        original, count = re.subn(r'(?m)^([\w_]+\s*:\s*\w+)\.man\.lions_24\.', r'\1.man.lions_uk.', original)
        assert count == 1, source
        original = original.replace('"121h4.man.lions_24.cabin"', '"121h4.man.lions_uk.cabin"')
        path.write_text(original, encoding='utf-8')
        restored += 1

for path in (stage / 'def').rglob('*.sii'):
    data = path.read_bytes()
    modified = data
    for old, new in references.items():
        old, new = old.encode(), new.encode()
        modified = re.sub(rb'(?m)^\s*overrides\[\]:\s*"' + re.escape(old) + rb'"[^\S\r\n]*\r?\n', b'', modified)
        modified = modified.replace(b'"' + old + b'"', b'"' + new + b'"')
    if modified != data:
        path.write_bytes(modified)

def resolved(reference):
    assert reference.startswith('/')
    rel = Path(reference[1:])
    return (stage / rel).is_file() or (stock / rel).is_file()

for path in (stage / 'def').rglob('*.sii'):
    text = path.read_text(encoding='utf-8-sig')
    for ref in re.findall(r'^\s*(?:defaults\[\]|overrides\[\]|data_path):\s*"(/def/[^"]+)"', text, re.M):
        assert resolved(ref), (path, ref)
        assert ref not in references
for p in [shared / 'cabin/121h4_uk.sii', independent / 'cabin/121h4.sii']:
    text = (stage / p).read_text()
    assert 'doors: 2' in text and 'type: entrance_doors' in text
    for ref in re.findall(r'"(/vehicle/[^"]+(?:doors_121h4_uk\.pmd|entrance_anim_121h4_uk\.pma))"', text):
        assert resolved(ref)
    assert len(re.findall(r'"(/vehicle/[^"]+(?:doors_121h4_uk\.pmd|entrance_anim_121h4_uk\.pma))"', text)) == 2
for p in (stage / independent / 'accessory/tank').glob('*.sii'):
    assert p.name in ('400l.sii', '525l.sii')
for key in ('mirror','rv_mirror','codrv_seat','p_seats','carpet','curtains','int_display','intlight_bgr','tpanel'):
    for p in (base / independent / 'accessory' / key).glob('*.sii'):
        assert (stage / p.relative_to(base)).read_bytes() == p.read_bytes()


asset = stage / 'vehicle/bus/man_lions_uk/accessory'
folders = [asset / name for name in ('f_light', 'r_light', 'f_mudflap', 'r_mudflap', 'warnsticker')]
targets = {p for folder in folders for p in folder.iterdir()}
needles = [('/' + folder.relative_to(stage).as_posix() + '/').encode() for folder in folders]
for path in stage.rglob('*'):
    if path.is_file() and path not in targets:
        payload = path.read_bytes()
        assert not any(needle in payload for needle in needles), path
for path in targets:
    assert path.is_file() and path.suffix in ('.pmd', '.pmg', '.pmc')
    assert path.resolve().is_relative_to(asset.resolve())
    path.unlink()
for folder in folders:
    folder.rmdir()

shutil.copytree(stage, output)
for p in stage.rglob('*'):
    if p.is_file():
        assert (output / p.relative_to(stage)).read_bytes() == p.read_bytes()
print(f'{len(categories)} categories, {len(removed)} removed duplicate definitions, {restored} stock-based independent definitions.')
print(output)

