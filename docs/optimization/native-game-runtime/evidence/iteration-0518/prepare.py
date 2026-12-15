from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0518')
prev=w.parent/'iteration-0517'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0517/BUILD_INPUTS.json').read_bytes())
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def put(p,data):
    if __name__=='verify':assert p.read_bytes()==data,p
    elif not p.exists() or p.read_bytes()!=data:p.write_bytes(data)
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
before=scan(base)
assert aggregate(before)==b['source']['after'] and len(before)==1938
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    put(root/name,t.encode())
source=Path(__file__).parent
def prior(n,f):
    p=d/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw.decode()
def inc(name):return read(source/name).strip()+'\n'
def before_line(anchor,data):
    return anchor,data+anchor

def block(name,a,b):
    s=read(base/name);start=s.index(a)
    return s[start:s.index(b,start)]
# Authored string identity is independent from event registration and from the
# zero token after the appended end. The strict named-clock API is separate.
edit('src/qcommon/cod1_actor_generic_metadata14.h',
    ('static int C1AGM14_Valid','''/* A zero-length authored string is a real payload. ENGINE interns it
 * just like any other mark. A zero token terminates the array after end.
 * A one-frame nonloop can carry marks at phase zero without advancing. */
static int C1AGM14_Valid'''),
    ('(!m->frequency&&(m->loop||m->authoredCount))','(!m->frequency&&m->loop)'),
    ('!end||end==m->payload[i]||','!end||(!m->frequency&&i<m->authoredCount&&m->notes[i].phase!=0)||'),
    ('||(!r->intervals&&r->noteCount)||','||'),
    ('!end||end==r->notes[i].name||','!end||'),
    ('phase=(float)((double)r->notes[i].frame/r->intervals);',
     'phase=r->intervals?(float)((double)r->notes[i].frame/r->intervals):0;'))
edit(v+'gsc_vm_actor_methods.inc',
    ('       !(b=memchr(payload,0,128)) || b==payload)return 0;',
     '''       !(b=memchr(payload,0,128)))return 0;
    /* The event name identifies the registration. Its single string
     * argument may contain zero characters and still wakes a waiter. */'''))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1938 and len(changes)==2,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
