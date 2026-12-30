"""Private A63 observer. Run the same verified game.py up to the compiler, with one included file changed."""
from pathlib import Path
import runpy,hashlib
recipe_file=Path(__file__).with_name('game.py')
assert hashlib.sha256(recipe_file.read_bytes()).hexdigest()=='a0624bfb89148f8e203a5bad03b5d204dd6112694e8736a637527b570a052d4b'
prefix,sep,suffix=recipe_file.read_text('utf-8-sig').partition("group=target['compile'][1]")
assert sep
exec(compile(prefix,'game.py','exec'))
ref='2ebfc4e898df6dbd839647c9fe8d155170052e93'
where='docs/coordination/work/audio-a63'
worker=Path.home()/'.codex/worktrees/sp-audio/CODPORT-SP'/where
agent={}
for part in ["observe.inc","stage.py","read.py","README.md","pins.json","test.py"]:
    content=git('show',ref+':'+where+'/'+part)
    b=(worker/part).read_bytes()
    assert lf(b)==lf(content),part
    put(w/'a63'/part,b)
    agent[part]=pin(b)
observer=runpy.run_path(str(w/'a63/stage.py'))['stage']
k,b=observer(src)
assert k=='src/game/gsc_host/g_cod1_actor_active_prone.inc'
assert pin(b)['sha256']=='3d08c1b7ca1ea975ef375f8dc6094f7f1e63ad3527c660950b0ca2f4434e43ed'
assert k in held['dependencies'][host]['inputs']
assert b.count(b'memset(&v,0,sizeof(v));')==1
assert b.index(b'if(!n||n>=C1GA_COUNT)return 0;')<b.index(b'A63Rows(m->w+35')
# Even 16 bytes for each %.7g float and 11 for every integer fit.
fmt=b.split(b'G_Printf("')[1].split(b'"')[0].decode('ascii').replace('\\n','\n')
assert fmt.count('%.7g')==3 and fmt.endswith('%s')
line=fmt.replace('%.7g','f'*16).replace('%d','d'*11).replace('%u','u'*11).replace('%s','v'*775)
assert '%' not in line and len(line)+1<=1024
assert b'char text[1024];' in (root/'src/game/g_main.c').read_bytes()
assert b'Com_Printf( "%s", VMA( 1 ) );' in (root/'src/server/sv_game.c').read_bytes()
assert b'#define MAXPRINTMSG 4096' in (root/'src/qcommon/common.c').read_bytes()
ordinary=read(w/'GAME.json')
assert ordinary['dll']==seal(w/'ordinary/bin/qagamex86.dll')
assert ordinary['dll']['sha256']=='98089d8cf91c9b2fb17f125ace432110f754c25bb153f9f2053364a9f0f689f9'
assert ordinary['command_inputs']==change['game']
orig_src=src
src=w/'trace-src'
for name in held['dependencies'][host]['inputs']:
    put(src/name,b if name==k else (orig_src/name).read_bytes())
stage={name:seal(src/name)for name in held['dependencies'][host]['inputs']}
assert {name for name in stage if stage[name]!=inputs[name]}=={k}
inputs[k]=stage[k]
change['game']=aggregate(inputs)
inventory={j:change['files'][j]['result']if j in change['files']else seal(root/j)for j in git('ls-files','--','src').decode().splitlines()}
assert aggregate(inventory)==change['source_sha256']
inventory[k]=pin(b)
write(w/'OBSERVER.json',dict(commit=ref,provider=agent,ordinary_src_tree=change['src_tree'],delta={k:pin(b)},
    source=aggregate(inventory),buffer_limit=1024,maximum_including_nul=len(line)+1,command_inputs=change['game'],
    ordinary_game=ordinary['dll'],scope='Private observation, never installed or used for elapsed time comparisons'))
dir=w/'trace'
directory=dir/'obj/game'
deps=directory/'dependencies'
deps.mkdir(parents=True,exist_ok=True)
assert suffix.count("w/'GAME.json'")==1
exec(compile(sep+suffix.replace("w/'GAME.json'","w/'TRACE_GAME.json'"),'game.py','exec'))
assert record['normalized']!=ordinary['normalized'] and record['warnings']==ordinary['warnings']
assert record['reused']==ordinary['reused'] and record['consumed']!=ordinary['consumed']
print('source',aggregate(inventory)['sha256'],'buffer',len(line)+1)
