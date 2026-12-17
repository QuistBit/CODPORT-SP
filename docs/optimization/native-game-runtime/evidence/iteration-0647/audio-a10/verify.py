"""Read-only post-link check. No executable is started."""
from pathlib import Path
import json,re,sys
from audit import check,pin,digest,read
markers={
 'qagamex86.dll':['[A06 G] %s n=%llu j=%u total=%u lost=%u','COMMIT','REPORT'],
 'cgamex86.dll':['[A06 CG] %s n=%llu j=%u total=%u lost=%u','REFRESH','[E0607 STOP]','[E0607 RETIRE]','[E0606 SAMPLE]','[E0607 AMBIENT]','[E0595 SCENE]'],
 'WolfSP.exe':['[A07] %s n=%llu j=%u total=%u lost=%u','[A01 STOP]','s_e0331Pcm','PUBLISH','CANCEL'],
 'uix86.dll':['[E0337 UI]']}
def inspect(folder):
    files={}
    for name,labels in markers.items():
        data=(folder/name).read_bytes()
        assert all(label.encode() in data for label in labels),name
        files[name]=pin(data)
    return files

def verify(root,overlay,d,receipt):
    inputs=check('compiled',root,overlay,d)
    assert inputs==read(receipt/'inputs.json')
    logs=receipt/'logs'
    tests=read(root/'iteration-0644/GAME.json')['tests']
    locations=read(overlay/'CLOSURE.json')
    codes={}
    warnings={}
    for label in ['materialize','compiled','linked','abi-GAME','abi-PAIR']+[
        'compile-'+Path(k).stem for k in locations['compile']]+['link-'+k for k in locations['links']]:
        codes[label]=int((logs/(label+'.rc')).read_text())
        assert not codes[label]
        raw=(logs/(label+'.txt')).read_bytes()
        if label.startswith('abi-'):assert pin(raw)==tests[label[4:]]
        matches=re.findall(rb'warning ((?:C|LNK)\d+):',raw)
        if matches:warnings[label]=[k.decode() for k in matches]
    assert warnings=={'compile-cg_servercmds':['C4090'],'compile-g_cod1_gsc_test':['C4005']}
    for label,key,prior in [('cg_servercmds',b'cg_cod1_loop_fx.inc(23): warning C4090:', 'iteration-0624/rebuilt/obj/cgame/compile-2.log'),
                            ('g_cod1_gsc_test',b'winbase.h(847): warning C4005: INFINITE:', 'iteration-0638/game-fields/obj/game/compile.log')]:
        assert key in (logs/('compile-'+label+'.txt')).read_bytes() and key in (root/prior).read_bytes()
    return dict(basis='E0646',abi=[86,61],protocol=61,drivers=tests,
                files=inspect(d/'bin'),return_codes=codes,warnings=warnings,
                bindings=sum(len(m['files']) for m in locations['compile'].values()),
                input_records=len(inputs),input_digest=digest(inputs),
                plan=pin((overlay/'PLAN.json').read_bytes()),closure=pin((overlay/'CLOSURE.json').read_bytes()),
                objects={p.name:pin(p.read_bytes()) for p in (d/'new').glob('*/*.obj')})
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    expected=read(Path(__file__).with_name('RESULT.json'))
    args=[Path(s).resolve() for s in sys.argv[1:]]
    if len(args)==1:
        assert inspect(args[0])==expected['files']
        print('PASS 4 A10 binary hashes and marker sets')
    else:
        assert verify(*args)==expected
        print('PASS dependencies, build receipts, A10 binary hashes and marker sets')
