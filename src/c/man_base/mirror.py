import os
from pathlib import Path
import re, struct, shutil, collections
SRC=Path("work/pix")
DST=Path("work/mirrored")
OLD="man_lions_24"
NEW="man_lions_uk"
hexword=r"&[0-9a-fA-F]{8}"
def neg(token):
    return f"&{int(token[1:],16)^0x80000000:08x}" if int(token[1:],16)&0x7fffffff else "&00000000"
def number(token):
    return struct.unpack(">f",bytes.fromhex(token[1:]))[0]
def encode(value):
    return "&"+struct.pack(">f",value).hex()
def flip(line, indices):
    words=list(re.finditer(hexword,line))
    if not words:
        return line
    for i in sorted(indices,reverse=True):
        a,b=words[i].span()
        line=line[:a]+neg(line[a:b])+line[b:]
    return line
def matrix(match):
    return flip(match[0],(1,2,3,4,8,12))
def side(name):
    wheel=re.fullmatch(r"(wheel_[ab]_)([01])",name)
    if wheel:
        return wheel[1]+str(1-int(wheel[2]))
    contact=re.fullmatch(r"(wp_)([0-3])(_4x2)?",name)
    if contact:
        return contact[1]+str(int(contact[2])^1)+(contact[3] or "")
    if name in {"r_panel","r_badge","r_logo","r_bumper","r_lp","r_light","r_grill","r_mudflap"}:
        return name
    if name.startswith("light_"):
        if name in ("light_brl1","light_brl2"):
            return {"light_brl1":"light_brl2","light_brl2":"light_brl1"}[name]
        if name in ("light_brr","light_brl"):
            return {"light_brr":"light_brl","light_brl":"light_brr"}[name]
        for pair in [("light_revr","light_revl"),("light_blsr","light_blsl")]:
            for src,dst in (pair,pair[::-1]):
                if name.startswith(src):
                    return dst+name[len(src):]
        return name
    if name in ("set_lglass","set_rglass"):
        return {"set_lglass":"set_rglass","set_rglass":"set_lglass"}[name]
    return re.sub(r'(^|_)(left|right|l|r)(?=_|\d|$)',lambda m:m[1]+{"l":"r","r":"l","left":"right","right":"left"}[m[2]],name)
def named(block, pattern):
    return re.sub(pattern,lambda m:m[1]+side(m[2])+m[3],block)
tri=r'^(\s*\d+\s*\(\s*)(\d+)(\s+)(\d+)(\s+)(\d+)(\s*\))'
def reverse(m):
    return m[1]+m[2]+m[3]+m[6]+m[5]+m[4]+m[7]
streams=re.compile(r'(?m)^( +)Stream \{\n.*?^\1\}',re.S|re.M)
pieces=re.compile(r'(?ms)^Piece \{\n.*?^\}')
triangles=re.compile(r'(?m)^( +)Triangles \{\n.*?^\1\}',re.S|re.M)
def lettering_uv(piece):
    # Each connected island has its own atlas bounds.
    uv=next((m for m in streams.finditer(piece) if 'Tag: "_UV0"' in m[0]),None)
    faces=triangles.search(piece)
    if not uv or not faces:
        return piece
    values=[tuple(map(number,re.findall(hexword,l))) for l in uv[0].splitlines() if re.search(hexword,l)]
    parent=list(range(len(values)))
    def get(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    position=next(m for m in streams.finditer(piece) if 'Tag: "_POSITION"' in m[0])
    points=[tuple(re.findall(hexword,l)) for l in position[0].splitlines() if re.search(hexword,l)]
    index={}
    for i,(point,texcoord) in enumerate(zip(points,values)):
        key=(point,texcoord)
        parent[i]=index.setdefault(key,i)
    for f in re.finditer(tri,faces[0],re.M):
        a,b,c=map(int,[f[2],f[4],f[6]])
        parent[get(b)]=get(a)
        parent[get(c)]=get(a)
    limits=collections.defaultdict(list)
    for i,(u,v) in enumerate(values):
        limits[get(i)].append(u)
    centers={k:min(v)+max(v) for k,v in limits.items()}
    rows=iter(encode(centers[get(i)]-u) for i,(u,v) in enumerate(values))
    corrected=re.sub(hexword+r'(?=\s+'+hexword+r'\s*\))',lambda _:next(rows),uv[0])
    return piece[:uv.start()]+corrected+piece[uv.end():]
def lamp_uv(piece):
    def swap_tiles(stream):
        if '"_TEXCOORD1"' not in stream[0]:
            return stream[0]
        def change(m):
            u=number(m[2])
            tile=int(u//1)
            return m[1]+encode(u+(1 if tile%2==0 else -1))+m[3] if 0<=tile<=3 else m[0]
        return re.sub(r'(\d+[ \t]+\([ \t]*)('+hexword+r')([ \t]+)',change,stream[0])
    return streams.sub(swap_tiles,piece)
def transform_piece(piece, names, lamps):
    def stream(m):
        tag=re.search(r'Tag: "([^"]+)"',m[0])
        if tag and tag[1] in {"_POSITION","_NORMAL","_TANGENT"}:
            indices=(0,3) if tag[1]=="_TANGENT" else (0,)
            return "\n".join(flip(line,indices) for line in m[0].split("\n"))
        return m[0]
    idx=re.search(r'^ +Material: (\d+)',piece,re.M)
    if idx and int(idx[1]) in names:
        piece=lettering_uv(piece)
    if idx and int(idx[1]) in lamps:
        piece=lamp_uv(piece)
    piece=streams.sub(stream,piece)
    return triangles.sub(lambda m: re.sub(tri,reverse,m[0],flags=re.M),piece)
def locator(m, path):
    if re.search(r'Name: "shadow_x_(?:ori|crn)"',m[0]):
        return m[0]
    block=named(m[0],r'(Name: ")([^"]+)(")')
    if path.parent.name!="r_light":
        block=re.sub(r'(Hookup: "flare\.vehicle\.)([lr])(blinkerl")',lambda h:h[1]+{"l":"r","r":"l"}[h[2]]+h[3],block)
    return "\n".join(flip(line,(0,)) if "Position:" in line else flip(line,(2,3)) if "Rotation:" in line else line for line in block.split("\n"))
def skin(m):
    block=m[0]
    block=re.sub(r'(?m)^([ ]+\d+ +\( \( &[^\n]*)',lambda v:flip(v[0],(0,)),block)
    count=len(re.findall(r'Weights: 0[ \t]*$',block,re.M))
    if count:
        block=re.sub(r'Weights: 0[ \t]*$', "Weights: 1      0    &3f800000",block,flags=re.M)
        block=re.sub(r'TotalWeightCount: (\d+)',lambda v:f'TotalWeightCount: {int(v[1])+count}',block)
    return block
def transform_text(path,text):
    if path.suffix in {".pim",".pic"}:
        glyphs=set()
        lamps=set()
        if path.suffix==".pim":
            pit=path.with_suffix(".pit").read_text(encoding="utf-8-sig")
            lamps={int(i) for i in re.findall(r'Alias: "mat_(\d+)[^"]*"\s+Effect: "eut2\.lamp',pit)}
            glyphs={int(i) for i in re.findall(r'Alias: "mat_(\d+)_(?:stickersdecal|buttons_decals|decals_diffop|gps"|dashboard")',pit)}
            if path.parent.name in {"warnsticker","tpanel","int_display"}:
                glyphs.update(map(int,re.findall(r'^\s*Material: (\d+)',text,re.M)))
        text=pieces.sub(lambda m:transform_piece(m[0],glyphs,lamps),text)
        if path.suffix==".pim":
            text=re.sub(r'(?ms)^Bones \{\n.*?^\}', lambda m: named(m[0],r'(\( ")([^"]+)(" \))'),text)
            text=re.sub(r'(?ms)^Skin \{\n.*?^\}',skin,text)
        text=re.sub(r'(?ms)^(?:Collision)?Locator \{\n.*?^\}',lambda m: locator(m,path),text)
    elif path.suffix==".pis":
        text=re.sub(r'Matrix: \([^)]*\)',matrix,text)
        text=named(text,r'((?:Name|Parent):\s*")([^"]+)(")')
    elif path.suffix==".pia":
        text=re.sub(r'(\(\s*(?:'+hexword+r'\s*){16}\))',matrix,text)
        text=streams.sub(lambda m: "\n".join(flip(l,(0,)) for l in m[0].split("\n")) if 'Tag: "_MOVEMENT"' in m[0] else m[0],text)
        text=re.sub(r'(?ms)^BoneChannel \{\n.*?^\}',lambda m:named(m[0],r'(Name: ")([^"]+)(")'),text)
    return text
keep={"f_logo","r_logo","f_badge","r_badge","s_badge","steering_w","f_intake_bar","f_intake_cab","f_bumper","r_bumper","r_panel","f_wnd_frame"}
for path in sorted(SRC.rglob("*")):
    if path.suffix not in {".pim",".pit",".pic",".pis",".pia"}:
        continue
    if path.suffix==".pia" and not any((path.parent/s).is_file() for s in re.findall(r'Skeleton: "([^"]+)"',path.read_text(encoding="utf-8-sig"))):
        raise ValueError(f"Missing skeleton: {path}")
    if path.parent.name in keep:
        continue
    rel=path.relative_to(SRC)
    target=DST/str(rel).replace(OLD,NEW)
    target.parent.mkdir(exist_ok=True,parents=True)
    target.write_text(transform_text(path,path.read_text(encoding="utf-8-sig")),encoding="utf-8")

