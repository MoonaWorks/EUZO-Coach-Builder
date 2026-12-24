import os
from pathlib import Path
import hashlib, re, shutil

from sales_policy import sales
PROJECT=Path("work/driver_stage")
DLC=(Path(os.environ["STOCK"]))
STAGE=Path("work/accessory_stage")
MOD=STAGE/"configured_man"
SOURCE=STAGE/"source"
UK="def/vehicle/bus/man.lions_uk"
STOCK="def/vehicle/bus/man.lions_24"
CABIN="121h4_uk.man.lions_24.cabin"
UK_TOKEN="121h4.man.lions_uk.cabin"
shutil.copytree(PROJECT/"animated_man",MOD,dirs_exist_ok=True)
shutil.copytree(PROJECT/"source",SOURCE,dirs_exist_ok=True)

def write(root,rel,text):
    path=root/rel
    path.parent.mkdir(parents=True,exist_ok=True)
    if isinstance(text,bytes):
        path.write_bytes(text)
    else:
        path.write_text(text,encoding="utf-8")

def add_attribute(text, attributes):
    start=re.search(r'(?m)^accessory_\w+\s*:\s*[.\w]+\s*\{',text)
    assert start
    pos=start.end()
    return text[:pos]+"\n"+attributes+text[pos:]

def root_unit(text):
    return re.search(r'(?m)^accessory_\w+\s*:\s*([.\w]+)',text)[1]

aliases={}
units={}
for path in sorted((MOD/UK).rglob("*.sii")):
    relative=path.relative_to(MOD/UK)
    if len(relative.parts)==1 or relative.parts[0]=="cabin":
        continue
    original=root_unit(path.read_text())
    first,*_,last=original.split(".")
    unique=first+"_uk"
    if len(unique)>12:
        unique=first[:6]+hashlib.sha256(first.encode()).hexdigest()[:3]+"_uk"
    units[original]=f"{unique}.man.lions_24.{last}"
    filename=relative.with_stem(relative.stem+"_uk")
    aliases[f"{UK}/{relative.as_posix()}"]=f"{STOCK}/{filename.as_posix()}"
assert len(set(units.values()))==len(units)

references=re.compile(r'"/('+re.escape(UK)+r'/[^"]+\.sii)"')
def alias_paths(text):
    return references.sub(lambda m:'"/'+aliases.get(m[1],m[1])+'"',text)

for original, destination in aliases.items():
    path=MOD/original
    relative=path.relative_to(MOD/UK)
    text=path.read_text()
    text=alias_paths(text)
    text=re.sub(r'\b[\w.]+\.man\.lions_uk\.[\w.]+\b',lambda m:units.get(m[0],m[0]),text)
    text=re.sub(r'(?m)^\s*suitable_for\[\]: "'+re.escape(UK_TOKEN)+r'"[^\S\n]*\n','\n',text)
    if f'suitable_for[]: "{CABIN}"' not in text:
        text=add_attribute(text,f'\tsuitable_for[]: "{CABIN}"\n')
    text=re.sub(r'@include "([^"/]+)"',lambda m:f'@include "/{UK}/{relative.parent.as_posix()}/{m[1]}"',text)
    write(MOD,destination,text)

# Shared stock accessories must stay stock on the LHD bodies; incompatible
# unreflected options must not remain selectable on the UK body.
slots={Path(p).parent.relative_to(STOCK) for p in aliases.values()}
filtered=[]
for relative in sorted(slots):
    for path in sorted((DLC/STOCK/relative).glob("*.sii")):
        text=path.read_text(encoding="utf-8-sig")
        if not re.search(r'(?m)^accessory_\w+\s*:',text):
            continue
        cabin_rules=re.findall(r'(?m)^\s*suitable_for\[\]: "([^"]+\.cabin)"',text)
        if cabin_rules and not any("*" in name or CABIN==name for name in cabin_rules):
            continue
        text=sales(text,path.relative_to(DLC/STOCK))
        relative=path.relative_to(DLC)
        filtered.append(relative.as_posix())
        write(MOD,relative,add_attribute(text,f'\tconflict_with[]: "{CABIN}"\n'))

stock_cabin=MOD/STOCK/"cabin/121h4_uk.sii"
text=stock_cabin.read_text()
text=re.sub(r'(?m)^\t(?:defaults|overrides)\[\]: "[^"]+"\n','',text)
dealer=MOD/"def/vehicle/bus_dealer/man/man_lions_uk_121h4_440.sii"
defaults=[]
for path in re.findall(r'(?m)^\s*data_path: "/([^"]+)"',dealer.read_text()):
    if path in aliases:
        defaults.append(f'\tdefaults[]: "/{aliases[path]}"')
        if "paint_job/" not in path:
            defaults.append(f'\toverrides[]: "/{aliases[path]}"')
text=add_attribute(text,"\n".join(defaults)+"\n")
# Retain the manufacturer vehicle's data unit and set a complete set of local
# chassis, interior, exterior and trim defaults through this body choice.
text=text.replace(".entrance",".uk_entrance").replace(".shade",".uk_shade")
stock_cabin.write_text(text,encoding="utf-8")

for p in (MOD/"def").rglob("*"):
    if p.is_file():
        write(SOURCE,p.relative_to(MOD),p.read_bytes())
print(f"{len(aliases)} UK alternatives in stock MAN namespace; {len(filtered)} stock options gated only against the UK body.")
print("\n".join(filtered))

