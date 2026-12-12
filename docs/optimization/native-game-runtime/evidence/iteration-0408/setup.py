from pathlib import Path
import sys,json,hashlib,zipfile
ev=Path('docs/optimization/native-game-runtime/evidence')
e=ev/'iteration-0407'
w=Path('build/native-game-runtime/iteration-0408')
base=w.parent/'iteration-0407'
def read(p):return p.read_text(encoding="utf-8")
def save(name,text):
    (w/name).write_bytes(text.rstrip().encode()+b'\r\n')
def patch(name,pairs):
    data=read(e/name)
    for old,new in pairs:
        assert old in data,old
        data=data.replace(old,new)
    save(name,data)
def copy(path):
    dest=w/path
    dest.parent.mkdir(parents=True,exist_ok=True)
    data=(base/path).read_bytes()
    if dest.exists():assert dest.read_bytes()==data
    else:dest.write_bytes(data)
for p in ('first.atr','second.atr','vfs/xmodel/c47','vfs/xmodelparts/c471','vfs/xmodel/crate_misc1','vfs/xmodelparts/crate_misc10'):copy(p)
save('wrapper.c',read(Path(__file__).with_name('wrapper.c')))
patch('probe.cmd',[('0407','0408'),(r'%V%\gsc_fixture.c','wrapper.c')])
patch('slice.py',[('0407','0408'),('The provider owns the final compiled node count.','The sealed request carries the compiled node count.')])
exec(read(w/'slice.py'),{})
patch('host.c',[
 ('    unsigned nodes=q->tree_index?16:0;','    CHECK(q->compiled_count==(q->tree_index?(scenario==0?3:2):0));'),
 ('GscScriptModelTreeApply(nodes,session,','GscScriptModelTreeApply(session,'),
 ('nodes==16 && ',''),
 ('    ++calls;', '''    ++calls;
    copy.compiled_count++;
    CHECK(!current(ctx,&copy));'''),
 ('    CHECK(gsc_session_prepare_program',r'''    if(!scenario)strcat(source,
        "\n#using_animtree(\"animation_rig_parachute\");\nunused(){a=%player_landing_roll;b=%parachute_landing_roll;c=%player_landing_roll;return a;}");
    CHECK(gsc_session_prepare_program'''),

 ('for(scenario=0;scenario<3;scenario++)run();','for(scenario=0;scenario<3;scenario++)run();\n    for(backend=0;backend<2;backend++){boundary(31);boundary(32);}'),
 ('int main(void){',read(Path(__file__).with_name('boundary.inc'))+'\nextern void compareDefinitions(void);\nint main(void){\n    compareDefinitions();')])
patch('engine.c',[
 ('assert(m && s->script && original &&','assert(m && s->script && original && original->nodes==2 &&'),
 ('original->nodes==16','original->nodes==(mode?2:3)')])
pins=json.loads((ev/'iteration-0403/ORIGINAL.json').read_bytes())['resources']
cases=json.loads((w/'ORIGINAL.json').read_bytes())['cases']
nested='a\n{\nb\nc\n}\nd\ne\n{\nf\ng\n}\n'
inputs=bytearray()
with zipfile.ZipFile(Path(sys.argv[1])/'main/pak5.pk3') as z:
    for label,q in cases.items():
        if label.endswith('.atr'):
            data=z.read(label)
            assert hashlib.sha256(data).hexdigest()==pins[label]['sha256']
        elif label in ['empty','single','check']:data=(w/'first.atr').read_bytes()
        elif label.startswith('bound'):data=''.join('anim%d\n'%i for i in range(35)).encode()
        elif label in ('branches','empty branch'):data=nested.encode()
        else:data=('a : %s\n{\nb\nc\n}\n'%('loopsync' if label=='empty sync' else 'complete')).encode()
        inputs+=(' '.join(map(str,[q['animCheck'],len(q['used']),*q['used'],len(data)]))+'\n').encode()+data+b'\n'
(w/'inputs.txt').write_bytes(inputs)
