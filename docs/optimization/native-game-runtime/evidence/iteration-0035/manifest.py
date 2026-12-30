"""Pin the final E0037 package, preserving raw and Git-filtered identities."""
import datetime
import hashlib
import json
from pathlib import Path
import subprocess

ROOT=Path(r'C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime')
EV=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0035'


def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT).decode().strip()


def main():
    paths=sorted(p for p in EV.rglob('*')if p.is_file()and p.name!='input-manifest.json')
    paths += [ROOT/n for n in ('.gitattributes','tools/tests/weapon_registry_cost_test.c',
        'tools/tests/run_weapon_registry_cost_test.py','docs/optimization/NATIVE_GAME_RUNTIME.md',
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
    assert git('rev-parse','HEAD')=='7eea153f6da40a9f8c7814768ab14178475874c7'
    assert git('rev-parse','HEAD:src')=='5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a'
    assert not git('diff','HEAD','--','src')
    data={'schema':1,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'source_parent':git('rev-parse','HEAD'),'production_src_tree':git('rev-parse','HEAD:src'),
        'scope':'Final package pins. Physical SHA retains local bytes; git_blob_oid retains the published Git-filtered object. Evidence iteration35 is -text, test sources LF; ordinary docs may normalize CRLF to LF.',
        'manifest_self_excluded':True,'raw_payloads':'Exact raw metadata/logs/scripts restored from packed containers; no commercial resources or opaque binary payloads.',
        'files':rows,'file_count':len(rows),'physical_bytes':sum(r['physical_bytes']for r in rows)}
    (EV/'input-manifest.json').write_bytes((json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode())
    print(json.dumps({'pinned_files':len(rows),'physical_bytes':data['physical_bytes']}))


if __name__=='__main__':main()
