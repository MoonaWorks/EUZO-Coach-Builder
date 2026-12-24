import os
from pathlib import Path
import re, shutil, importlib.util
ROOT=(Path(os.environ["STOCK"]))
STAGE=Path("work/staging")
MOD=STAGE/"mirrored_man"
SOURCE=STAGE/"source"
CONVERTED=Path("work/convert/rsrc/base/@cache")
OLD="man_lions_24"
NEW="man_lions_uk"
DEFS="def/vehicle/bus"
BUS="man.lions_24"
UK="man.lions_uk"
start=f"{DEFS}/{BUS}"
new_start=f"{DEFS}/{UK}"
def write(root, rel, contents):
    dest=root/rel
    dest.parent.mkdir(parents=True,exist_ok=True)
    if isinstance(contents, bytes):
        dest.write_bytes(contents)
    else:
        dest.write_text(contents, encoding="utf-8")
def suffix_uk(path):
    return path.with_stem(path.stem+"_uk")
def swap_side(value):
    return re.sub(r'(^|_)(left|right|l|r)(?=_|\d|$)',lambda m:m[1]+{"l":"r","r":"l","left":"right","right":"left"}[m[2]],value)
def mirror_x(text, fields):
    pattern=r'(?m)(^\s*(?:'+"|".join(fields)+r')(?:\[\])?:\s*\(\s*)(-?)(\d+(?:\.\d+)?)'
    return re.sub(pattern,lambda m:m[1]+("" if m[2] or float(m[3])==0 else "-")+m[3],text)
assets={}
for p in sorted((CONVERTED/"vehicle/bus"/NEW).rglob("*")):
    if not p.is_file(): continue
    rel=p.relative_to(CONVERTED)
    orig=str(rel.as_posix()).replace(NEW,OLD)
    target=suffix_uk(rel).as_posix()
    if p.suffix==".pmd":
        data=(ROOT/orig).read_bytes()
        material=rb'/automat/[a-z0-9]+/[a-z0-9]+\.mat'
        assert re.sub(material,b'@',p.read_bytes())==re.sub(material,b'@',data),orig
    else:
        data=p.read_bytes()
    assets[orig]=target
    write(MOD,target,data)
for p in sorted(Path("work/mirrored").rglob("*")):
    if not p.is_file(): continue
    rel=p.relative_to("work/mirrored")
    text=p.read_text(encoding="utf-8")
    text=re.sub(r'(?m)(^\s*Skeleton: ")([^"]+)(")',lambda m:m[1]+suffix_uk(Path(m[2])).as_posix()+m[3],text)
    text=re.sub(r'(?m)(^ +Name: ")'+re.escape(p.stem)+r'(")',lambda m:m[1]+p.stem+"_uk"+m[2],text,count=1)
    write(SOURCE/suffix_uk(rel).parent,suffix_uk(rel).name,text)
origdefs=ROOT/start
sides={'set_lglass':'set_rglass'}
defs={}
skipped=[]
for p in sorted(origdefs.rglob("*")):
    if not p.is_file(): continue
    rel=p.relative_to(ROOT).as_posix()
    text=p.read_text(encoding="utf-8-sig") if p.suffix in {".sii",".sui",".soundref"} else ""
    suitable=re.findall(r'^\s*suitable_for\[\]: "([^"]+)"',text,re.M)
    if re.search(r'139|6x2',p.stem) or (suitable and all("139" in x for x in suitable)):
        skipped.append(rel)
        continue
    if not any(x in rel for x in ["/ai/"]):
        dest=rel.replace(start,new_start).replace("/set_lglass/","/set_rglass/")
        defs[rel]=dest

def rewrite(text):
    text=re.sub(r'/(?P<path>(?:def|vehicle)/[^"\s|]+)',lambda m:"/"+defs.get(m["path"],assets.get(m["path"],m["path"])),text)
    text=text.replace("man.lions_24","man.lions_uk")
    return text
keys={
 'left_window_anim':'right_window_anim',
 'left_window_stick_anim':'right_window_stick_anim',
 'windscreen_left_shade':'windscreen_right_shade',
 'windscreen_left_shade_anim':'windscreen_right_shade_anim',
 'windscreen_left_shade_stick_anim':'windscreen_right_shade_stick_anim',
 'button_left_blinker':'button_right_blinker','button_right_blinker':'button_left_blinker',
 'indicator_blind_spot_left':'indicator_blind_spot_right','indicator_blind_spot_right':'indicator_blind_spot_left',
}
for rel, target in defs.items():
    p=ROOT/rel
    text=rewrite(p.read_text(encoding="utf-8-sig"))
    text=re.sub(r'(?m)^.*(?:139h6|139_6x24).*\n','',text)
    text=re.sub(r'(?m)^(\s*(?:price|unlock):\s*)\d+',lambda m:m[1]+("1" if "price" in m[1] else "0"),text)
    if p.suffix==".sii":
        text=re.sub(r'(?m)^(\s*name:\s*"[^"]+)(")',r'\1 UK\2',text)
    if p.name=="data.sii":
        text=text.replace('@@series_man_lions_2024@@','@@series_man_lions_2024@@ UK')
        text=text.replace('camera.bumper.man.lions_uk','camera.bumper.man.lions_24')
        text=text.replace('head_light|stock.sii','head_light|led.sii')
        text=text.replace('pin_dir[]: (1, 0, 0)','pin_dir[]: (-1, 0, 0)')
    if p.name=="standard_121h4.sii" and p.parent.name=="interior":
        text=text.replace('speed_limiter_value: 100','speed_limiter_value: 100\n\tleft_hand_traffic: true')
        text=re.sub(r'(\.pane\.)([lr]_[a-z0-9_]+)',lambda m:m[1]+swap_side(m[2]),text)
    if p.name=="glass_121.sui":
        text=re.sub(r'(\.pane\.)([lr]_[a-z0-9_]+)',lambda m:m[1]+swap_side(m[2]),text)
        text=re.sub(r'(?m)(^\s*(?:locator|center_bone|openable_window_bone):\s*)([a-z0-9_]+)',lambda m:m[1]+swap_side(m[2]),text)
    if p.name in {"seat.sui","computers.sui"}:
        text=mirror_x(text,["reflection_offset"])
    if p.name in {"121h4.sii","animations.sui"}:
        text=re.sub(r'(?m)^(\s*)([a-z_]+)(:)',lambda m:m[1]+keys.get(m[2],m[2])+m[3],text)
        text=text.replace('type: windscreen_left_shade','type: windscreen_right_shade')
    write(MOD,target,text)
dealer=f"{DEFS}_dealer/man/man_lions_24_121h4_440.sii"
write(MOD,dealer.replace(OLD,NEW),rewrite((ROOT/dealer).read_text(encoding="utf-8-sig")))
for oculus in ("","_oculus"):
    ca=f"def/camera/units/interior_{OLD}{oculus}.sui"
    text=rewrite((ROOT/ca).read_text(encoding="utf-8-sig"))
    text=mirror_x(text,["head_offset","shake_anim",r"(?:start|end)_head_offset_offset"])
    text=re.sub(r'(?m)(^\s*(?:start|end)_(?:azimuth|left_right_default):\s*)(-?)(\d+(?:\.\d+)?)',lambda m:m[1]+("" if m[2] or float(m[3])==0 else "-")+m[3],text)
    name=Path(ca).name.replace(OLD,NEW)
    write(MOD,ca.replace(OLD,NEW),text)
    oc=".oculus" if oculus else ""
    write(MOD,f"def/camera/camera_storage{oc}.man_lions_uk.sii",'SiiNunit\n{\n@include "units/'+name+'"\n}\n')
write(MOD,"manifest.sii",'''SiiNunit
{
mod_package : .man_lions_uk {
    package_version: "0.1.0"
    display_name: "MAN Lion's Coach UK"
    category[]: "models"
    description_file: "mod_description.txt"
    compatible_versions[]: "1.62.*"
}
}
''')
write(MOD,"mod_description.txt","MAN Lion's Coach 12.1 m 440 UK coach for ETS2 1.62. Requires Coaches DLC.\n")
write(SOURCE,"excluded_13_9m.txt","\n".join(skipped)+"\n")
for p in (MOD/"def").rglob("*"):
    if p.is_file():
        write(SOURCE,p.relative_to(MOD),p.read_bytes())
print(f"{len(defs)} definition files; {len(assets)} renamed model assets; {len(skipped)} excluded 13.9m parts")

