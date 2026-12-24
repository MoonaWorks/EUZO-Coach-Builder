from pathlib import Path
import os
import sys
import tempfile
from run_status import tool

def merge(destination, *sources):
    files = {}
    for root in sources:
        files.update({p.relative_to(root): p for p in root.rglob('*') if p.is_file()})
    destination.mkdir()
    for relative, path in files.items():
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(path.read_bytes())

def run(work, key, previous, script, blend=False):
    source = Path(previous)
    if not source.is_dir():
        raise FileNotFoundError(source)
    destination = work / key
    delta = Path(tempfile.mkdtemp(prefix=key+'-delta-', dir=work))
    env = dict(os.environ, S11=os.environ['ELEVEN'], PHASE_IN=str(source),
               PHASE_OUT=str(delta), PYTHONDONTWRITEBYTECODE='1')
    command = [env['BLENDER'], '--background', '--factory-startup', '-t', '1',
               '-noaudio', '--python-exit-code', '1', '--python'] if blend else [sys.executable, '-B']
    script_path = Path('src') / (script+'.py')
    tool([*command, script_path], env=env, stage=key, target=script_path,
         heartbeat=False, stage_log=work / (key+'.log'))
    merge(destination, source, delta)
    if key == 'exterior_fit':
        from residual_uv import finish_interior_uv
        finish_interior_uv(destination)
