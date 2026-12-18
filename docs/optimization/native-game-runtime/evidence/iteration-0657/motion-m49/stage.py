"""Build the E0654 diagnostic in memory. Caller owns any eventual materialization."""
from pathlib import Path
import hashlib
if not __debug__:raise RuntimeError('Assertions required')
here=Path(__file__).resolve().parent
def pin(p,h):
    raw=p.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=h:raise ValueError(p.name)
    return raw.decode().replace('\r\n','\n')
def once(text,marker,value):
    if text.count(marker)!=1:raise ValueError(marker)
    return text.replace(marker,value)
def work(k,p,h):return pin(here.parent/('motion-m'+str(k))/p,h)
def section(s,name):
    i=s.index(name)
    return s[i:s.index('\n}\n',i)+2]
def candidate(root):
    root=Path(root)
    m=pin(root/'g_main.c','9fd1d6eaf1857366c8a321c123f96648f1e728b46fa20d2c36558c242653089c')
    h=pin(root/'gsc_host/g_cod1_entity_host.c','ecba36cc1443fb3209c3aa0b63ba5aecf9c822827eb69179d0ce7757140cf262')
    shared=work(47,'identity.h','605cbf7d26afb25f5e5b968759d13b40eb45ec26af08e194a5420f7c2bc579ac')+'\n'+work(48,'value.h','290b7d5d0a39118a006a52202c316fade1dcbb27b175f7c6158ed7876ff18e8a')
    host='\n'.join([shared,work(47,'host.inc','9f3fbe26ebd9e71c099182fb1e242f903e91ffce718883b95a91e419dfb08a87'),
       work(44,'first.inc','0c67ed2e270a899af3cf39841618b78d2ada4e39c3b717c785c37d9f9f0fc850'),
       work(48,'sample.inc','8c938afa4d923d027ba554b75450333ffffca800f464e92220a66662dc64e891')])
    anchor='#include "g_cod1_actor_immediate_host.inc"'
    h=once(h,anchor,anchor+'\n'+host)
    queue=work(47,'queue.inc','aaac95426e2595d3200e0bdbcbaa83193b3860587fdff84abbaa8808bc7540ab')
    queue=once(queue,'return m47.id.outer.slot==m47.id.subject.slot?1:2;',work(48,'report.inc','ad8fe5d105212f2e7b6c23b64f614ef2334fc7dfcd0d8f7464311254e4932680'))
    # E0654 has no g_ai entry. Use the existing E0655/E0656 cache convention.
    if '"g_ai"' in m:raise ValueError('duplicate AI cache')
    guard='#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP\n'
    decl='vmCvar_t g_cod1SpawnAI = { -1 };'
    m=once(m,decl,decl+'\n'+guard+'static vmCvar_t g_cod1AI = { -1 };\n#endif')
    table='{ &g_cod1AIDisableSpawn,'
    m=once(m,table,guard+'\t{ &g_cod1AI, "g_ai", "1", CVAR_CHEAT, 0, qfalse, qfalse },\n#endif\n\t'+table)
    original=section(m,'void G_RunThink( gentity_t *ent ) {')
    think=once(original,'void G_RunThink( gentity_t *ent ) {','''static void M49Think(gentity_t *ent,int terminal) {
    int check=0,passed=0;
    M47Turn before;
    if(!terminal && m47.phase==2)m47.phase=0;''')
    think=once(think,'G_Script_ScriptRun( ent );','''if(terminal && m47.phase==2 && G_Cod1MapEntities() && M47Check(ent)){
            memcpy(&before,&m47,sizeof(before));check=1;
        }
        passed=G_Script_ScriptRun(ent);
        if(check && (!passed || ent->scriptStatus.scriptEventIndex!=-1 ||
           !G_Cod1MapEntities() || memcmp(&before,&m47,sizeof(before)) || !M47Check(ent)))check=0;''')
    think=once(think,'thinktime = ent->nextthink;','''if(check)(void)M47Take(ent);
    thinktime = ent->nextthink;''')
    think+='\nvoid G_RunThink(gentity_t *ent){M49Think(ent,0);}\n'
    m=once(m,original,guard+shared+'\n'+queue+'\n'+think+'#else\n'+original+'\n#endif')
    frame=section(m,'static void G_RunFrameEntity(')
    tail='    if(G_Cod1ScriptMotionFrame(ent)==2)return;'
    part=frame[frame.index(tail):]
    assert part.count('G_Cod1EntityLinkRunEntity(ent)')==1 and part.endswith('#endif\n\tG_RunThink( ent );\n}')
    new=once(part,tail,'    int motion=G_Cod1ScriptMotionFrame(ent);\n    if(motion==2)return;')
    new=once(new,'#endif\n\tG_RunThink( ent );','''    M49Think(ent,motion==0);
#else
    G_RunThink( ent );
#endif''')
    m=once(m,frame,once(frame,part,new))
    m=once(m,'    g_frameSliceEntity=slot;\n    G_RunFrameEntity(slot,ent);',
             '    g_frameSliceEntity=slot;\n    M47Enter(ent);\n    G_RunFrameEntity(slot,ent);')
    m=once(m,'if (!G_Cod1EntityFrameSlot(i,G_RunFrameOwner)','if (!M47Slot(i)')
    assert m.count('M49Think(')==3 and m.count('M47Take(ent)')==1
    return {'g_main.c':m,'gsc_host/g_cod1_entity_host.c':h}
