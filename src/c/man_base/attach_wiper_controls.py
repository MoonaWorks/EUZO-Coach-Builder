import os
from pathlib import Path
import re

root = Path(os.environ['STOCK'])
mod = Path('Project/sticker_wiper_man')
stock = Path(os.environ['STOCK'])
bus = mod / 'def/vehicle/bus'
independent = bus / 'man.lions_uk/cabin/121h4.sii'
shared = bus / 'man.lions_24/cabin/121h4_uk.sii'
panel = 'accessory/r_panel/standard_paint.sii'
independent_panel = bus / 'man.lions_uk' / panel
shared_panel = bus / 'man.lions_24' / panel

wiper = re.compile(rb'(?m)^([ \t]*wiper_(?:model|anim):\s*")([^"]+)(")')
def refs(data):
    return [path for _,path,_ in wiper.findall(data)]
stock_refs = refs((stock/'def/vehicle/bus/man.lions_24/cabin/121h4.sii').read_bytes())
assert len(stock_refs) == 2 and refs(independent.read_bytes()) == stock_refs
model, animation = [stock / ref.decode().lstrip('/') for ref in stock_refs]
assert all(p.is_file() for p in (model,model.with_suffix('.pmg'),animation))
unlock = re.compile(rb'(?m)^([ \t]*unlock:\s*)(\d+)')
assert unlock.search(shared_panel.read_bytes())[2] == b'0'
old_shared = shared.read_bytes()
assert len(refs(old_shared)) == 2
replacement = iter(stock_refs)
new_shared = wiper.sub(lambda m: m[1]+next(replacement)+m[3],old_shared)
old_panel = independent_panel.read_bytes()
assert unlock.search(old_panel)[2] == b'7'
new_panel, count = unlock.subn(lambda m:m[1]+b'0',old_panel)
assert count == 1
shared.write_bytes(new_shared)
independent_panel.write_bytes(new_panel)
assert refs(shared.read_bytes()) == refs(independent.read_bytes()) == stock_refs
assert unlock.search(independent_panel.read_bytes())[2] == unlock.search(shared_panel.read_bytes())[2] == b'0'
print('Verified stock exterior wipers and painted rear panel unlock 0 for both vehicle routes.')

