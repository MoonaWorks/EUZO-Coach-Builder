from pathlib import Path
import sys,os,shutil,hashlib,json
from run_status import tool
base=Path.cwd()
def build(id):
 man=Path(os.environ['MAN'])
 target=base/id
 step=os.environ['STEP']
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
 def run(s,*args,**kw):
  print(id,s,flush=True);cmd=[sys.executable,'-B',*s.split(),*args]
  if s=='blender':cmd=[Path(env['BLENDER']),'--background','-t','1','--factory-startup','-noaudio','--python-exit-code','1','--python','body_work/rt/build_front_geometry.py']
  tool(cmd,cwd=target,env=dict(env,**kw),stage=step,target=target/cmd[-1] if s=='blender' else s,
       heartbeat=False,stage_log=target/'chain.log')
 def merge(s):run('src/merge.py '+' '.join('work/'+a for a in s.split()))
 if step=='body_panels':
  run('src/build.py',man)
  for s in 'save do_logo chrome exterior_trim high paint_rear_surfaces lip'.split():run('src/'+s+'.py')
  merge('s5 delta test second exterior_trim high paint5 lip')
 if step=='body_accessories':
  run('body_work/shape_body.py work/r65');run('body_work/fit_frame.py',PYTHONPATH=str(target/'src'))
  merge('ready6 s5 r65/body r65/access r65/frame')
 if step=='door_contours':
  for s in 'flush groove smooth'.split():run('body_work/door_contours/'+s+'.py work/r73')
 if step=='interior_fit':
  for s in ['context','fit_door_seams','configure_interior','combine.py 8 work/eightfix','fit_side_panels','combine.py 9 work/ninefix','prepare_body_mesh','cut_body_mesh','fit_badge','deform_interior_animation','deform_body','fit_door_and_interior']:
   run('body_work/interior_fit/'+(s if ' ' in s else s+'.py'))
  merge('all10b assembled9 rbase cut chrome fit_door_and_interior')
  run('body_work/fit_body_uv.py');merge('tenB all10b fit_body_uv')
 if step=='front_body':
  run('body_work/front_face/shape_front_face.py work/frB');run('body_work/front_face/hot.py')
  merge('initialB tenB frB hotB')
  run('blender',PHASE_IN='work/initialB',PHASE_OUT='work/renault2')
  merge('rtC initialB renault2')
  for s in ['front','side']:run('body_work/rt/'+s+'.py',PHASE_IN='work/rtC',PHASE_OUT='work/finalB')
  merge('postB rtC finalB')
  run('body_work/rt/llh.py',PHASE_IN='work/postB',PHASE_OUT='work/lightC',LIGHT_PASS='1')
  merge('elevenB postB lightC')
  run('body_work/rt/materials.py')
  merge('step11C elevenB masksC')
  run('body_work/fit_front_uv.py work/fit_front_uv')
  merge('final11 step11C fit_front_uv')
  run('body_work/finish_paint_uv.py work paint1')
  run('body_work/fit_side_markers.py work markers1')
if __name__=='__main__':
 for i in sys.argv[1:]:build(i)

