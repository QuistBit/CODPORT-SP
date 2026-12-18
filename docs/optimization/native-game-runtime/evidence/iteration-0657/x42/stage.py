"""Read-only E0654 generator. No files written by candidate()."""
from pathlib import Path
import hashlib,re
if not __debug__:raise RuntimeError('Assertions required')
here=Path(__file__).resolve().parent
x41=here.parent/'x41'
def read(p):return p.read_text('utf-8-sig')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def once(s,a,b):
 if s.count(a)!=1:raise ValueError(a)
 return s.replace(a,b)
def load(p,h):
 if sha(p)!=h:raise ValueError(p.name)
 return dict(__file__=str(p),__name__='isolated')
def diagnose(src,base,name,codes):
 def hook(m):
  width=200 if base==400 else 100
  terms=m[1].split('||')
  lines=[]
  for t in terms:
   if t.count('(')!=t.count(')'):raise ValueError('nested disjunction '+t)
   i=base+len([j for j in codes if base<=j<base+width])
   if i>=base+width:raise ValueError('code space')
   codes[i]=name+' '+ ' '.join(t.split())
   value=f'X42Identify({i})' if name=='M47' else '-'+str(i)
   lines.append(f'if({t.strip()})return {value};')
  return '\n    '.join(lines)
 return re.sub(r'if\s*\(([^;{}]+?)\)\s*return 0;',hook,src)
def build(game_root,m49_directory,slot=178,foliage=True):
 game=Path(game_root).resolve()
 if type(slot)!=int or not 1<=slot<1024:raise ValueError('slot')
 path=Path(m49_directory).resolve()/'stage.py'
 m=load(path,'7d31be498b5794cbef8141c89677b8d787ed1d87fe48ff31e6a641ec915ea8fa')
 exec(compile(read(path),str(path),'exec'),m)
 result=m['candidate'](game)
 path=x41/'probe.py'
 v=load(path,'d98fefecfbde8700aedea6d39b25507fe54cfcc0d4f772f3df36ad1bc6f3e345')
 # Load only the pinned X41 generator, without its CLI or test code.
 src=read(path).split('def run():')[0]
 src=once(src,'game=Path(sys.argv[1]).resolve()/\'src/game\'','game=given')
 src=once(src,'work=Path(sys.argv[2]).resolve()','work=None')
 v['given']=game
 exec(compile(src,str(path),'exec'),v)
 old,_=v['overlay']()
 codes={1:'capture',2:'slot/subject',3:'entity stage/time',4:'inuse/think/nextthink',5:'opening changed',6:'physical interval',
        90:'owner factory program',91:'owner factory target',92:'owner bootstrap target'}
 header=read(x41/'origin.h')
 header=header[:header.index('int C141Held')]
 clock='gsc_host/g_cod1_actor_map_clock.inc'
 actor=old[clock]
 a=actor.index('static int C141Owner(')
 b=actor.index('int C141Actor(',a)
 c=actor.index('static int ActorMapClockCurrent(',b)
 owner=diagnose(actor[a:b],100,'Owner',codes)
 owner=owner[:owner.index('    return a->spawnCompletion.operation?')]+'''    if(a->spawnCompletion.operation){
     if(a->spawnCompletion.program!=k->key.program)return -90;
     return ActorFactoryCompletedTarget(l,m->runtime,m->catalog)?1:-91;
    }
    return FreshBootstrapTarget(l)?1:-92;
}
'''
 body=actor[b:c]
 fields=body[body.index(' p->actor='):body.index(' return 1;')]
 body=once(body,fields,'')
 body=once(body,' if(!C141Owner(k,&row)||',fields+' {int rc=C141Owner(k,&row);if(rc!=1)return rc;}\n if(')
 body=diagnose(body,200,'Actor',codes)
 result[clock]=actor[:actor.index('typedef struct {\n GscEntityRef ref;\n int previous,now,gameFrame;')]+header+owner+body+actor[c:]
 host='gsc_host/g_cod1_gsc_test.c'
 h=old[host]
 decl=h.index('typedef struct {\n GscEntityRef ref;\n int previous,now,gameFrame;')
 end=h.index('void C141Dispatch(',h.index('extern int C141Actor(',decl))
 body=diagnose(h[h.index('extern int C141Actor(',decl):end],300,'Host',codes)
 h=h[:decl]+header+body+'''int X42Started(int frame){return c141Start.session&&frame==c141Start.frame;}
'''+h[h.index('\n}',end)+2:]
 start='C141Started(levelTime);'
 h=once(h,start,start+r'''
    G_Printf("[X42] start slot=%d p=%d h=%d f=%d epoch=%llu session=%llu grant=0\n",
             '''+str(slot)+''',level.previousTime,level.time,level.framenum,c141Start.epoch,c141Start.session);''')
 result[host]=h
 entity='gsc_host/g_cod1_entity_host.c'
 h=result[entity]
 a=h.index('int M47Identify(int cursor,int slot,M47Identity *result){')
 b=h.index('\n}',a)+2
 part=diagnose(h[a:b],400,'M47',codes)
 part=once(part,'memcpy(result,&x,sizeof(x));return 1;', 'memcpy(result,&x,sizeof(x));X42Identify(0);return 1;')
 result[entity]=h[:a]+'extern int X42Identify(int);\n'+part+h[b:]
 s=result['g_main.c']
 if foliage:
  decl='vmCvar_t bg_prone_yawcap,bg_prone_softyawedge,g_playerTrailTime;'
  s=once(s,decl,decl+'\nstatic vmCvar_t e0656Foliage[5];')
  mark='    { &bg_prone_softyawedge, "bg_prone_softyawedge", "1", CVAR_CHEAT, 0, qfalse },'
  s=once(s,mark,mark+''.join('\n    { &e0656Foliage[%d], "bg_foliagesnd_%s", "%s", CVAR_CHEAT, 0, qfalse },'%(i,k,u)
       for i,(k,u) in enumerate(zip(('minspeed','maxspeed','slowinterval','fastinterval','resetinterval'),(40,180,1500,500,500)))))
 guard='#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP\n'
 sig='static void M49Think(gentity_t *ent,int terminal) {'
 s=once(s,sig,header+f'#define X42_SLOT {slot}\n'+read(here/'trace.inc')+'\n'+sig)
 s=once(s,'level.time = levelTime;\n    g_frameSliceStage = G_FRAME_PREPARE;', 'level.time = levelTime;\n'+guard+'    x42Seen=-1;x42Visits=0;x42OpenP=level.previousTime;x42OpenH=level.time;x42OpenFrame=level.framenum;\n#endif\n    g_frameSliceStage = G_FRAME_PREPARE;')
 s=once(s,'    M47Enter(ent);\n    G_RunFrameEntity(slot,ent);','''    X42Begin(slot);
    M47Enter(ent);
    if(x42.active)x42.entered=m47.phase;
    G_RunFrameEntity(slot,ent);
    X42End();''')
 for mark,field in [('int record=G_Cod1ScriptRecordVisit(ent);','record'),('int motion=G_Cod1ScriptMotionFrame(ent);','motion')]:
  s=once(s,mark,mark+f'\n    if(x42.active)x42.{field}={field};')
 s=once(s,'    M49Think(ent,motion==0);','    if(x42.active){x42.link=1;x42.terminal=(motion==0);}\n    M49Think(ent,motion==0);')
 s=once(s,'passed=G_Script_ScriptRun(ent);','if(terminal)X42Sample(ent,0,check,0);\n        passed=G_Script_ScriptRun(ent);')
 s=once(s,'!M47Check(ent)))check=0;','!M47Check(ent)))check=0;\n        if(terminal)X42Sample(ent,1,check,passed);')
 s=once(s,'if(check)(void)M47Take(ent);','if(check){int role=M47Take(ent);if(x42.active)x42.taken=role;}')
 assert s.count('"g_ai"')==1 and s.count('"bg_foliagesnd_')==5*foliage
 mark='            ent = &g_entities[i];\n            if (!ent->inuse) {'
 s=once(s,mark,'            ent = &g_entities[i];\n'+guard+'            if(i==X42_SLOT)x42Seen=!!ent->inuse;\n#endif\n            if (!ent->inuse) {')
 mark='        C1FP35_End(C1FP35_ENTITIES,profilePart,1);'
 s=once(s,mark,guard+r'''        if(X42Started(level.framenum))G_Printf("[X42] finish slot=%d p=%d h=%d f=%d visits=%d inuse=%d grant=0\n",
         X42_SLOT,level.previousTime,level.time,level.framenum,x42Visits,x42Seen);
#endif
'''+mark)
 ns={}
 exec(compile(read(here/'route.py'),'route.py','exec'),ns)
 result['g_main.c']=ns['refine'](s,codes,once)
 return result,codes
def candidate(game_root,m49_directory,slot=178,foliage=True):
 return build(game_root,m49_directory,slot,foliage)[0]
