from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0530')
prev=w.parent/'iteration-0529'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0529/BUILD_INPUTS.json').read_bytes())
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
    if b'\r\n' in (base/name).read_bytes():t=t.replace('\n','\r\n')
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
edit(v+'gsc_player_descriptor.inc',
    ('if(g->training_opening_selected&&callable_name_equal(g,name,"getstance"))',
     'if((g->training_opening_selected||g->map_player_methods_selected)&&callable_name_equal(g,name,"getstance"))'),
    ('k==GSC_PLAYER_GIVE_MAX_AMMO||k==GSC_PLAYER_SET_VIEWMODEL))',
     'k==GSC_PLAYER_GIVE_MAX_AMMO||k==GSC_PLAYER_SET_VIEWMODEL||k==GSC_PLAYER_GET_STANCE))'))
edit(v+'gsc_session.c',
    ('if(!c||c->nonce!=(uintptr_t)token)return 0;\n if(c->checking||!session_map_player_scope(c))',
     'if(!c||c->nonce!=(uintptr_t)token||c->taken==2)return 0;\n if(c->checking||!session_map_player_scope(c))'),
    (' c->checking=0;\n if(!ok)c->cancelled=1;\n return ok;\n}\n/* A value of zero',
     ''' c->checking=0;
 if(!ok)c->cancelled=1;
 /* A mapped stance read closes the last external callback while GAME
  * still holds the exact player lifetime. Only pure checks follow here. */
 else if(c->taken==1&&c->original.kind==GSC_PLAYER_GET_STANCE)c->taken=2;
 return ok;
}
/* A value of zero'''),
    ('    c.taken&&session_map_player_current((void*)c.nonce);',
     '''    (c.original.kind==GSC_PLAYER_GET_STANCE?
       c.taken==2&&session_map_player_scope(&c):
       c.taken==1&&session_map_player_current((void*)c.nonce));'''),
    ('if(s->map_player_methods_enabled&&(request->kind==GSC_PLAYER_SET_NORMAL_HEALTH||',
     'if(s->map_player_methods_enabled&&(request->kind==GSC_PLAYER_GET_STANCE||request->kind==GSC_PLAYER_SET_NORMAL_HEALTH||'))
host=h+'g_cod1_player_natives.inc'
entry=block(host,'static int PlayerNativeInvoke(', '    GscPlayerNativeRequest request;')
locals_body=block(host,'    GscPlayerNativeRequest request;','    (void)user;')
legacy=entry.replace('PlayerNativeInvoke(void *user,','PlayerLegacyInvoke(')
edit(host,
     (entry+locals_body,inc('stance.inc')+legacy.rstrip()[:-1].rstrip()+';\n'+entry),
     before_line('    request=*input;memset(&result,0,sizeof(result));',
     '''    if(input->kind==GSC_PLAYER_GET_STANCE){
        int route;
        if(PlayerNormalHealthBorrowed(input,sizeof(*input))||PlayerNormalHealthBorrowed(output,sizeof(*output))||
           PlayerNormalHealthBorrowed(error,size)||G_Cod1PlayerLifetimePrivate(input,sizeof(*input))||
           G_Cod1PlayerLifetimePrivate(output,sizeof(*output))||G_Cod1PlayerLifetimePrivate(error,size))return 0;
        route=GscMapPlayerSessionTake(input,output,current,lease,cod1EntityEpoch,level.time);
        if(route<0)return 0;
        if(route)return PlayerMapStanceRead(input,output,error,size,current,lease);
    }
    return PlayerLegacyInvoke(input,output,error,size,current,lease);
}
'''+legacy+locals_body),
    ('strcpy(result.text,(before.pm_flags&PMF_COD1_PRONE)?"prone":(before.pm_flags&PMF_DUCKED)?"crouch":"stand");',
     'strcpy(result.text,PlayerStanceName(before.pm_flags));'))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1938 and len(changes)==3,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
