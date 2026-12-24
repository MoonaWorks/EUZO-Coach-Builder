"""Standard and optional EUZO plate model and definition parameters."""
from math import sin, cos

PLATES = {
    ('f','jp'):(.44,.22,.045,-.0505,0,'plate_jp'),
    ('r','jp'):(.44,.22,-.321864,.080654,.23603,'plate_jp'),
    ('f','uk'):(.52,.111,0,-.0505,0,'plate_uk_front'),
    ('r','uk'):(.52,.111,0,-.060329,.23603,'plate_uk_rear'),
}


def quad(side,country):
    width,height,y,z,tilt,texture=PLATES[side,country]
    dz=-sin(tilt)*height/2
    # The original UK rear plate projects the same vertical offset as the JP rear plate.
    if side=='r' and country=='uk':
        dz=-sin(tilt)*.22/2
    dy=(cos(tilt) if country=='jp' else 1)*height/2
    vertices=[(-width/2,y-dy,z-dz),(width/2,y-dy,z-dz),
              (width/2,y+dy,z+dz),(-width/2,y+dy,z+dz)]
    return [(vertices,(0,sin(tilt),cos(tilt)))],texture


def definition(side,country,vehicle,definition_root):
    pos='Front' if side=='f' else 'Rear'
    name='Japanese Licence Plate' if country=='jp' else 'UK Licence Plate EU00 ZZO'
    model=f'{side}_{country}_plate'
    slot=f'{side}_jp_plate'
    return f'''SiiNunit
{{
accessory_addon_data : {country}.euzocoach.{slot}
{{
 name: "{name} ({pos})"
 price: 1
 unlock: 0
 icon: "plate_number"
 part_type: factory
 exterior_model: "/{vehicle}/accessory/{model}/{model}.pmd"
 suitable_for[]: "121h4.euzocoach.cabin"
 variant: default
 look: default
}}
}}
'''.encode('utf-8')
