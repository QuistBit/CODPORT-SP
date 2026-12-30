from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0504')
prev=w.parent/'iteration-0503'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0503/BUILD_INPUTS.json').read_bytes())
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
assert aggregate(before)==b['source']['after'] and len(before)==1937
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
game='src/game/'
f=h+'g_cod1_damage_table.inc'
t=read(base/f)
a=t.index('/* 200750AB')
z=t.index('/* 1 published',a)
fn=t[a:z].replace('DamageTableNumber','C1_ReadFieldFloat').replace('    char token[BIG_INFO_STRING];','''    char token[BIG_INFO_STRING];
    if(!text||!out||strlen(text)>=sizeof(token))return 0;''')
fn=fn.replace('one byte of a bounded Info value','one byte of a bounded value')
header='''#ifndef G_COD1_FIELD_FLOAT_H
#define G_COD1_FIELD_FLOAT_H
#include <float.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>
'''+fn+'#endif\n'
put(root/game/'g_cod1_field_float.h',header.encode())
t=t[:a]+'#include "../g_cod1_field_float.h"\n'+t[z:].replace('DamageTableNumber(','C1_ReadFieldFloat(')
put(root/f,t.encode())
f=game+'g_cod1_node_registry.inc'
t=read(base/f)
t=sub(t,'#include <float.h>','#include <float.h>\n#include "g_cod1_field_float.h"')
t=sub(t,'float origin[3],angles[3];','float origin[3],angles[3],radius;')
t=sub(t,'static int Cod1NodeFloat(','''static int Cod1NodeRadiusField(const char*name){return !Q_stricmp(name,"radius");}
static int Cod1NodeFloat(''')
t=sub(t,'        for(j=0;j<i;j++)if(!strcmp(key,level.spawnVars[j][0]))goto invalid;','''        /* Native D990 applies radius fields in order. Other duplicate
         * keys still require their own conversion contracts. */
        if(Cod1NodeRadiusField(key)){
            if(!C1_ReadFieldFloat(value,&copy.radius))goto invalid;
        }else for(j=0;j<i;j++)if(!strcmp(key,level.spawnVars[j][0]))goto invalid;''')
t=t[:t.index('    /* radius is a genuine')]+'''    if(!strcmp(field,"radius")){
        out->kind=GSC_NODE_VALUE_FLOAT;out->number=record->radius;return 1;
    }
'''+t[t.index('    if(!strcmp(field,"origin")){',t.index('    /* radius is a genuine')):]
t=t[:t.index('static int Cod1NodeValue(')]+t[t.index('static int Cod1NodeReadPolicy('):]
t=t[:t.index('static int Cod1NodeRead(')]+t[t.index('static const GscNodeQueryHost cod1NodeHost='):]
t=t.replace('Cod1NodeReadPolicy(','Cod1NodeRead(').replace('Cod1NodeValuePolicy(','Cod1NodeValue(').replace(',int zeroRadius){','){').replace(',zeroRadius)',')')
t=t[:t.index('const GscNodeQueryHost *G_Cod1NodeRadiusQueryHost(')]+'''/* Keep the existing entry for previously selected consumers. */
const GscNodeQueryHost *G_Cod1NodeRadiusQueryHost(void){return G_Cod1NodeQueryHost();}
'''+t[t.index('static int Cod1NodeScriptMapCurrent(',t.index('const GscNodeQueryHost *G_Cod1NodeRadiusQueryHost(')):]
assert 'zeroRadius' not in t and 'Cod1NodeRadiusRead(' not in t
put(root/f,t.encode())
edit(game+'g_cod1_node_host.h',('/* Explicit original cleared-node default; authored radius remains refused. */','/* Compatibility entry. Both consumers use the same typed field reader. */'))
edit(h+'g_cod1_gsc_test.c',('#define GSC_TEST_R233_NODE_HOST (gscTestTurret.selected?G_Cod1NodeRadiusQueryHost():G_Cod1NodeQueryHost())','#define GSC_TEST_R233_NODE_HOST G_Cod1NodeQueryHost()'))
edit(game+'g_cod1_node_prepare.h',('float origin[3],yaw; int hasYaw;','float origin[3],yaw,radius; int hasYaw;'),
 (' if(v.type>17||',' if(!isfinite(v.radius)||v.type>17||'),
 ('C1NP_Dword(staged+0x44,yawBits);','C1NP_Dword(staged+0x44,yawBits);\n memcpy(staged+0x48,&v.radius,sizeof(v.radius));'))
edit(game+'g_cod1_node_prepare.inc',('''  /* Known built-in radius conversion and alternate field spelling have not
   * been admitted here. Refuse before publishing a misleading zero field. */''','''  /* Radius was converted at intake. Preserve the refusal for unsupported keys. */'''),
 ('   for(;*q;q++)if(*q>=','   if(Cod1NodeRadiusField(k))continue;\n   for(;*q;q++)if(*q>='),
 ('if(!strcmp(k,"radius")||!strcmp(k,"type"))','if(!strcmp(k,"type"))'),
 ('in.type=r->type;in.index=i;','in.type=r->type;in.index=i;in.radius=r->radius;'))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1938 and len(changes)==7,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
