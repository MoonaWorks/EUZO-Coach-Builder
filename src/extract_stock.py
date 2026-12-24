"""Extract only the stock files required by the builder from local ETS2 archives."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path, PureWindowsPath
import shutil
import stat
import tempfile
from threading import Lock

from run_status import failure, status, tool

ORDER = ('base.scs', 'base_share.scs', 'base_vehicle.scs', 'dlc_bus.scs')
MIB = 1024**2


def free(path, mib):
    if shutil.disk_usage(path).free < mib * MIB:
        raise OSError(f'Need {mib} MiB free at {path}')


def normal_path(value):
    """Convert Windows extended DOS and UNC spellings to regular absolute paths."""
    value = str(PureWindowsPath(value))
    if value[:8].casefold() == '\\\\?\\unc\\':
        return Path('\\\\' + value[8:])
    if value.startswith('\\\\?\\') and value[4:5].isalpha() and value[5:7] == ':\\':
        return Path(value[4:])
    if value.startswith(('\\\\?\\', '\\\\.\\')):
        raise ValueError(f'Unsupported Windows device path: {value}')
    return Path(value)


def entry(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if (stat.S_ISLNK(info.st_mode)
            or getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
        raise ValueError(f'Unsafe stock link or junction: {path}')
    return info


def destination(stock, key):
    relative = PureWindowsPath(key)
    if (relative.anchor or not relative.parts
            or any(part == '..' or part.endswith(('.', ' ')) or ':' in part
                   or PureWindowsPath(part).is_reserved() for part in relative.parts)):
        raise ValueError(f'Unsafe stock path: {key}')
    path = stock
    info = entry(path)
    if info and not stat.S_ISDIR(info.st_mode):
        raise NotADirectoryError(path)
    for index, part in enumerate(relative.parts):
        path = path / part
        info = entry(path)
        if info and index < len(relative.parts) - 1 and not stat.S_ISDIR(info.st_mode):
            raise NotADirectoryError(path)
    return path, info


def ensure(c, src, label):
    stock = c['stock']
    required = json.loads((src/'stock_files.json').read_bytes())
    routes = json.loads((src/'routes.json').read_bytes())
    missing = []
    for key in required:
        try:
            path, info = destination(stock, key)
            if info is None:
                missing.append(key)
            elif not stat.S_ISREG(info.st_mode) or not info.st_size:
                raise ValueError(f'Invalid existing stock file: {path}')
        except Exception as error:
            failure('Checking stock', stock / key, error)
            raise
    if not missing:
        status(f'[{label}] Reusing {len(required)} stock files.')
        return

    temp = c['temp']
    for folder in (temp, stock):
        folder.mkdir(exist_ok=True, parents=True)
    free(stock, 256)
    free(temp, 512)
    extractor = c.get('extractor')
    if any(key in routes for key in missing) and (not extractor or not extractor.is_file()):
        raise ValueError('Set extractor to the SCS Extractor executable in config.json.')

    install_lock = Lock()

    def install(source, key):
        try:
            if not source.is_file() or not source.stat().st_size:
                raise ValueError(f'Extraction did not produce: {source}')
            with install_lock:
                dest, info = destination(stock, key)
                if info is not None:
                    raise FileExistsError(dest)
                dest.parent.mkdir(exist_ok=True, parents=True)
                destination(stock, key)
                with tempfile.TemporaryDirectory(dir=dest.parent, prefix='.stock-') as scratch:
                    staged = Path(scratch)/'copy'
                    shutil.copyfile(source, staged)
                    _, info = destination(stock, key)
                    if info is not None:
                        raise FileExistsError(dest)
                    staged.rename(dest)
        except Exception as error:
            failure('Installing stock', stock / key, error)
            raise

    total = len(missing)
    status(f'[{label}] Extracting {total} required stock files...')
    done = 0
    milestone = 25

    def advance():
        nonlocal done, milestone
        done += 1
        percent = done * 100 // total
        if percent >= milestone:
            width = len(str(total))
            status(f'[EXTRACT] {done:{width}} / {total}  ({percent}%)')
            milestone = (percent // 25 + 1) * 25

    for archive, space in (('dlc_bus.scs', 4096), ('base_vehicle.scs', 24576)):
        batch = [key for key in missing if routes.get(key) == archive]
        if not batch:
            continue
        free(temp, space)
        with tempfile.TemporaryDirectory(dir=temp, prefix='extract-') as scratch:
            target = c['game']/archive
            tool([extractor, target, '.'], cwd=scratch, stage='Extracting stock', target=target)
            for key in batch:
                install(Path(scratch)/key, key)
                advance()

    args = [c['pix']]
    for archive in ORDER:
        args.extend(['-b', c['game']/archive])

    def extract(key):
        mounts = ([c['pix'], '-b', c['game']/'def.scs']
                  if key == 'def/camera/units/window_basic.sui' else args)
        with tempfile.TemporaryDirectory(dir=temp, prefix='select-') as scratch:
            tool([*mounts, '-extract_f', '/'+key, '-e', '.'], cwd=scratch,
                 stage='Extracting stock', target=key, heartbeat=False)
            install(Path(scratch)/key, key)

    with ThreadPoolExecutor(4) as pool:
        jobs = [pool.submit(extract, key) for key in missing if key not in routes]
        try:
            for job in as_completed(jobs):
                job.result()
                advance()
        finally:
            for job in jobs:
                job.cancel()
    status(f'[{label}] Extraction completed.')
