"""Bounded ENGINE layout/mask/no-tree probe; needs an MSVC x86 environment.

Run only against the pinned private decoded ENGINE PE. The commercial image
is not distributed. All resource, string and arena inputs are authored leaves.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / 'tools/tests'))
import run_gsc_float32_randomfloat_test as process


def pin(path):
    data = path.read_bytes()
    return {'path': str(path.resolve()), 'bytes': len(data),
            'sha256': hashlib.sha256(data).hexdigest()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--engine', type=Path, required=True)
    p.add_argument('--build-dir', type=Path, required=True)
    args = p.parse_args()
    engine = pin(args.engine)
    assert engine['bytes'] == 21393408 and engine['sha256'] == (
        '4ac885ef7c214904ea00c29dcc8f99064711131210d64ad35629125da3cf4e02')
    compiler = shutil.which('cl.exe')
    assert compiler, 'Initialize MSVC x86 with VsDevCmd first'
    source = Path(__file__).with_name('original_pose_contract_test.c')
    directory = args.build_dir.resolve()
    directory.mkdir(parents=True, exist_ok=False)
    executable = directory / 'original-pose-contract.exe'
    cmd = [compiler, '/nologo', '/W4', '/O2', '/MT',
           '/D_CRT_SECURE_NO_WARNINGS', str(source), '/Fe:'+str(executable),
           '/Fo:'+str(directory/'probe.obj'), '/link', '/BASE:0x10000000',
           '/DYNAMICBASE']
    result = {'schema': 1, 'experiment': 'E0113', 'status': 'running',
              'engine': engine, 'source': pin(source), 'compiler': pin(Path(compiler)),
              'steps': [], 'ASan': False, 'full_ENGINE_initialized': False,
              'authored_models_strings_arena': True, 'new_game_run': False,
              'performance_claim': False}
    try:
        step = process.measure(cmd, directory, 'compile', process.windows_api(), 60)
        result['steps'].append(step)
        assert step['exit_code'] == 0 and not step['timed_out'] and step['owned_child_reaped']
        for n in range(1, 4):
            step = process.measure([str(executable), str(args.engine.resolve())],
                                   directory, 'native-'+str(n), process.windows_api(), 20)
            result['steps'].append(step)
            assert step['owned_child_reaped'] and not step['timed_out']
            stdout = Path(step['stdout']).read_text()
            stderr = Path(step['stderr']).read_text()
            if step['exit_code'] == 0:
                assert re.search(r'ORIGINAL_POSE_CONTRACT_RESULT cases=10 calls=20 passed', stdout)
                result.update(status='passed', cases=10, calls=20,
                              executable=pin(executable), stdout=stdout.strip())
                break
            # Only address reservations may be retried, at most three times.
            # Never rerun a failed semantic assertion as an ASLR failure.
            assert 'segment ' in stderr and ' unavailable error487' in stderr, stderr
        else:
            result['status'] = 'BLOCKED_NATIVE_ADDRESS_RESERVATION'
            raise RuntimeError('Original absolute data addresses unavailable; no engine calls accepted')
    finally:
        (directory/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({key: result[key] for key in ('status', 'cases', 'calls')}))


if __name__ == '__main__':
    main()
