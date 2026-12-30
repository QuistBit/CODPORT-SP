"""Private original inputs for the actual GETEYE to selected FACE replay.

One temporary context owns the accepted Foley composition and the real generic
ATR plus 47 clips. Retained files contain provenance only. No executable or
fixture supplied name can select a path in the Steam installation.
"""
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import re
import zipfile

from native_game_resource_suites import prepare_resources, expected_inputs, validate_main
from native_game_setanim_assets import ROOT, PIN, archive_receipt
from run_native_game_runtime import measure, windows_api
from run_xanim_face_command_test import CLIPS


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def clip_inventory():
    """Use the production C1AFU_Name order, retaining the SET fixture's 5 first."""
    base = ROOT / 'src/qcommon/cod1_actor_unmounted_tree14_defs.h'
    face = ROOT / 'src/qcommon/cod1_actor_face_unmounted14_defs.h'
    inventories = []
    for path, declaration, count in (
            (base, 'c1aut14Names[42]', 42),
            (face, 'c1afu14FaceNames[C1AFU14_FACES]', 5)):
        pattern = r'static const char\*const ' + re.escape(declaration) + r'=\{([^}]+)\};'
        matches = re.findall(pattern, path.read_text(encoding='utf-8'))
        if len(matches) != 1:
            raise ValueError('Production clip declaration changed: ' + declaration)
        names = re.findall(r'"([A-Za-z0-9_]+)"', matches[0])
        if len(names) != count or len(set(name.lower() for name in names)) != count:
            raise ValueError('Production clip inventory changed: ' + declaration)
        if re.sub(r'"[A-Za-z0-9_]+"|[,\s]', '', matches[0]):
            raise ValueError('Unexpected production clip declaration syntax')
        inventories.append(names)
    if tuple(inventories[1]) != CLIPS:
        raise ValueError('FACE clip order differs from the retained SET setup')
    names = inventories[1] + inventories[0]
    if len(set(name.lower() for name in names)) != 47:
        raise ValueError('Duplicate FACE/base clip')
    return names, [{'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path)}
                   for path in (base, face)]


@contextmanager
def prepare_assets(main, logs, report):
    main = validate_main(main)
    logs = Path(logs).resolve()
    installation = main.parent if main.name.lower() == 'main' else main
    if not logs.is_dir() or logs == installation or logs.is_relative_to(installation):
        raise ValueError('Create the retained log directory outside the original installation')
    names, source_headers = clip_inventory()
    expected = {entry['name']: entry for entry in json.loads(PIN.read_text(encoding='utf-8'))['original_pk3']}
    original = expected_inputs()
    # Pin complete selected archives before the accepted model extractor runs.
    model_archives = {name: archive_receipt(main / name, expected) for name in
                      sorted({entry['archive'] for entry in original['files']})}
    report.setdefault('steps', [])
    receipt = None
    try:
        with prepare_resources('actor-face-resource', main, logs / 'actor-eye-face.exe', logs,
                               report, measure, windows_api()) as resources:
            receipt = report['resource_inputs'][-1]
            receipt.update(suite='actor-eye-face', base_resource_suite='actor-face-resource',
                           composite_helper_sha256=sha(__file__),
                           archive_pin={'path': PIN.relative_to(ROOT).as_posix(), 'sha256': sha(PIN)},
                           clip_name_sources=source_headers,
                           clip_file_order='five C1AFU face clips, then 42 C1AUT base clips',
                           model_archive_pins=list(model_archives.values()))
            directory = resources['cwd']
            for entry in receipt['resources']:
                entry.update(model_archives[entry['archive']])
            needed = {'animtrees/generic_human.atr': 'generic_human.atr',
                      **{('xanim/' + name).lower(): f'{index}.clip'
                         for index, name in enumerate(names)}}
            for archive_path in sorted(main.glob('*.pk3'), reverse=True):
                if not needed:
                    break
                with zipfile.ZipFile(archive_path) as archive:
                    matches = [(name, needed[name.lower()]) for name in archive.namelist()
                               if name.lower() in needed]
                    if not matches:
                        continue
                    pinned = archive_receipt(archive_path, expected)
                    for name, local in matches:
                        if name.lower() not in needed:
                            raise ValueError('Ambiguous original archive entry: ' + name)
                        data = archive.read(name)
                        destination = directory / local
                        if destination.exists():
                            raise ValueError('Do not replace an already extracted private resource')
                        destination.write_bytes(data)
                        receipt['resources'].append({'path': name, 'file': local, 'bytes': len(data),
                                                     'sha256': hashlib.sha256(data).hexdigest(), **pinned})
                        del needed[name.lower()]
                    after = archive_path.stat()
                    if (after.st_size, after.st_mtime_ns) != (pinned['archive_bytes'], pinned['archive_mtime_ns']):
                        raise ValueError('Original archive changed during extraction: ' + archive_path.name)
            if needed:
                raise ValueError('Missing original FACE inputs: ' + ', '.join(sorted(needed)))
            entries = receipt['resources']
            if len(entries) != 56 or len({entry['file'] for entry in entries}) != 56 or len(
                    {entry['path'].lower() for entry in entries}) != 56:
                raise ValueError('Expected one ATR, 47 clips and eight model/parts files')
            if any(sha(directory / entry['file']) != entry['sha256'] or
                   (directory / entry['file']).stat().st_size != entry['bytes'] for entry in entries):
                raise ValueError('Private extracted resource changed before execution')
            for name, pinned in model_archives.items():
                after = (main / name).stat()
                if (after.st_size, after.st_mtime_ns) != (pinned['archive_bytes'], pinned['archive_mtime_ns']):
                    raise ValueError('Original model archive changed during preparation')
            receipt['original_resource_count'] = 56
            yield directory
    finally:
        if receipt is not None:
            (logs / 'eye-face-inputs.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
