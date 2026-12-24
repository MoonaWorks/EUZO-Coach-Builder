"""Console status and a shared run log for the builder and its tools."""
import os
import subprocess
import tempfile
import threading
import time
import traceback
from datetime import datetime

_lock = threading.Lock()


def record(message):
    with _lock, open(os.environ['EUZO_RUN_LOG'], 'a', encoding='utf-8') as log:
        log.write(f'{datetime.now().isoformat(timespec="seconds")} {message}\n')


def status(message):
    print(message, flush=True)
    record(message)


def failure(stage, target, error):
    record(f'ERROR stage={stage} target={target} type={type(error).__name__}: {error}\n'
           + traceback.format_exc())


def tool(args, *, stage, target, cwd=None, env=None, capture=False, heartbeat=True, stage_log=None):
    args = [os.fspath(arg) for arg in args]
    record(f'Tool start stage={stage} target={target} cwd={cwd}: {subprocess.list2cmdline(args)}')
    start = time.monotonic()
    try:
        with tempfile.TemporaryFile() as output:
            with subprocess.Popen(args, cwd=cwd, env=env, stdout=output,
                                  stderr=subprocess.STDOUT) as process:
                while True:
                    try:
                        code = process.wait(timeout=5 if heartbeat else None)
                        break
                    except subprocess.TimeoutExpired:
                        label = 'EXTRACT' if stage == 'Extracting stock' else 'BUILD'
                        status(f'[{label}] {stage} | {int(time.monotonic() - start)}s elapsed')
            output.seek(0)
            data = output.read()
        if stage_log is not None:
            with stage_log.open('ab') as stream:
                stream.write(data)
        record(f'Tool exit stage={stage} target={target} code={code}\n'
               + data.decode('utf-8', errors='replace'))
        if code:
            raise subprocess.CalledProcessError(code, args, output=data)
        return data if capture else None
    except Exception as error:
        failure(stage, target, error)
        raise
