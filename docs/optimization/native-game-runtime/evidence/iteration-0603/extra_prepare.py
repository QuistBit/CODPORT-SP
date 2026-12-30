from pathlib import Path
import sys,hashlib,subprocess,re,json
w=Path('build/native-game-runtime/iteration-0602/owner-study')
base=w/'readers-src'
out=w/'integration'
def lf(p):return p.read_bytes().replace(b'\r\n',b'\n')
def put(f,b):
    if not f.exists():f.write_bytes(b)
    assert f.read_bytes()==b,f
def sub(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new)
t=Path('src/game/g_cod1_actor_traverse_core.h')
v=lf(t).decode()
v=v.replace('G_COD1_ACTOR_TRAVERSE_CORE_H','OLD_G_COD1_ACTOR_TRAVERSE_CORE_H').replace('C1TraversePush','OldTraversePush')
put(out/'old_traverse.inc',v.encode())
for letter in 'bdei':
    key='opt_r47'+letter+'_campaign_'
    f,=(base/'tools/tests').glob(key+'*.c')
    s=lf(f).decode()
    if letter=='b':
        s=sub(s,'1,1,1,0,0,0,0,0,1,0,0,1,1,1,0};','1,1,1,0,0,0,1,1,1,0,0,1,1,1,1};')
        literals=[int(v)for v in s.split('pathfinder[]={')[1].split('}')[0].split(',')]
        assert literals==[1,43,1,0,0,1,1,0,1,1,1,0,0,0,1,1,1,0,0,1,1,1,1]
        s=sub(s,'#include "../../src/game/gsc_host/g_cod1_campaign_features47.h"','#include "g_cod1_campaign_features47.h"')
    s='#include <stdlib.h>\n#define main OriginalMain\n'+s+'\n#undef main\nint main(void){_set_error_mode(_OUT_TO_STDERR);return OriginalMain();}\n'
    put(out/('profile_'+letter+'.c'),s.encode())
