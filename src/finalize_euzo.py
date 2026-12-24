"""Apply EUZO definitions to a verified upstream generation tree."""
import argparse
import json
from pathlib import Path, PurePosixPath
import re
import struct

from mirror_contract import apply_physical, apply_f2, apply_front_mirror_uv, apply_standard_cameras
from plate_options import PLATES, definition as plate_definition, quad as plate_quad

SOURCE_ID = 'fuso' + 'ace25'
VEH = 'vehicle/bus/euzocoach'
DEFS = 'def/' + VEH
PLATE = VEH + '/texture/plate'
JP_OLD = 'jp_plate_oita_22m_67'
UK_REFS = {'uk_plate_front':'plate_uk_front', 'uk_plate_rear':'plate_uk_rear'}
PLATE_NAMES = {JP_OLD:'plate_jp', **UK_REFS}
TEXT = {'.sii','.sui','.mat','.txt'}
BINARY = {'.pmd','.pmg','.pma','.pmc','.tobj','.soundref'}
DISPLAY = ['EUZO', 'AERO ACE', 'EUZO AERO ACE']
NEW_TEXTURES = {
    'plate_jp': (PLATE,512,256),
    'plate_uk_front': (PLATE,2048,512),
    'plate_uk_rear': (PLATE,2048,512),
    'bl_grid': (VEH+'/paintjob/bl_grid',4096,2048),
    'badge_yotsubishi': (VEH+'/texture/badge',256,256),
    **{f'badge_{side}_text':(VEH+'/texture/badge',1024,128) for side in ('front','rear','side')},
}
GRID = VEH+'/paintjob/bl_grid/bl_grid'
BADGE = VEH+'/accessory/f_badge/yotsubishi'
EMPTY = '/vehicle/share/models/accessory/generic/empty.pmd'
WORDMARK_SLOTS = {'f_logo': 'Front', 'r_logo': 'Rear', 's_badge': 'Side'}
PANEL = DEFS+'/accessory/bus_panel/standard_125.sii'
PANEL_MODELS = {
    'interior_model':'/vehicle/bus/upgrade/bus_panel/panel_125_int.pmd',
    'exterior_model':'/vehicle/bus/upgrade/bus_panel/panel_125.pmd',
}
ACCESSORY_ICON = "euzocoach_option"
EMPTY_REAR_PANEL = DEFS + "/accessory/r_panel/standard_glossy.sii"
BUYABLE = re.compile(r'(?m)^([ \t]*)(accessory_\w+_data\s*:[^\r\n]+)\s*\{([^{}]*)\}')


def purchasable_prices(content, *, vehicle=False):
    def update(match):
        body = match[3]
        kind = match[2].split(':',1)[0].strip()
        inherited_stub = not re.search(r'(?m)^\s*(?:name|price|unlock)\s*:',body)
        if inherited_stub and not(vehicle and kind=='accessory_truck_data'):
            return match[0]
        subsequent = re.compile(r'(?m)^([ \t]*)(price|unlock)\s*:\s*\d+')
        found = {m[2] for m in subsequent.finditer(body)}
        body = subsequent.sub(lambda m: m[1]+m[2]+': '+('1' if m[2]=='price' else '0'),body)
        missing = ''.join(f'\n price: {number}' if key=='price' else f'\n unlock: {number}'
                          for key,number in [('price',1),('unlock',0)] if key not in found)
        return f'{match[1]}{match[2]}\n{{{missing}{body}}}'
    return BUYABLE.sub(update,content)


def add_slot(content, slot, absolute_definition):
    unit = f'vehicle_addon_accessory : .{slot}'
    binding = f'\n accessories[]: .{slot}'
    block = f'{unit} {{\n data_path: "{absolute_definition}"\n}}\n'
    if unit in content:
        updated, n = re.subn(rf'(?m)^{re.escape(unit)}\s*\{{[^{{}}]*\}}\s*',block,content)
        if n!=1:
            raise ValueError('Ambiguous slot '+slot)
        return updated
    start = re.search(r'(?m)^[ \t]*accessories\[\]\s*:\s*\.paint\s*$',content)
    end = content.rfind('}')
    if not start or end<start.end():
        raise ValueError('Could not identify vehicle template')
    return content[:start.end()]+binding+content[start.end():end]+block+content[end:]


def edit_text(path, data):
    text = data.decode('utf-8')
    for old,new in PLATE_NAMES.items():
        text = text.replace(f'/texture/plate/{old}.tobj',f'/texture/plate/{new}.tobj')
    if path==DEFS+'/data.sii':
        for slot in WORDMARK_SLOTS:
            source=f'/{DEFS}/accessory/{slot}/standard_chrome.sii'
            target=f'/{DEFS}/accessory/{slot}/no_logo.sii'
            pattern=rf'(?m)^([ \t]*defaults\[\]\s*:\s*)"'+re.escape(source)+r'"'
            text,n=re.subn(pattern,lambda match: f'{match[1]}"{target}"',text)
            if n!=1:
                raise ValueError('Unexpected vehicle logo default: '+slot)
        values=iter(DISPLAY)
        text,count=re.subn(r'(?m)^(\s*info\[\]\s*:\s*")[^"]+(")',
                          lambda m:m[1]+next(values)+m[2],text,count=3)
        if count!=3:
            raise ValueError('Unexpected vehicle display definition')
    if path==PANEL:
        for field,model in PANEL_MODELS.items():
            pattern=rf'(?m)^([ 	]*{field}\s*:\s*")[^"]+(")'
            text,n=re.subn(pattern,lambda m:m[1]+model+m[2],text)
            if n!=1:
                raise ValueError('Unexpected destination display definition: '+field)
    if path.startswith(DEFS+'/accessory/') and path.endswith('.sii'):
        if re.search(r'(?m)^\s*accessory_\w+_data\s*:', text):
            field = re.compile(r'(?m)^([ \t]*icon\s*:\s*)"([ \t]*)"')
            text = field.sub(lambda m: m[1] + '"' + ACCESSORY_ICON + '"', text)
            if not re.search(r'(?m)^\s*icon\s*:', text):
                text = re.sub(r'(?m)(^\s*accessory_\w+_data\s*:[^\r\n]+\s*\{)',
                              lambda m: m[1] + '\n icon: "' + ACCESSORY_ICON + '"', text, count=1)
    if path.startswith(DEFS+'/'):
        if path.endswith(('/f_jp_plate/uk.sii','/r_jp_plate/uk.sii')):
            side='Front' if '/f_jp_plate/' in path else 'Rear'
            text=re.sub(r'(?m)^([ \t]*name\s*:\s*)"[^"]*"',rf'\1"UK Licence Plate EU00 ZZO ({side})"',text)
        if path==DEFS+'/accessory/f_badge/standard_chrome.sii':
            text=re.sub(r'(?m)^([ \t]*name\s*:\s*)"[^"]*"',r'\1"No Front Badge"',text)
        for slot, position in WORDMARK_SLOTS.items():
            if path==f'{DEFS}/accessory/{slot}/standard_chrome.sii':
                text=re.sub(r'(?m)^([ \t]*name\s*:\s*)"[^"]*"',rf'\1"EUZO Logo ({position})"',text)
                text=re.sub(r'(?m)^([ \t]*part_type\s*:\s*)factory\b',r'\1aftermarket',text)
        text=purchasable_prices(text,vehicle=path==DEFS+'/data.sii')
    if re.fullmatch(r'def/vehicle/(?:bus_dealer/[^/]+|bus_desktop)/euzocoach[^/]*\.sii',path):
        for side in 'fr':
            text=add_slot(text,side+'_jp_plate',f'/{DEFS}/accessory/{side}_jp_plate/jp.sii')
        text=add_slot(text,'bus_panel','/'+PANEL)
        for slot in WORDMARK_SLOTS:
            text=add_slot(text,slot,f'/{DEFS}/accessory/{slot}/no_logo.sii')
    return text.encode('utf-8')


def migrate(path, data):
    name=path.replace(SOURCE_ID,'euzocoach')
    suffix=PurePosixPath(name).suffix
    if any(name==f'{PLATE}/{old}.{ext}' for old in PLATE_NAMES for ext in ('dds','tobj')):
        return None
    if re.search(r'/(?:f|r)_(?:jp|uk)_plate/[^/]+\.pm[gd]$',name):
        return None
    if re.search(r'/(?:f|r)_jp_plate/(?:jp|uk)\.sii$',name):
        return None
    if name == EMPTY_REAR_PANEL:
        if not re.fullmatch(rb'\s*SiiNunit\s*\{\s*\}\s*', data):
            raise ValueError('Rear panel placeholder unexpectedly contains data')
        return None
    if name in ('manifest.sii','mod_description.txt',GRID+'.dds',GRID+'.tobj',DEFS+'/paint_job/bl_grid.sii'):
        return None
    if suffix in TEXT|BINARY:
        data=data.replace(SOURCE_ID.encode(),b'euzocoach')
    if suffix in TEXT:
        data=edit_text(name,data)
    if (b'fuso' in data.lower()) and suffix in TEXT|BINARY:
        raise ValueError(f'Legacy name or paint reference in {name}')
    if 'fuso' in name.lower():
        raise ValueError(f'Legacy path {name}')
    return name,data


def tobj(template, texture):
    size,=struct.unpack_from('<Q',template,40)
    if len(template)!=48+size or not template[48:].startswith(b'/'):
        raise ValueError('Expected single-path binary TOBJ')
    reference=('/'+texture).encode()
    return template[:40]+struct.pack('<Q',len(reference))+reference


def badge_models(mesh_template, descriptor_template, material, quads=None, tone=255):
    """Serialize a new rectangle using one-piece SCS container metadata."""
    head=list(struct.unpack_from('<28i',mesh_template))
    if head[0]!=1349347093 or head[1:6]!=[1,1,0,0,0]:
        raise ValueError('Unsupported model container for the front badge')
    row=list(struct.unpack_from('<25i',mesh_template,head[21]))
    if row[15]!=36 or row[17]-row[16]!=12 or row[18]-row[16]!=28:
        raise ValueError('Unsupported badge vertex layout')
    if quads is None:
        quads=[([(-.082,-.286849,-.030),(.082,-.286849,-.030),
                 (.082,-.122849,-.030),(-.082,-.122849,-.030)],(0,0,-1))]
    positions=[point for quad,_ in quads for point in quad]
    lo=tuple(min(values) for values in zip(*positions))
    hi=tuple(max(values) for values in zip(*positions))
    center=tuple((a+b)/2 for a,b in zip(lo,hi))
    radius=max(sum((x-c)**2 for x,c in zip(point,center))**.5 for point in positions)+.00001
    pack_bounds=struct.unpack('<10i',struct.pack('<10f',*center,radius,*lo,*hi))
    head[8:18]=pack_bounds
    row[5:15]=pack_bounds
    row[0:2]=[len(quads)*6,len(positions)]
    head[25:28]=[36*len(positions),head[24]+36*len(positions),12*len(quads)]
    row[24]=head[26]
    def encode(quad,normal):
        if isinstance(normal,dict):
            normals,coords=normal['normals'],normal['uv']
        else:
            normals,coords=[normal]*4,[(1,1),(0,1),(0,0),(1,0)]
        return b''.join(struct.pack('<6f4B2f',*point,*n,tone,tone,tone,255,*uv)
                        for point,n,uv in zip(quad,normals,coords))
    vertices=b''.join(encode(*pair) for pair in quads)
    triangles=b''.join(struct.pack('<6H',*(4*index+corner for corner in (0,1,2,0,2,3)))
                       for index in range(len(quads)))
    pmg=(struct.pack('<28i',*head)+mesh_template[112:head[21]]+
         struct.pack('<25i',*row)+mesh_template[head[22]:head[24]]+vertices+triangles)
    descriptor=list(struct.unpack_from('<16I',descriptor_template))
    if descriptor[:4]!=[4,1,1,0] or descriptor[15]+descriptor[8]!=len(descriptor_template):
        raise ValueError('Unsupported badge descriptor')
    reference=('/'+material).encode()+bytes(1)
    descriptor[8]=len(reference)
    pmd=struct.pack('<16I',*descriptor)+descriptor_template[64:descriptor[15]]+reference
    return pmg,pmd


def windshield_badge(cab):
    from model_locators import locator_hooks
    import numpy as np

    head = struct.unpack_from('<28i', cab)
    index = next(i for i,(name, _) in enumerate(locator_hooks(cab)) if name == 'f_badge')
    mount = struct.unpack_from('<7f', cab, head[20] + 44*index + 8)
    if mount[3:] != (1., 1., 0., 0.):
        raise ValueError('Unexpected front badge mounting orientation')
    row = struct.unpack_from('<25i', cab, head[21] + 100*18)
    xyz = np.ndarray((row[1],3), '<f4', cab, row[16], (row[15],4))
    band = xyz[(abs(xyz[:,0])<.10) & (xyz[:,1]>1.42) & (xyz[:,1]<1.58) & (xyz[:,2]<-5.57)]
    if len(band)<8:
        raise ValueError('Missing lower windscreen trim')
    center_y = (1.269 + 1.41410456) / 2
    half = .055
    front_z = -5.611
    x, y, z = -mount[0], center_y-mount[1], front_z-mount[2]
    return [([(x-half,y-half,z),(x+half,y-half,z),
              (x+half,y+half,z),(x-half,y+half,z)],(0,0,-1))]


def ui_material(texture):
    return (f'effect : "ui.rfx" {{\n texture : "texture" {{\n'
            f'  source : "/{texture}.tobj"\n  u_address : clamp\n  v_address : clamp\n'
            '  mip_filter : none\n }\n}\n').encode('ascii')

def curved_logo(cab, bumper, front):
    import numpy as np
    from model_locators import locator_hooks
    def anchor(name):
        head=struct.unpack_from('<28i',cab)
        j=next(i for i,(key,_) in enumerate(locator_hooks(cab)) if key==name)
        a=struct.unpack_from('<8f',cab,head[20]+44*j+8)
        return np.array(a[:3]),np.array(a[4:])
    origin,rotation=anchor('f_logo' if front else 'r_logo')
    expected=[1,0,0,0] if front else [0,0,-1,0]
    if not np.allclose(rotation,expected):raise ValueError('Unexpected badge rotation')
    data=bumper if front else cab
    h=struct.unpack_from('<28i',data)
    row=struct.unpack_from('<25i',data,h[21]+100*(0 if front else 18))
    xyz=np.ndarray((row[1],3),'<f4',data,row[16],(row[15],4)).astype(float)
    if front:xyz+=anchor('f_bumper')[0]
    xyz=(xyz-origin)*([1,1,1] if front else [-1,1,-1])
    faces=xyz[np.frombuffer(data,'<u2',row[0],row[24]).reshape(-1,3)]
    faces=faces[(faces[:,:,2].max(1)<.12)&(faces[:,:,2].min(1)>-.15)]
    a,b,c=faces.transpose(1,0,2)
    u,v=b-a,c-a
    den=u[:,0]*v[:,1]-v[:,0]*u[:,1]
    def depth(x,y):
        with np.errstate(all='ignore'):
            i=((x-a[:,0])*v[:,1]-(y-a[:,1])*v[:,0])/den
            j=((y-a[:,1])*u[:,0]-(x-a[:,0])*u[:,1])/den
            z=a[:,2]+i*u[:,2]+j*v[:,2]
            return z[(i>=-1e-6)&(j>=-1e-6)&(i+j<=1.000001)].min()-.005
    width,height,cy=(.80,.14,1.014) if front else (.78775,.095,2.576)
    def point(i,j):
        x=width*(i/24-.5)
        y=cy-origin[1]+height*(j/4-.5)
        z=depth(x,y)
        e=.004
        normal=np.array([(depth(x+e,y)-depth(x-e,y))/(2*e),(depth(x,y+e)-depth(x,y-e))/(2*e),-1.])
        return (x,y,z),normal/np.linalg.norm(normal),(1-i/24,1-j/4)
    points={(i,j):point(i,j) for i in range(25) for j in range(5)}
    result=[]
    for i in range(24):
        for j in range(4):
            q,n,uv=zip(*(points[k] for k in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]))
            result.append((q,dict(normals=n,uv=uv)))
    return result

def wordmark_quads(surface, side, cab, bumper):
    head=struct.unpack_from('<28i',surface)
    if head[0]!=1349347093 or head[1]!=1:
        raise ValueError('Unsupported existing wordmark layout')
    row=struct.unpack_from('<25i',surface,head[21])
    vertices=[struct.unpack_from('<3f',surface,row[16]+i*row[15]) for i in range(row[1])]
    if side in ('front','rear'):
        return curved_logo(cab,bumper,side=='front')
    result=[]
    for sign in (-1,1):
        points=[p for p in vertices if sign*p[0]>0]
        if not points:
            raise ValueError('Missing side wordmark geometry')
        left=min(p[2] for p in points)
        right=max(p[2] for p in points)
        low=min(p[1] for p in points)
        high=max(p[1] for p in points)
        xleft=max(sign*p[0] for p in points if p[2]<left+(right-left)/4)*sign
        xright=max(sign*p[0] for p in points if p[2]>right-(right-left)/4)*sign
        along=[(xleft,left),(xright,right)]
        if sign<0:
            along.reverse()
        a,b=along
        import math
        length=math.dist(a,b)
        normal=((b[1]-a[1])/length,0,(a[0]-b[0])/length)
        result.append(([(a[0],low,a[1]),(b[0],low,b[1]),(b[0],high,b[1]),(a[0],high,a[1])],normal))
    return result


def badge_material(texture):
    return (f'effect : "eut2.dif.spec.over" {{\n diffuse : {{ 1, 1, 1 }}\n specular : {{ 0, 0, 0 }}\n shininess : 4\n texture : "texture_base" {{ source : "/{texture}.tobj" }}\n}}\n').encode()


def write_new(destination, path, data):
    key=PurePosixPath(path)
    if key.is_absolute() or '..' in key.parts or chr(92) in path or ':' in path:
        raise ValueError('Unsafe generated path')
    target=destination/key
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('xb') as stream:
        stream.write(data)


def apply(source, textures, destination, stock, overrides=None):
    for path in PANEL_MODELS.values():
        if not (stock/path.lstrip('/')).is_file():
            raise ValueError('Missing verified destination display model: '+path)
    if destination.exists():
        raise ValueError('EUZO finalization needs a fresh destination')
    old_vehicle='vehicle/bus/'+SOURCE_ID
    plate_source=source/old_vehicle/'texture/plate'
    stock_template=stock/'vehicle/bus/upgrade/paintjob/man_lions_24/city/pjm_at_0x2048_size_4096x2048.tobj'
    original_style=(source/old_vehicle/'paintjob/bl_grid/bl_grid.tobj')
    grid_template=(original_style if original_style.is_file() else stock_template).read_bytes()
    plate_templates={new:(plate_source/(old+'.tobj')).read_bytes()
                     for old,new in PLATE_NAMES.items() if (plate_source/(old+'.tobj')).is_file()}
    badge_material_path=BADGE+'.mat'
    model=source/old_vehicle/'accessory/s_badge/standard_chrome'
    cab_path = old_vehicle + '/cabin/cab_121h4_uk.pmg'
    cab = overrides[cab_path] if overrides and cab_path in overrides else (source/cab_path).read_bytes()
    badge_mesh,badge_desc=badge_models(model.with_suffix('.pmg').read_bytes(),model.with_suffix('.pmd').read_bytes(),
                                     badge_material_path, windshield_badge(cab))
    mirror_base=old_vehicle+'/accessory/mirror/'
    replacements=dict(overrides or {})
    def resolve_material(name):
        for root in (source,stock):
            item=root/name
            if item.is_file():
                return item.read_bytes()
        raise ValueError('Missing mirror material: '+name)
    for variant in ('paint','plastic'):
        base=mirror_base+f'standard_{variant}_int_uk'
        geom = (source/(base+'.pmg')).read_bytes()
        descriptor = apply_physical(geom, (source/(base+'.pmd')).read_bytes(), resolve_material)
        replacements[base+'.pmd'] = descriptor
        replacements[base+'.pmg'] = apply_front_mirror_uv(geom, descriptor, resolve_material)
        exterior = mirror_base + f'standard_{variant}_uk.pmg'
        replacements[exterior] = apply_standard_cameras((source/exterior).read_bytes())
    f2=mirror_base+'camera_paint_uk.pmg'
    replacements[f2]=apply_f2((source/f2).read_bytes())
    chrome=(stock/'automat/f8/f8ea84ebd0a43618.mat').read_bytes()
    bumper=replacements[old_vehicle+'/accessory/f_bumper/standard_paint.pmg']
    for side,kind in [('front','f_logo'),('rear','r_logo'),('side','s_badge')]:
        base=f'{old_vehicle}/accessory/{kind}/standard_chrome'
        surface=(source/(base+'.pmg')).read_bytes()
        descriptor=(source/(base+'.pmd')).read_bytes()
        material=f'{VEH}/texture/badge/badge_{side}_text.mat'
        new_geometry,new_descriptor=badge_models(
            model.with_suffix('.pmg').read_bytes(),descriptor,material,wordmark_quads(surface,side,cab,bumper))
        replacements[base+'.pmg']=new_geometry
        replacements[base+'.pmd']=new_descriptor
        mat=chrome.replace(b'weight.add.env.rfx',b'weight.add.env.a.rfx').replace(
            b'/material/vehicle/metal/chrome_base_01_tile_difspec.tobj',('/'+material[:-4]+'.tobj').encode())
        if b'add.env.a.rfx' not in mat or b'vehicle_reflection.tobj' not in mat or b'badge_' not in mat:
            raise ValueError('Missing badge reflection or opacity input')
        write_new(destination,material,mat)
    allowed = set(json.loads(Path(__file__).with_name('vehicle_files.json').read_bytes()))
    for item in sorted(source.rglob('*')):
        if not item.is_file():
            continue
        path=item.relative_to(source).as_posix()
        if path not in allowed:
            continue
        migrated=migrate(path,replacements[path] if path in replacements else item.read_bytes())
        if migrated:
            write_new(destination,*migrated)
    for name,(directory,width,height) in NEW_TEXTURES.items():
        image=(textures/(name+'.dds')).read_bytes()
        if image[:4]!=b'DDS ' or struct.unpack_from('<II',image,12)!=(height,width):
            raise ValueError('Unexpected DDS dimensions: '+name)
        key=f'{directory}/{name}'
        write_new(destination,key+'.dds',image)
        write_new(destination,key+'.tobj',tobj(plate_templates.get(name,grid_template),key+'.dds'))
    for side,country in PLATES:
        quads,texture=plate_quad(side,country)
        model_name=f'{side}_{country}_plate'
        base=f'{VEH}/accessory/{model_name}/{model_name}'
        mat=base+'.mat'
        g,d=badge_models(model.with_suffix('.pmg').read_bytes(),model.with_suffix('.pmd').read_bytes(),
                         mat,quads,tone=128)
        write_new(destination,base+'.pmg',g)
        write_new(destination,base+'.pmd',d)
        material=badge_material(f'{PLATE}/{texture}').replace(b'eut2.dif.spec.over',b'eut2.dif.rfx')
        write_new(destination,mat,material)
        write_new(destination,f'{DEFS}/accessory/{side}_jp_plate/{country}.sii',plate_definition(side,country,VEH,DEFS))
    write_new(destination,'material/ui/accessory/'+ACCESSORY_ICON+'.mat',
              ui_material(VEH+'/texture/badge/badge_yotsubishi'))
    write_new(destination,'material/ui/bus_brand_logo/vehicle.mat',
              ui_material(VEH+'/texture/badge/badge_front_text'))
    write_new(destination,BADGE+'.pmd',badge_desc)
    write_new(destination,BADGE+'.pmg',badge_mesh)
    write_new(destination,badge_material_path,badge_material(VEH+'/texture/badge/badge_yotsubishi'))
    for slot, position in WORDMARK_SLOTS.items():
        write_new(destination,f'{DEFS}/accessory/{slot}/no_logo.sii',f"""SiiNunit
{{
accessory_addon_data : no_logo.euzocoach.{slot}
{{
 name: "No EUZO Logo ({position})"
 icon: "{ACCESSORY_ICON}"
 price: 1
 unlock: 0
 part_type: factory
 exterior_model: "{EMPTY}"
 variant: default
 look: default
 suitable_for[]: "121h4.euzocoach.cabin"
}}
}}
""".encode('utf-8'))
    write_new(destination,DEFS+'/accessory/f_badge/yotsubishi.sii',f'''SiiNunit
{{
accessory_addon_data : yotsubishi.euzocoach.f_badge
{{
 name: "❖"
 icon: "{ACCESSORY_ICON}"
 price: 1
 unlock: 0
 part_type: aftermarket
 exterior_model: "/{BADGE}.pmd"
 suitable_for[]: "121h4.euzocoach.cabin"
}}
}}
'''.encode('utf-8'))
    write_new(destination,DEFS+'/paint_job/bl_grid.sii',f"""SiiNunit
{{
accessory_paint_job_data : bl_grid.euzocoach.paint_job
{{
 name: "Blender Color Grid"
 price: 1
 unlock: 0
 icon: "color_custom_icon"
 part_type: aftermarket
 stock: false
 airbrush: true
 base_color: (1.0, 1.0, 1.0)
 base_color_locked: true
 paint_job_mask: "/{GRID}.tobj"
 suitable_for[]: "121h4.euzocoach.cabin"
}}
}}
""".encode())
    write_new(destination,'manifest.sii',b'''SiiNunit
{
mod_package : .euzocoach
{
 package_version: "0.0.1"
 display_name: "EUZO AERO ACE"
 author: "MoonaWorks"
 category[]: "models"
 description_file: "mod_description.txt"
 compatible_versions[]: "1.62.*"
}
}
''')
    write_new(destination,'mod_description.txt',b'EUZO AERO ACE for ETS2 1.62 with Coaches DLC. Right-hand drive for right-hand traffic.\nCreated by MoonaWorks.\n')


