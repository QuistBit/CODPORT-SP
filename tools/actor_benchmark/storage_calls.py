"""Per-callsite entity storage counters, profiling overlay only. No ordinary source is written."""
import hashlib, re
from collections import Counter
from pathlib import Path
import instrument as I

TARGET='G_Cod1EntityStorageProtected'
HOST='game/gsc_host/g_cod1_entity_host.c'
ALIAS=('ActorGoalBuffers','ActorGoalPrivate','ActorGoalRanges','Cod1MapModelPrivate',
       'ActorModelReadPrivate','ScriptSentientProtected','ActorAttachmentPrivate',
       'ActorScriptedQueuePrivate','SpawnerPosePrivate','WeaponRegistrationPrivate',
       'AmmoInventoryPrivate','DeleteTransactionPrivate','Cod1LateDisconnectOutput')
PREFIX='ESP920__'
OBS='C1ESP920_Observe'
PARAM='c1Esp920Tag'
DECL='#include <stddef.h>\nextern int '+OBS+'(unsigned,const void *,size_t);\n'
HELPER=r'''
/* Profiling only. Arguments are evaluated once, never dereferenced or exported.
 * A query is a new observation, never a memoized authorization. */
int C1ESP920_Observe(unsigned tag,const void *p,size_t n) {
    const int value=G_Cod1EntityStorageProtected(p,n);
    const unsigned key[]={
        (unsigned)(uintptr_t)p,(unsigned)n,(unsigned)value,
        (unsigned)level.time,(unsigned)level.num_entities,
        (unsigned)cod1EntityEpoch,(unsigned)(cod1EntityEpoch>>32),
        (unsigned)cod1ActorSerial,(unsigned)(cod1ActorSerial>>32),
        (unsigned)cod1ActorCounter,(unsigned)cod1SentientCounter,
        (unsigned)cod1EntityReady,(unsigned)cod1EntityActive,
        (unsigned)level.spawning,(unsigned)level.restarted,
        (unsigned)cod1ActorGoalBusy,(unsigned)cod1ActorGoalCancelled
    };
    _Static_assert(sizeof(void*)==4 && sizeof(size_t)==4 && sizeof(key)<=128,
                   "ESP920 needs an x86 profile and the ABP1 query slot");
    C1Perf_Query(tag>>3,(int)(tag&7u),key,(unsigned)sizeof(key));
    if(value)C1Perf_Work(@DENIED@,1);
    return value;
}
'''
def check(cond,msg):
    if not cond: raise ValueError(msg)
def active_paths(root, deep=True):
    """Use only the active copy of each file, before any source rewrites."""
    root=Path(root)
    names=(TARGET,)+(ALIAS if deep else ())
    pattern=re.compile(rb'\b(?:'+b'|'.join(n.encode('ascii') for n in names)+rb')\b')
    candidates=set()
    for folder in (root/'src', root/'tools/source-revisions/campaign/src'):
        for path in (folder/'game').rglob('*'):
            if path.suffix in ('.h','.c','.inc') and path.is_file():
                candidates.add(path.relative_to(folder).as_posix())
    direct=set()
    paths=[]
    for path in sorted(candidates):
        data=I.active(root,path).read_bytes()
        if not pattern.search(data):
            continue
        found=False
        # Work from the active, uninstrumented declaration. Every raw
        # invocation must be represented exactly once after staging.
        text=I.blank(data.decode('utf-8').replace('\r\n','\n'))
        for m in re.finditer(r'\b'+TARGET+r'\b',text):
            start=text.rfind('\n',0,m.start())+1
            if re.fullmatch(r'\s*(?:extern\s+|static\s+)?int\s*',text[start:m.start()]):
                continue
            check(re.match(r'\s*\(',text[m.end():]),path+' has a non-call reference')
            direct.add((path,m.start()))
            found=True
        if found or (deep and re.search(r'\b(?:'+'|'.join(ALIAS)+r')\b',data.decode('utf-8'))):
            paths.append(path)
    check(HOST in paths and direct,'missing storage host or callers')
    return paths, direct

def bodies(clean):
    # Use lexical extents, not a previous function in a neighboring #if.
    rx=r'(?m)^[ \t]*(?:(?:[A-Za-z_]\w*)[ \t*]+)+([A-Za-z_]\w*)\s*\('
    found=[]
    decls=re.sub(r'__declspec\([^)]*\)',lambda m:' '*len(m[0]),clean)
    for m in re.finditer(rx,decls):
        if m[1] in ('if','for','switch','while'):continue
        pos=I.after(clean,m.end()-1)
        while pos<len(clean) and clean[pos].isspace():pos+=1
        if clean[pos:pos+1]=='{':
            found.append((pos,I.after(clean,pos),m[1]))
    return found
def spans(path,text,deep):
    scan=I.blank(text)
    names=(TARGET,)+(ALIAS if deep else ())
    pat=re.compile(r'\b(C1Measured_)?('+'|'.join(names)+r')\b')
    defs=bodies(scan)
    for m in pat.finditer(scan):
        name=m[2]
        call=re.match(r'\s*\(',scan[m.end():])
        check(call,f'{path}: {name} has a non-call reference')
        start=scan.rfind('\n',0,m.start())+1
        declare=re.fullmatch(r'\s*(?:extern\s+|static\s+)?int\s*',scan[start:m.start()])
        if declare:
            if name!=TARGET:
                yield 'decl',m,call.end(),name,0
            continue
        if m[1] and name==TARGET:continue # native profiler's internal delegation
        candidates=[(a,b,f) for a,b,f in defs if a<m.start()<b]
        line=scan.count('\n',0,m.start())+1
        check(len(candidates)==1,f'{path}:{line} {name} owner ambiguous: {candidates}')
        owner=candidates[0][2].removeprefix('C1Measured_')
        if m[1]:
            check(name==owner and name in ALIAS,'unexpected measured bridge')
            yield 'bridge',m,call.end(),owner,line
        else:yield 'call',m,call.end(),owner,line
def augment(root,changes,sites,original,deep=True):
    """Call after I.staging and before generating table.h. Works on staged byte strings."""
    root=Path(root)
    check(TARGET in sites.labels,'keep the measured entry as the conservation oracle')
    check(not any(k.startswith(PREFIX) for k in sites.labels),'already instrumented')
    manifest=[]
    forwards=Counter()
    direct=set()
    paths,expected=active_paths(root,deep)
    aliases=Counter()
    for path in paths:
        raw=I.active(root,path).read_bytes()
        source=raw.decode('utf8').replace('\r\n','\n')
        check(PARAM not in source and OBS not in source,path+' already rewritten')
        digest=hashlib.sha256(raw).hexdigest()
        if path in original:check(digest==original[path],path+' changed while staging')
        original[path]=digest
        text=changes[path].decode('utf8') if path in changes else source
        # Original line numbers, independent of wrapper lengths.
        src=[(m[2],owner,line,m.start()) for kind,m,_,owner,line in spans(path,source,deep) if kind=='call']
        actual=list(spans(path,text,deep))
        check([(m[2],owner) for kind,m,_,owner,_ in actual if kind=='call']==
              [(k,o) for k,o,_,_ in src],'staging changed calls in '+path)
        index=0
        edits=[]
        need_decl=False
        for kind,m,opening,owner,_ in actual:
            callee=m[2]
            at=m.end()+opening
            if kind=='decl':
                aliases[callee]+=1
                edits.append((at,at,'unsigned '+PARAM+','))
                continue
            if kind=='bridge':
                edits.append((at,at,PARAM+','))
                continue
            callee0,owner0,line,position=src[index];index+=1
            if callee==TARGET:
                need_decl=True
                check((path,position) not in direct,'duplicate storage call')
                direct.add((path,position))
                edits.append((m.start(),m.end(),OBS))
            if deep and owner in ALIAS and callee==TARGET:
                # The actual storage check, after every local short-circuit.
                tag=PARAM
            elif deep and (owner,callee) in (('ActorGoalBuffers','ActorGoalRanges'),('ActorGoalRanges','ActorGoalPrivate')):
                forwards[owner]+=1
                tag=PARAM
                if owner=='ActorGoalRanges':
                    # Distinguish envelope, input, output and error fallback.
                    tag='('+PARAM+'|'+str(forwards[owner])+'u)'
            else:
                leaf='ActorGoalPrivate' if callee in ('ActorGoalBuffers','ActorGoalRanges') else callee
                if callee==TARGET:leaf=owner
                stem=Path(path).stem
                name=f'{PREFIX}{leaf}__{owner}__{stem}__L{line}i{index}'
                check(name not in sites.labels,'duplicate site '+name)
                site=sites.add('Actor',name,'query')
                manifest.append(dict(site=site,label=name,leaf=leaf,caller=owner,callee=callee,path=path,line=line,ordinal=index))
                tag=str(site*8)+'u'
            edits.append((at,at,tag+','))
        for a,b,val in sorted(edits,reverse=True):text=text[:a]+val+text[b:]
        if need_decl:text=DECL+text
        changes[path]=text.encode('utf8')
    check(direct==expected,'direct site inventory changed: '+str((direct-expected,expected-direct)))
    if deep:
        check(aliases.keys()==set(ALIAS),'missing local declaration')
        check(forwards=={'ActorGoalBuffers':1,'ActorGoalRanges':4},'range branches changed')
    denied=sites.add('Actor','ESP920_blocked','work')
    text=changes[HOST].decode('utf8')
    mark='#include "g_cod1_actor_inherited_entry.inc"'
    changes[HOST]=I.once(text,mark,HELPER.replace('@DENIED@',str(denied))+mark).encode('utf8')
    check(len(sites.rows)<=2048,'ABP1 site limit exceeded')
    return manifest
def lean(points):
    """Keep actual engine boundaries and replay, without hot scope timers."""
    roots=('SV_FrameWithBudget','SV_CallDObjFrameWork','Com_Frame','G_RunFrameSlice',TARGET)
    keep=[dict(name=p['name'],path=p['path'],group=p['group'],wrap=False)
          for p in points if p['name'] in roots]
    if all(p['name']!=TARGET for p in keep):
        keep.append(dict(name=TARGET,path=HOST,group='Actor',wrap=False))
    check(len(keep)==len(roots),'profile lacks timing boundaries')
    guard=next(p for p in keep if p['name']==TARGET)
    guard['metrics']=[dict(anchor='if (!size) return 0;',before='C1PERF_WORK("'+TARGET+'",1);\n    ')]
    known={q['path'] for q in keep}
    extra=[('qcommon/common.c','Com_PaceLocalDraw'),
           ('server/sv_cod1_frame_work.inc','SV_Cod1GameClientThink'),
           ('cgame/cg_draw.c','CG_Draw2D'), ('cgame/cg_view.c','CG_DrawActiveFrame')]
    return keep+[dict(path=p,name=k,group='ENGINE',wrap=False) for p,k in extra if p not in known]
