"""Pin the final E0038 package, preserving raw and Git-filtered identities."""
import datetime
import hashlib
import json
from pathlib import Path
import subprocess

ROOT=Path(r'C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime')
EV=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0036'


def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT).decode().strip()


def main():
    paths=sorted(p for p in EV.rglob('*')if p.is_file()and p.name!='input-manifest.json')
    paths += [ROOT/n for n in ('.gitattributes','tools/tests/actor_module_identity_test.c',
        'tools/tests/run_actor_module_identity_test.py','tools/tests/run_actor_module_engine_probe.py','src/game/g_cod1_actor_module_name.h','src/game/gsc_host/g_cod1_actor_bootstrap_host.inc','src/game/gsc_host/g_cod1_actor_aitype_resources.inc','src/game/gsc_host/g_cod1_actor_entity_hooks.inc','src/game/gsc_host/g_cod1_actor_bsp_construction.inc','docs/optimization/NATIVE_GAME_RUNTIME.md',
        'docs/optimization/native-game-runtime/STATE.md','docs/optimization/native-game-runtime/TASKS.md',
        'docs/optimization/native-game-runtime/EXPERIMENTS.md','docs/optimization/native-game-runtime/BENCHMARKS.md',
        'docs/optimization/native-game-runtime/HANDOFF.md')]
    rows=[]
    for path in paths:
        raw=path.read_bytes();raw.decode('utf-8');rel=path.relative_to(ROOT).as_posix()
        rows.append({'path':rel,'physical_bytes':len(raw),'physical_sha256':hashlib.sha256(raw).hexdigest(),
            'git_blob_oid':git('hash-object','--path',rel,str(path)),
            'physical_CRLF_count':raw.count(b'\r\n')})
    assert git('branch','--show-current')=='optimization/native-game-runtime'
    assert git('rev-parse','HEAD')=='6b1260f143ccb06b11f480124fbde7e5b94a4ed9'
    assert git('rev-parse','HEAD:src')=='5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a'
    assert git('rev-parse',git('write-tree')+':src')=='5bb7b8dfe6028421ce9cb716b87eb7c968baf131'
    data={'schema':1,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'source_parent':git('rev-parse','HEAD'),'control_src_tree':git('rev-parse','HEAD:src'),'production_src_tree':'5bb7b8dfe6028421ce9cb716b87eb7c968baf131',
        'scope':'Final package pins. Physical SHA retains local bytes; git_blob_oid retains the published Git-filtered object. Evidence iteration35 is -text, test sources LF; ordinary docs may normalize CRLF to LF.',
        'manifest_self_excluded':True,'raw_payloads':'Exact raw metadata/logs/scripts restored from packed containers; no commercial resources or opaque binary payloads.',
        'files':rows,'file_count':len(rows),'physical_bytes':sum(r['physical_bytes']for r in rows)}
    (EV/'input-manifest.json').write_bytes((json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode())
    print(json.dumps({'pinned_files':len(rows),'physical_bytes':data['physical_bytes']}))


if __name__=='__main__':main()
