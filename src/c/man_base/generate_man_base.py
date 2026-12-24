"""Build the right-hand-drive MAN base from local game files."""
import os
from pathlib import Path
import argparse, hashlib, os, re, shutil, struct, subprocess, sys

from run_status import tool

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ["STOCK"])
BASE = Path(os.environ["STOCK"])

NAME = "configured_man"
STOCK = Path("def/vehicle/bus/man.lions_24")
VEHICLE = Path("vehicle/bus/man_lions_uk")

def run(script):
    print(f"\n== {script} ==", flush=True)
    subprocess.run([sys.executable, HERE/script], check=True)

def final_changes():
    stage = Path("work/accessory_stage")
    mod, source = stage/NAME, stage/"source"
    cab = STOCK/"cabin/121h4_uk.sii"
    text = (mod/cab).read_text(encoding="utf-8")
    text = text.replace(f'"/{STOCK.as_posix()}/accessory/mirror/standard_plastic_uk.sii"',
                        f'"/{STOCK.as_posix()}/accessory/mirror/camera_paint_uk.sii"')
    text = text.replace(f'"/{STOCK.as_posix()}/accessory/int_display/empty_uk.sii"',
                        f'"/{STOCK.as_posix()}/accessory/int_display/digital_uk.sii"')
    line = f'\tdefaults[]: "/{STOCK.as_posix()}/paint_job/color1_a_uk.sii"'
    assert line in text
    text = text.replace(line, line+"\n"+line.replace("defaults", "overrides"), 1)
    for root in (mod, source):
        (root/cab).write_text(text, encoding="utf-8")

    model = VEHICLE/"interior/model/anim_uk.pmg"
    target = mod/model
    data = bytearray(target.read_bytes())
    stock_data = (BASE/"vehicle/bus/man_lions_24/interior/model/anim.pmg").read_bytes()
    skeleton, = struct.unpack_from("<I", data, 72)
    stock_skeleton, = struct.unpack_from("<I", stock_data, 72)
    assert data[:4] == stock_data[:4] == b"\x15gmP"
    for index in (45,47):
        a, b = skeleton+200*index, stock_skeleton+200*index
        assert data[a:a+8] == stock_data[b:b+8]
    a,b = (skeleton+200*i for i in (45,47))
    data[a:a+8],data[b:b+8] = data[b:b+8],data[a:a+8]
    target.write_bytes(data)
    for name in ("anim_uk.pim", "anim_uk.pis", "indicator_blind_spot_left_uk.pia", "indicator_blind_spot_right_uk.pia"):
        path = source/model.with_name(name)
        updated = re.sub(r'"i_blinds([lr])"',lambda m:'"i_blinds'+{"l":"r","r":"l"}[m[1]]+'"',path.read_text())
        path.write_text(updated,encoding="utf-8")

    count = 0
    for path in sorted((BASE/STOCK/"paint_job").glob("*_a.sii")):
        original = path.read_text(encoding="utf-8-sig")
        line = re.search(r'(?m)^([ \t]*)suitable_for\[\]: "121h4\.man\.lions_24\.cabin"[ \t]*$',original)
        assert line and "139h6.man.lions_24.cabin" not in original
        changed = original[:line.end()]+'\n'+line[1]+'suitable_for[]: "121h4_uk.man.lions_24.cabin"'+original[line.end():]
        for root in (mod, source):
            dest = root/path.relative_to(BASE)
            with dest.open("x",encoding="utf-8") as handle:
                handle.write(changed)
        count += 1
    assert count == 17
    return mod

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scratch", type=Path, help="New directory for the entire rebuild")
    parser.add_argument("--game",type=Path,required=True)
    args=parser.parse_args()
    game=args.game.resolve()
    scratch=args.scratch.resolve()
    if scratch.is_relative_to(ROOT.resolve()) or scratch.is_relative_to(game):
        parser.error("Use a scratch path outside the ETS2 installation and tool root.")
    archives=[game/name for name in ("base.scs","base_share.scs","base_vehicle.scs","dlc_bus.scs")]
    if not all(p.is_file() for p in archives) or not BASE.is_dir():
        parser.error("The 1.62 extracted data and installed game archives are required.")
    scratch.mkdir(parents=True,exist_ok=False)
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    os.chdir(scratch)
    Path("work").mkdir()
    run("inventory.py")
    run("mirror.py")
    convert=Path("work/convert").resolve()
    original=Path(os.environ["CONVERSION"])
    shutil.copytree(original/"bin",convert/"bin")
    shutil.copytree(original/"base",convert/"base")
    shutil.copytree(Path("work/mirrored/vehicle"),convert/"base/vehicle",dirs_exist_ok=True)
    folder=convert/"bin/win_x64/tools"
    tool([folder/"resconvert.exe","-update","-root","base"], cwd=folder,
         stage="Converting MAN resources", target=convert/"base", heartbeat=False,
         stage_log=Path("work/convert.log"))
    run("stage.py")
    cmd=[Path(os.environ["PIX"])]
    for archive in archives:
        cmd.extend(["-b",archive])
    cmd.extend(["-extract_d","/asset/character/human/driver_bus","-e",Path("work/native_driver").resolve()])
    tool(cmd,stage="Extracting driver resources",target="/asset/character/human/driver_bus",heartbeat=False)
    run("prepare_driver_animations.py")
    run("configure_man_accessories.py")
    mod=final_changes()
    print(mod.resolve())

if __name__ == "__main__":
    main()


