"""Private pinned original ATR catalogs for a real stance Session/VM replay."""
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import tempfile
import zipfile

from native_game_setanim_assets import PIN,archive_receipt,sha
from native_game_resource_suites import validate_main
from run_native_game_runtime import ROOT

CATALOGS=('generic_human','animation_rig_gear_trainingjump','animation_rig_wire_trainingjump')


@contextmanager
def prepare_stance_session_assets(main,logs,report):
    main=validate_main(main);logs=Path(logs).resolve()
    installation=main.parent if main.name.lower()=='main' else main
    if logs==installation or logs.is_relative_to(installation) or not logs.is_dir():
        raise ValueError('Create the retained log directory outside the original installation')
    expected={p['name']:p for p in json.loads(PIN.read_text(encoding='utf-8'))['original_pk3']}
    temporary=tempfile.TemporaryDirectory(prefix='native-game-private-stance-session-')
    directory=Path(temporary.name)
    receipt={'suite':'actor-stance-session','main':str(main),'working_directory':str(directory),
        'retained_log_directory':str(logs),'status':'preparing','temporary_assets_removed':False,
        'commercial_bytes_in_build_directory':False,'helper_sha256':sha(Path(__file__)),
        'archive_pin':{'path':str(PIN.relative_to(ROOT)),'sha256':sha(PIN)},'resources':[]}
    report.setdefault('resource_inputs',[]).append(receipt)
    try:
        needed={f'animtrees/{name}.atr':f'{name}.atr' for name in CATALOGS}
        for path in sorted(main.glob('*.pk3'),reverse=True):
            if not needed:break
            with zipfile.ZipFile(path) as archive:
                matches=[(name,needed[name.lower()]) for name in archive.namelist() if name.lower() in needed]
                if not matches:continue
                pinned=archive_receipt(path,expected)
                for name,local in matches:
                    if name.lower() not in needed:raise ValueError('Ambiguous original ATR entry: '+name)
                    data=archive.read(name);(directory/local).write_bytes(data)
                    receipt['resources'].append({'path':name,'file':local,'bytes':len(data),
                        'sha256':hashlib.sha256(data).hexdigest(),**pinned})
                    del needed[name.lower()]
                after=path.stat()
                if after.st_size!=pinned['archive_bytes'] or after.st_mtime_ns!=pinned['archive_mtime_ns']:
                    raise ValueError('Original archive changed during extraction')
        if needed:raise ValueError('Missing original stance catalogs: '+', '.join(sorted(needed)))
        receipt['status']='prepared';yield directory;receipt['status']='completed'
    except BaseException as error:
        receipt.update(status='failed',error=f'{type(error).__name__}: {error}');raise
    finally:
        try:temporary.cleanup()
        finally:
            receipt['temporary_assets_removed']=not directory.exists()
            (logs/'stance-session-inputs.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
