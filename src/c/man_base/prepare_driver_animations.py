import os
from pathlib import Path
import re, shutil, struct
from native_driver import driver_animation, native_animation, native_door_geometry, pmg_hash
BASE=(Path(os.environ["STOCK"]))
STOCK=BASE/"vehicle/bus/man_lions_24"
CACHE=Path("work/convert/rsrc/base/@cache/vehicle/bus/man_lions_uk")
W=Path("work/driver_stage")
MOD=W/"animated_man"
SOURCE=W/"source"
PREV=Path("work/staging")
V="vehicle/bus/man_lions_uk"
UKDEF="def/vehicle/bus/man.lions_uk"
EUDEF="def/vehicle/bus/man.lions_24"
shutil.copytree(PREV/"mirrored_man",MOD,dirs_exist_ok=True)
shutil.copytree(PREV/"source",SOURCE,dirs_exist_ok=True)
def write(root,rel,data):
    file=root/rel
    file.parent.mkdir(exist_ok=True,parents=True)
    if isinstance(data,bytes):
        file.write_bytes(data)
    else:
        file.write_text(data,encoding="utf-8")

for rel in ["cabin/cab_121h4.pmg","chassis/chs_121_4x2.pmg"]:
    path=Path(rel)
    target=path.with_stem(path.stem+"_uk")
    write(MOD,Path(V)/target,(CACHE/rel).read_bytes())
    source=Path("work/mirrored")/V/path.with_suffix(".pim")
    target=target.with_suffix(".pim")
    text=source.read_text()
    text=text.replace(f'Name: "{path.stem}"',f'Name: "{target.stem}"',1)
    write(SOURCE,Path(V)/target,text)

skeletons={"entrance_anim_121h4":"doors_121h4","wiper_anim":"wiper","left_window_anim":"win_open","windscreen_shade_anim":"windscreen"}
door_path=Path("cabin/doors_121h4.pmg")
door_source=(STOCK/door_path).read_bytes()
door_hash=pmg_hash((CACHE/door_path).read_bytes())
write(MOD,Path(V)/door_path.with_stem("doors_121h4_uk"),native_door_geometry(door_source,door_hash))

for p in sorted(STOCK.rglob("*.pma")):
    if "139" in p.stem:
        continue
    rel=p.relative_to(STOCK)
    target=MOD/V/rel.with_stem(p.stem+"_uk")
    if not target.is_file():
        continue
    skeleton_name=skeletons[p.stem] if rel.parts[0]=="cabin" else "anim"
    old_skel=STOCK/rel.parent/(skeleton_name+".pmg")
    new_skel=MOD/V/rel.parent/(skeleton_name+"_uk.pmg")
    original=p.read_bytes()
    assert original[12:20]==pmg_hash(old_skel.read_bytes()),p
    target.write_bytes(native_animation(original,pmg_hash(new_skel.read_bytes())))

native=Path("work/native_driver/asset/character/human/driver_bus")
data=Path("work/pix/vehicle/bus/man_lions_24/cabin/cab_121h4.pim").read_text()
slot=re.search(r'Name: "interior"\s+Index: \d+\s+Position: \( &(\w+)',data)[1]
seat_x=struct.unpack(">f",bytes.fromhex(slot))[0]
for driver in ("woman","man"):
    name="man_lions_coach_2024_ani"
    base=native/driver
    original=(base/(name+".pma")).read_bytes()
    fixed=driver_animation(original,pmg_hash((base/"driver.pmg").read_bytes()),-2*seat_x)
    write(MOD,f"{V}/driver/{driver}/{name}_uk.pma",fixed)

data=MOD/UKDEF/"data.sii"
text=data.read_text()
text=text.replace("/asset/character/human/driver_bus/$driver_type$/man_lions_coach_2024_ani.pma",f"/{V}/driver/$driver_type$/man_lions_coach_2024_ani_uk.pma")
data.write_text(text,encoding="utf-8")

cab=MOD/UKDEF/"cabin/121h4.sii"
text=re.sub(r'(?m)^(\s*name:\s*)"[^"]+"',r'\1"12.1m UK"',cab.read_text(),count=1)
cab.write_text(text,encoding="utf-8")

# A new, uniquely named stock-catalog entry, with no overlay of the DLC body files.
stock_cab=text.replace("121h4.man.lions_uk.cabin","121h4_uk.man.lions_24.cabin")
stock_cab=stock_cab.replace('@include "sound.sui"',f'@include "/{UKDEF}/cabin/sound.sui"')
choice=[
    f"{UKDEF}/data.sii",
    f"{UKDEF}/chassis/121_4x2.sii",
    f"{UKDEF}/interior/standard_121h4.sii",
    f"{UKDEF}/engine/d2676_324.sii",
]
insertion="".join(f'\toverrides[]: "/{path}"\n' for path in choice)
stock_cab=stock_cab.replace("\tdrl_with_headlights:",insertion+"\n\tdrl_with_headlights:")
write(MOD,f"{EUDEF}/cabin/121h4_uk.sii",stock_cab)
for unit in (MOD/UKDEF).rglob("*.sii"):
    text=unit.read_text()
    pattern=r'(?m)^(\s*)suitable_for\[\]: "121h4\.man\.lions_uk\.cabin"'
    updated=re.sub(pattern,r'\g<0>\n\1suitable_for[]: "121h4_uk.man.lions_24.cabin"',text)
    if updated!=text:
        unit.write_text(updated,encoding="utf-8")

for path in (MOD/"def").rglob("*"):
    if path.is_file():
        write(SOURCE,path.relative_to(MOD),path.read_bytes())
print(f"Driver offsets: {seat_x:+.6f} m to {-seat_x:+.6f} m; correction {-2*seat_x:+.6f} m")
print("Native model/animation patches and stock body menu definition staged.")

