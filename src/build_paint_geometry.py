from pathlib import Path
import hashlib,os,sys,subprocess,shutil,json
from restore_vent_surfaces import CAB,VEHICLE,BUMPER
import paint_rear_panel as panel,paint_underskirt as skirt
S=Path(__file__).resolve().parent
H=S/'paint_door_contours'
R=VEHICLE/'accessory/r_panel/standard.pmg'
B=VEHICLE/'accessory/r_bumper/standard_paint.pmg'
L=VEHICLE/'accessory/r_light/standard.pmg'
def replay(E,stock,d,blender):
 d=d.resolve();w=d/'work';w.mkdir(parents=True)
 env=dict(os.environ,STOCK=str(stock),PYTHONPATH=os.pathsep.join((str(S),str(S/'compat'))),PYTHONDONTWRITEBYTECODE='1')
 def call(script,*args,**kw):
  subprocess.run([sys.executable,'-B',script,*args],cwd=d,env=dict(env,**kw),check=True)
 def code(p,*pairs):
  f=d/p;t=f.read_text('utf-8-sig')
  for x,y in pairs:
   if x not in t:raise ValueError(x)
   t=t.replace(x,y)
  f.write_text(t,encoding='utf8')
 def layer(base,name,over):
  root=w/name
  for p in base.rglob('*'):
   if p.is_file():
    k=p.relative_to(base);dst=root/k;dst.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(over.get(k,p),dst)
  return root
 for n in ['src','body_work','man_base']:shutil.copytree(S/'c'/n,d/n)
 for p in H.glob('*.py'):shutil.copyfile(p,d/'body_work/door_contours'/p.name)
 panel.apply(stock/'vehicle/bus/man_lions_24/accessory/r_panel/standard.pmg',d/'05'/R)
 base=layer(E/'s5','early',{R:d/'05'/R})
 call(S/'paint_base_cab.py',d,base,d/'06'/CAB)
 call('src/shape_accessories.py',BUILD_INPUT='work/early')
 ready=layer(E/'ready6','ready6',{CAB:d/'06'/CAB,**{k:w/'revised6'/k for k in (B,R,L)}})

 for n in ['flush','groove']:call('body_work/door_contours/'+n+'.py','work/r73')
 rev=w/'r73/rev'
 skirt.apply(rev/CAB,d/'skirt.pmg')
 shutil.copyfile(d/'skirt.pmg',rev/CAB)
 call('body_work/door_contours/smooth.py','work/r73')
 seven=w/'r73/test2'

 def assemble(n,q):
  layer(E/('assembled'+str(n)),'assembled'+str(n),{CAB:q})

 code('body_work/interior_fit/fit_door_seams.py',('  body_uv.repair(m,6,body_uv.Atlas())','  pass'))
 assemble(7,seven/CAB)
 call('body_work/interior_fit/fit_door_seams.py')
 assemble(8,w/'eightfix'/CAB)
 call(S/'paint_side_panels.py',d)
 assemble(9,w/'paint_cab_panels'/CAB)
 for n in ['prepare_body_mesh','cut_body_mesh']:call('body_work/interior_fit/'+n+'.py')
 code('body_work/interior_fit/fit_door_and_interior.py',('skirt(c)',''),('c.save()','c.save();sys.exit(0)'))
 shutil.copytree(E/'deform_body',w/'deform_body')
 call('body_work/interior_fit/fit_door_and_interior.py')
 ten=layer(E/'tenB','tenB',{CAB:w/'fit_door_and_interior'/CAB})

 call('body_work/front_face/shape_front_face.py','work/frB')
 call('body_work/front_face/hot.py')
 rt=layer(E/'rtC','rtC',{CAB:w/'hotB'/CAB})

 call('body_work/rt/side.py',PHASE_IN=str(rt),PHASE_OUT=str(w/'side'))
 post=layer(E/'postB','postB',{CAB:w/'side'/CAB})
 call('body_work/rt/llh.py',PHASE_IN=str(post),PHASE_OUT=str(w/'light'),LIGHT_PASS='1')

 layer(E/'step11C','resultpaint1',{CAB:w/'light'/CAB})
 code('body_work/fit_side_markers.py',('zc=x[candidates,:,2].astype(float).mean()','zc=round(x[candidates,:,2].astype(float).mean(),4)'),('   for tri0 in t[candidates]:',"""   for k in np.unique(t[candidates]):
    raw=bytearray(m.rows[i][k]);struct.pack_into('<3f',raw,0,*(m.x(i)[k]+shift));m.add(i,raw)
   for tri0 in t[candidates]:"""))
 call('body_work/fit_side_markers.py','work','sorted')

 from finish_lights_and_roof import LIGHT
 eleven=layer(E/'candidatemarkers1','eleven',{CAB:w/'sorted'/CAB,B:seven/B,L:rev/L,R:seven/R,BUMPER:E/'step11C'/BUMPER,LIGHT:E/'step11C'/LIGHT})
 call(S/'d/src/shape_front_cab.py',PHASE_IN=str(eleven),PHASE_OUT=str(d/'12a'),S11=str(eleven))
 lighting=layer(eleven,'lights',{})
 shutil.copytree(d/'12a',lighting,dirs_exist_ok=True)
 call(S/'d/src/turnfix.py',PHASE_IN=str(lighting),PHASE_OUT=str(d/'turnfix'),S11=str(eleven))

 def blend(script,*args,**kw):
  subprocess.run([blender,'--background','--factory-startup','-t','1','--python-exit-code','1','--python-expr',"import sys;sys.path.insert(0,"+repr(str(S))+")",'--python',S/script,'--',*args],cwd=d,env=dict(env,**kw),check=True)
 pre=d/'12a'
 shutil.copyfile((eleven/CAB).with_suffix('.pmd'),(pre/CAB).with_suffix('.pmd'))
 blend('d/src/export_cab_mesh.py',PHASE_IN=str(pre),PHASE_OUT=str(d/'13'),S11=str(eleven))

 blend('paint_roof_panels.py',d/'13'/CAB,d/'14'/CAB)
 blend('paint_roof_seams.py',d/'14'/CAB,d/'13'/CAB,d/'14s'/CAB)
 call(S/'paint_vent_openings.py',d/'14s'/CAB,d/'15'/CAB)
 shutil.copyfile((d/'13'/CAB).with_suffix('.pmd'),(d/'15'/CAB).with_suffix('.pmd'))
 call(S/'paint_window_trim.py',S/'d/src',d/'15',stock,d/'17')
if __name__=='__main__':replay(*map(lambda x:Path(x).resolve(),sys.argv[1:]))

