from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0503')
g=w/'candidate-src/src/game'
h=g/'gsc_host'
def text(p):return p.read_text(encoding="utf-8-sig")
def pin(b):return {'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def put(name,value):
    raw=value.encode()
    if __name__=='verify':assert (w/name).read_bytes()==raw
    else:(w/name).write_bytes(raw)
p=h/'g_cod1_gsc_test.c'
def cut(path,first,last):
    s=text(path)
    assert s.count(first)==1
    return s[s.index(first):s.index(last,s.index(first))].rstrip()+'\n'
def opt(folder):
    return cut(folder/'g_cod1_client_startup.inc','static int GscTestBriefingSelection(void)' if folder!=h else 'static const c1cp47Route*GscTestVoiceRoute(void)','static int GscTestClientStartupIdentity(')
old=w.parent/'iteration-0502/candidate-src/src/game/gsc_host'
legacy=opt(old).replace('GscTestBriefingSelection','OldBriefing').replace('GscTestClientStartupOptions','OldOptions')
cap=cut(p,'static int C1CP47_ProgramPair(','static void GscTestInitPhase(')
assert cap in text(Path(__file__).parent/'selection.inc')
early=cut(h/'g_cod1_early_program_handoff.inc','static const unsigned gscEarlyKeys[]','static int GscTestEarlySelected(')
scope=cut(h/'g_cod1_declaration_namespace.inc','typedef struct {\n GscSession*session;','/* Session requests canonical')
tab=cut(h/'g_cod1_damage_table.inc','enum { C1_DAMAGE_LOCATION_COUNT','/* 200750AB')
part=early+scope+tab+cap+opt(h)+legacy
put('parts.inc',part)
put('parts.json',json.dumps({'sections':[pin(v.encode()) for v in (early,scope,tab,cap,opt(h),legacy)],'old':pin((old/'g_cod1_client_startup.inc').read_bytes())},indent=2)+'\n')
