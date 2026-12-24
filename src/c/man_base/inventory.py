import os
from pathlib import Path
import re, struct, concurrent.futures
from run_status import tool
ROOT=(Path(os.environ["STOCK"]))
PIX=(Path(os.environ["PIX"]))
OUT=Path("work/pix").resolve()
MODEL="vehicle/bus/man_lions_24"
DEF=ROOT/"def/vehicle/bus/man.lions_24"
texts=[p.read_text(encoding="utf-8-sig") for p in DEF.rglob("*") if p.suffix in (".sii",".sui") and not re.search(r'139|6x2',p.stem)]
refs=set(re.findall(r'"/('+MODEL+r'/[^"]+)\.pm[dc]"',"\n".join(texts)))
refs={r for r in refs if not re.search(r'139|6x2',r)}
anim={f"{MODEL}/cabin/{model}":[name] for model,name in [('doors_121h4','entrance_anim_121h4'),('wiper','wiper_anim'),('win_open','left_window_anim'),('windscreen','windscreen_shade_anim')]}
anim[MODEL+"/interior/model/anim"]=sorted({p.stem for p in (ROOT/MODEL/"interior/model").glob("*.pma")})
driver=ROOT/"asset/character/human/driver_bus"
for model in driver.glob("*/driver.pmd"):
    if (model.parent/"man_lions_coach_2024_ani.pma").exists():
        anim[model.relative_to(ROOT).with_suffix("").as_posix()]=["man_lions_coach_2024_ani"]
refs|=anim.keys()
def convert(model):
    output=tool([PIX,"-b",ROOT,"-m","/"+model,*anim.get(model,[]),"-e",OUT],
                stage="Converting MAN model",target=model,capture=True,heartbeat=False).decode(errors="replace")
    if "<error>" in output.lower() or not (OUT/(model+".pim")).is_file():raise RuntimeError((model,output[-600:]))
    return model, [line for line in output.splitlines() if line.startswith(("[model]","<error>","<warning> [animation]"))]
with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
    for model,lines in pool.map(convert, sorted(refs)):
        print(model, *lines, sep="\n  ")


