"""Overlay M59 on the pinned E0659 + M58 pair. No file writes."""
from pathlib import Path
import runpy
import hashlib

HERE = Path(__file__).resolve().parent
base = runpy.run_path(str(HERE.parent/'motion-m58/stage.py'))
pin, once = base['pin'], base['once']


def text(name):
    return (HERE/(name+'.inc')).read_text(encoding='utf8')


def expire():
    s = pin(HERE.parent/'motion-m30/motion.inc',
            '97fdf9b7dbafc686ac20eb91d004a8ada17607adbef9ac464fb7ea11ccdd1d9d')
    return s[s.index('typedef struct'):s.index('typedef struct {\n M30Suppression pre;')].replace('M30','M59')


def candidate(game):
    files = base['candidate'](game)
    m, h = files['g_main.c'], files['gsc_host/g_cod1_entity_host.c']
    for src, sha in [(m,'a491508fb0c292364d99d48010c674ffda2e81ac77bb70f4b4f49146774260b9'),
                     (h,'3636a597722c6e8e2627442dfd0f5b65888386b8454df1e0d22583db5259bf7c')]:
        if hashlib.sha256(src.encode()).hexdigest()!=sha:
            raise ValueError('M58 text differs')
    mark = 'M58Native M58ReadNative(M47Identity,uint64_t);'
    m,h = [once(s,mark,mark+'\n'+text('decl')) for s in (m,h)]
    m = once(m,'M47Take(const gentity_t *e)','M47Take(const gentity_t *e,M48Value *copy)')
    m = once(m,'Do not retain or consume a result after logging.',
             'Only carry a diagnostic copy. Recheck all inputs before comparison.')
    msg = '    G_Printf("[M48]'
    m = once(m,msg,'    if(copy)*copy=v;\n'+msg)
    m = once(m,'M47Take(ent);','M47Take(ent,tx?&tx->aim:NULL);')
    m = once(m,'int X42Identify(int code){x42Miss=code;',
             'static int m59Checking;\nint X42Identify(int code){if(!m59Checking)x42Miss=code;')
    m = once(m,'extern int E0659Observe(const C141Seal*);',
             'extern int E0659Observe(const C141Seal*,M59Exchange*);')
    timer = m[m.index('/* Entire lifetime is one M49Think'):m.index('static void M58Body(')]
    m = once(m,timer,'')
    timer = once(timer,'    M58Native original;','    M58Native original;\n    M48Value aim;')
    timer = timer[:timer.index('    /* The real handler')]+ '}\n'
    m = once(m,'static void E0659Visit(void){',timer+text('g')+'static void E0659Visit(M58Txn*tx){')
    m = once(m,'    if(start)rc=E0659Observe(p);',text('visit'))
    m = once(m,'if(role==1)E0659Visit();}}',
             '''if(role==1)E0659Visit(tx);}
            if(tx&&tx->phase==M58_EMPTY){
                int current=M58Current(tx,ent,M58_EMPTY);
                tx->phase=current?M58_NO_HANDLER:M58_CANCELLED;
            }
        }''')
    s = pin(Path(game)/'gsc_host/g_cod1_actor_spawn_sight.inc',
            '63765f6ba46bbd1e4f8e3198fe61d55c073f11401987e537f7bf674facf97eae')
    start = s.index('int E0659Observe(const C141Seal*p){')
    h = once(h,'#include "g_cod1_actor_spawn_sight.inc"',s[:start])
    tail = once(s[start:],'E0659Observe(const C141Seal*p){',
                'E0659Observe(const C141Seal*p,M59Exchange*x){\n M59Image before;\n int captured=0;')
    call = ' ok=ActorSightSample('
    tail = once(tail,call,' if(x)captured=M59Sample(&h,x,&before);\n'+call)
    tail = once(tail,'#undef E659V','#undef E659V\n if(captured)M59Finish(x,&h,&out,&before);')
    anchor = '#include <float.h>\nstatic int C1BodyDistance'
    h = once(h,anchor,expire()+text('host')+tail+'\n'+anchor)
    return {'g_main.c':m,'gsc_host/g_cod1_entity_host.c':h}
