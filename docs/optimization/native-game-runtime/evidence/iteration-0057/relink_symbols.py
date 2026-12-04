"""Private MAP-only relink of accepted E0050 inputs; never modifies inputs."""
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
ACCEPTED = ROOT / 'build/native-game-runtime/iteration-0048/windows-x86'
LINK = Path('C:/Program Files/Microsoft Visual Studio/18/Community/VC/Tools/MSVC/14.52.37025/bin/Hostx86/x86/link.exe')
LIBDIRS = [
    Path('C:/Program Files/Microsoft Visual Studio/18/Community/VC/Tools/MSVC/14.52.37025/lib/x86'),
    Path('C:/Program Files (x86)/Windows Kits/10/Lib/10.0.26100.0/ucrt/x86'),
    Path('C:/Program Files (x86)/Windows Kits/10/Lib/10.0.26100.0/um/x86'),
]
EXPECTED = {
    'WolfSP.exe': '385d5d348a9c6f8f0016e124f9959a35cd4450bea67568ed52a02777c8964abd',
    'uix86.dll': '5f3086e16ea0f8ce9372a0245938ade1e57ad79f55bda010e12ea448c8365b22',
}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def receipt(paths):
    return [{'path': str(p.resolve()), 'bytes': p.stat().st_size, 'sha256': sha(p)} for p in sorted(set(paths))]

def pe(path):
    b = path.read_bytes()
    p = struct.unpack_from('<I', b, 60)[0]
    assert b[p:p+4] == b'PE\0\0'
    n = struct.unpack_from('<H', b, p+6)[0]
    osz = struct.unpack_from('<H', b, p+20)[0]
    o = p+24
    assert struct.unpack_from('<H', b, o)[0] == 0x10b
    sec = []
    for i in range(n):
        x = o+osz+40*i
        name, vs, rv, sz, raw, rp, lp, nr, nl, flags = struct.unpack_from('<8sIIIIIIHHI', b, x)
        sec.append({'name': name.split(b'\0')[0].decode(), 'rva': rv, 'virtual_size': vs,
                    'raw_size': sz, 'raw_offset': raw, 'characteristics': flags})
    def offset(rva):
        for s in sec:
            if s['rva'] <= rva < s['rva']+s['raw_size']:
                return s['raw_offset']+rva-s['rva']
        raise ValueError(f'No file-backed section for RVA {rva:#x}')
    stamps = [{'cause': 'IMAGE_FILE_HEADER.TimeDateStamp', 'offset': p+8, 'rva': None}]
    er, es = struct.unpack_from('<II', b, o+96)
    if er:
        assert es >= 40
        stamps.append({'cause': 'IMAGE_EXPORT_DIRECTORY.TimeDateStamp', 'offset': offset(er)+4, 'rva': er+4})
    dr, ds = struct.unpack_from('<II', b, o+96+6*8)
    if dr:
        assert ds % 28 == 0
        for i in range(ds//28):
            d = offset(dr)+i*28
            typ = struct.unpack_from('<I', b, d+12)[0]
            if typ == 13:
                stamps.append({'cause': 'IMAGE_DEBUG_DIRECTORY[type=13 COFFGROUP].TimeDateStamp',
                               'offset': d+4, 'rva': dr+i*28+4})
    return {'bytes': b, 'sections': sec, 'stamps': stamps,
            'image_base': struct.unpack_from('<I', b, o+28)[0],
            'image_size': struct.unpack_from('<I', b, o+56)[0],
            'entry_rva': struct.unpack_from('<I', b, o+16)[0],
            'data_directories': [list(struct.unpack_from('<II', b, o+96+i*8)) for i in range(16)]}

def compare(original, candidate):
    a, b = pe(original), pe(candidate)
    for k in ('sections', 'image_base', 'image_size', 'entry_rva', 'data_directories', 'stamps'):
        assert a[k] == b[k], (original.name, 'layout differs', k)
    assert len(a['bytes']) == len(b['bytes']), 'File length differs'
    aa, bb = bytearray(a['bytes']), bytearray(b['bytes'])
    changed = []
    for s in a['stamps']:
        off = s['offset']
        av, bv = struct.unpack_from('<I', aa, off)[0], struct.unpack_from('<I', bb, off)[0]
        changed.append(dict(s, old=av, new=bv, changed=av != bv))
        aa[off:off+4] = bb[off:off+4] = b'\0'*4
    unexplained = [i for i, (x, y) in enumerate(zip(aa, bb)) if x != y]
    sections = []
    for s in a['sections']:
        off, size = s['raw_offset'], s['raw_size']
        ar, br = a['bytes'][off:off+size], b['bytes'][off:off+size]
        sections.append(dict(s, accepted_sha256=hashlib.sha256(ar).hexdigest(),
                             private_sha256=hashlib.sha256(br).hexdigest(),
                             raw_equal=ar == br,
                             equal_after_enumerated_timestamp_normalization=aa[off:off+size] == bb[off:off+size]))
    return {'passed': not unexplained, 'unexplained_difference_count': len(unexplained),
            'unexplained_first_offsets': unexplained[:64], 'sections': sections,
            'enumerated_metadata_dwords': changed, 'image_base': a['image_base'],
            'image_size': a['image_size'], 'entry_rva': a['entry_rva']}

def main():
    assert sha(LINK) == '59a0445cad5fbc30ba8aff10c05be84774fd332147c8aa2d0ca7781b542bfcae'
    for name, digest in EXPECTED.items():
        assert sha(ACCEPTED/'bin'/name) == digest, name
    assert all(p.is_dir() for p in LIBDIRS)
    env = os.environ.copy()
    env['LIB'] = ';'.join(map(str, LIBDIRS))
    env['LINK'] = env['_LINK_'] = ''
    tmp = OUT/'temp'
    tmp.mkdir(exist_ok=True)
    env['TMP'] = env['TEMP'] = str(tmp)
    report = {'schema': 1, 'created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'purpose': 'Private MAP-only relink; accepted objects/binaries/source untouched',
              'source_edits': False, 'compilation': False, 'game_launches': False,
              'tool': receipt([LINK])[0], 'script': receipt([Path(__file__)])[0],
              'environment_overrides': {k: env[k] for k in ('LIB','LINK','_LINK_','TMP','TEMP')},
              'modules': {}}
    for target, name in [('wolf', 'WolfSP.exe'), ('ui', 'uix86.dll')]:
        private = OUT/target
        private.mkdir(exist_ok=False)
        rsp = ACCEPTED/'obj'/target/'link.rsp'
        text = rsp.read_text(encoding='utf-16')
        assert '"' not in text
        args = text.split()
        assert sum(a.upper().startswith('/OUT:') for a in args) == 1
        inputs = [rsp, ACCEPTED/'bin'/name]
        for a in args:
            if a.upper().startswith('/DEF:'):
                inputs.append(Path(a[5:]))
            elif not a.startswith('/') and Path(a).is_absolute():
                inputs.append(Path(a))
        # Pin every installed library reachable through the explicitly fixed search path.
        syslibs = [p for d in LIBDIRS for p in d.glob('*.lib')]
        before = receipt(inputs+syslibs)
        args = [a for a in args if not a.upper().startswith('/OUT:')]
        stem = Path(name).stem
        args += ['/OUT:'+str(private/name), '/MAP:'+str(private/(stem+'.map')),
                 '/IMPLIB:'+str(private/(stem+'.lib')), '/PDB:'+str(private/(stem+'.pdb')),
                 '/ILK:'+str(private/(stem+'.ilk')), '/MANIFESTFILE:'+str(private/(stem+'.manifest'))]
        newrsp = private/'link.private.rsp'
        newrsp.write_bytes(b'\xff\xfe'+subprocess.list2cmdline(args).encode('utf-16-le'))
        command = [str(LINK), '@'+str(newrsp)]
        (private/'command.json').write_text(json.dumps({'argv':command,'cwd':str(private),
            'original_response':str(rsp),'environment_overrides':report['environment_overrides'],
            'argument_changes':'Only output paths redirected and /MAP added; no /DEBUG, compile or optimization switches added'},indent=2)+'\n')
        with (private/'link.log').open('wb') as log:
            result = subprocess.run(command, cwd=private, env=env, stdout=log, stderr=subprocess.STDOUT)
        after = receipt(inputs+syslibs)
        item = {'command':command,'cwd':str(private),'returncode':result.returncode,
                'inputs_before':before,'inputs_after':after,'inputs_unchanged':before==after}
        assert result.returncode == 0, (target,'link failed')
        item['comparison'] = compare(ACCEPTED/'bin'/name, private/name)
        item['artifacts'] = receipt([p for p in private.iterdir() if p.is_file()])
        report['modules'][target] = item
        (OUT/'relink-proof.json').write_text(json.dumps(report,indent=2)+'\n')
        assert before == after, (target,'an input changed')
        assert item['comparison']['passed'], (target,'section/content proof failed')
        print(target,'PASS',len(item['comparison']['enumerated_metadata_dwords']),'enumerated metadata DWORDs',flush=True)
    report['passed'] = True
    (OUT/'relink-proof.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Proof:',OUT/'relink-proof.json')

if __name__ == '__main__':
    main()
