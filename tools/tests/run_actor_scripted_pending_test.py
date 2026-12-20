"""Build the pending animscripted regression with an MSVC x86 developer shell."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

root = Path(__file__).resolve().parents[2]
game = root / 'src/game'
host = game / 'gsc_host'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--out', type=Path, required=True)
parser.add_argument('--asan', action='store_true')
args = parser.parse_args()
out = args.out.resolve()
if (not __debug__ or os.environ.get('VSCMD_ARG_TGT_ARCH') != 'x86'
        or any(os.environ.get(k) for k in ('CL', '_CL_', 'LINK', '_LINK_'))
        or not out.is_relative_to(root / 'build') or out.exists()):
    parser.error('Use MSVC x86, assertions and a new output directory inside build')
out.mkdir(parents=True)
inputs = {}


def read(path):
    data = path.read_bytes().replace(b'\r\n', b'\n')
    inputs[path.relative_to(root).as_posix()] = hashlib.sha256(data).hexdigest()
    return data.decode('utf-8')


def declaration(src, name):
    end = src.index('} ' + name + ';') + len(name) + 3
    return src[src.rindex('typedef struct {', 0, end):end] + '\n'


def function(src, name):
    start = src.index(name)
    return src[start:src.index('\n}', start) + 2] + '\n'


reg = read(host / 'g_cod1_actor_registry.inc')
prefix = read(host / 'g_cod1_actor_scripted_prefix.inc')
assert prefix.count('FreshPrefixReady(cod1Actors+after.actorIndex)') == 1
fixture = declaration(read(game / 'g_cod1_actor.h'), 'cod1ActorTurretMount_t')
fixture += declaration(reg, 'cod1ActorQueuedState_t')
fixture += """
typedef struct {
    uint64_t serial;
    cod1ActorScriptedAux_t scriptedAux;
    cod1ActorQueuedState_t critical;
    cod1ActorTurretMount_t turretMount;
    struct { int32_t lifeWords[(0x2a4-0x26c)/4+1]; } defaults;
} cod1ActorRecord_t;
"""
fixture += function(reg, 'static cod1ActorCriticalState_t ActorStateQueueKernel(')
fixture += function(reg, 'static void ActorStateQueueCommit(')
fixture += function(prefix, 'static int FreshPrefixReady(')
(out / 'pending.inc').write_text(fixture, encoding='utf-8')
case = root / 'tools/tests/actor_scripted_pending_test.c'
for path in [case, game / 'g_cod1_actor_scripted_prefix.h',
             game / 'g_cod1_actor_critical_core.h', game / 'g_cod1_actor_scripted_queue_core.h']:
    read(path)
cmd = ['cl.exe', '/nologo', '/W3', '/WX', '/TC', '/O2', '/I' + str(game), '/I' + str(out)]
if args.asan:
    cmd.extend(['/fsanitize=address', '/Zi'])
    lib = Path(shutil.which('cl.exe')).parent / 'clang_rt.asan_dynamic-i386.dll'
    shutil.copyfile(lib, out / lib.name)
subprocess.run(cmd + [str(case), '/Fe:check.exe'], cwd=out, check=True)
result = subprocess.run([out / 'check.exe'], cwd=out, check=True, stdout=subprocess.PIPE, text=True)
line = result.stdout.strip()
assert line == 'ACTOR_PENDING repeated=64 rejected=42 consumed_replace=1'
(out / 'result.json').write_text(json.dumps(dict(inputs=inputs, asan=args.asan, result=line),
                                           indent=2) + '\n', encoding='utf-8')
print(line)
