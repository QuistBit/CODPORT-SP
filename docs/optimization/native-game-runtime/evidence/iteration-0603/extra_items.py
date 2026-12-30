from pathlib import Path
import ast,hashlib,json,re
s=Path('build/native-game-runtime/iteration-0602/owner-study')
base=s/'readers-src'
out=s/'integration'
def put(f,b):
    if not f.exists():f.write_bytes(b)
    assert f.read_bytes()==b,f
def pin(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def side(control):
    assert not control
    return base
def need(test,msg):assert test,msg
p=Path('tools/tests/run_gsc_declaration_namespace_test.py')
code=p.read_text()
fn,=[t for t in ast.parse(code).body if isinstance(t,ast.FunctionDef) and t.name=='factory']
exec(compile(ast.Module(body=[fn],type_ignores=[]),str(p),'exec'))
factory,origin=factory(False)
old=b'GscEntityHost entities={t,lookup,record,validate};'
assert factory.count(old)==1
factory=factory.replace(old,b'GscEntityHost entities={t,lookup,record,ItemValidate,ItemSpawn,ItemFlagSpawn};')
put(out/'gsc_declaration_namespace_factory.inc',factory)
put(out/'gsc_declaration_namespace_build.h',b'#define NS_BUILD_ID "E0086-items"\n#define NS_CONFIGURATION "plain"\n#define NS_AVAILABLE 1\n')
put(out/'generated.json',(json.dumps(dict(origin=origin,generator=pin(p)),indent=2)+'\n').encode())
