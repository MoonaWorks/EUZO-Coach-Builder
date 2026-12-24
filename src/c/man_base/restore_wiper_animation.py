import os
from pathlib import Path
import re

project = Path('Project/sticker_wiper_man')
stock = Path(os.environ['STOCK'])
cabin = Path('def/vehicle/bus/man.lions_uk/cabin/121h4.sii')
stock_def = stock / 'def/vehicle/bus/man.lions_24/cabin/121h4.sii'
pattern = rb'(?m)^([ \t]*wiper_(?:model|anim):[ \t]*")([^"]+)(")'
stock_refs = {line.split(b':')[0].strip(): value for line,value,_ in re.findall(pattern,stock_def.read_bytes())}
assert len(stock_refs) == 2
for value in stock_refs.values():
    asset = stock / value.decode().lstrip('/')
    assert asset.is_file()
    if asset.suffix == '.pmd':
        assert asset.with_suffix('.pmg').is_file()

old = (project / cabin).read_bytes()
def replace(match):
    prefix, path, quote = match.groups()
    assert path.startswith(b'/vehicle/bus/man_lions_uk/cabin/')
    return prefix + stock_refs[prefix.split(b':')[0].strip()] + quote
new, count = re.subn(pattern, replace, old)
assert count == 2
(project / cabin).write_bytes(new)
