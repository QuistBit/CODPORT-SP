from pathlib import Path
import shutil
w=Path('build/native-game-runtime/iteration-0458')
base=w.parent/'iteration-0456'
src=base/'candidate-src/src'
p=w/'candidate-src/src'
g=p/'game'
def read(path):return path.read_text(encoding="utf-8-sig").rstrip()
def sub(text,a,b):
    assert text.count(a)==1,a
    return text.replace(a,b)
def save(file,code):
    raw=(code.rstrip()+'\n').encode()
    if __name__=='verify':assert file.read_bytes()==raw,file
    elif not file.exists() or file.read_bytes()!=raw:file.write_bytes(raw)
if not p.exists() and __name__!='verify':shutil.copytree(src,p)
def part(file):return read(w/file)
def edit(file,*changes):
    code=read(src/file)
    for a,b in changes:code=sub(code,a,b)
    save(p/file,code)
save(p/'server/sv_cod1_play_sample.inc',part('sample.inc'))
save(g/'gsc_host/g_cod1_script_record_visit.inc',part('visit.inc'))
edit('game/cod1_dobj.h',('COD1_PLAYBACK_VERSION 2u','COD1_PLAYBACK_VERSION 3u'),('COD1_PLAY_STEP, COD1_PLAY_RESUME };','''COD1_PLAY_STEP, COD1_PLAY_RESUME, COD1_PLAY_SAMPLE };
/* Only SAMPLE returns this prefix in result.record. The command keeps
 * the cursor and never accepts a mutable event batch. */
typedef struct {
    uint32_t clip,present;
    float q[2],translation[3],phase,oldPhase;
    uint16_t cycle,oldCycle;
} cod1PlaySample_t;
typedef char cod1PlaySampleFits[(sizeof(cod1PlaySample_t)<=104)?1:-1];'''))
edit('server/sv_cod1_dobj.inc',('unsigned nodes, available;', 'unsigned nodes, available, inheritedClip;'),
     ('tree->nodes = nodes; tree->available = 0;', '''tree->nodes = nodes; tree->available = 0;
        tree->inheritedClip = s->owner ? (s->owner->playback ?
            s->owner->playback->activeClip : s->owner->inheritedClip) : 0;'''))
edit('server/sv_cod1_script_playback.inc',('int prepareTime;','int prepareTime,startTime;'))
edit('server/sv_cod1_play_api.inc',
    ('if (!tree->playback || !q->clip || q->clip!=tree->playback->activeClip) return 0;', '''if (!tree->playback) {
            unsigned leaf=q->clip&65535;
            if (!leaf || q->cursor || tree->inheritedClip!=q->clip || leaf>=c.count ||
                c.def[leaf].children || !CDPValidTree(&c,&op) ||
                !CDPSelectLeaf(&c,&op,leaf,0,0))return 0;
        } else {
            if (!q->clip || q->clip!=tree->playback->activeClip) return 0;'''),
    ('        op.present=1;op.record.clip=q->clip;\n        if (!CDPNormalStop(&c,&op)) return 0;',
     '            op.present=1;op.record.clip=q->clip;\n            if (!CDPNormalStop(&c,&op)) return 0;\n        }'),
    ('tree->playback->activeClip=begin?', 'tree->inheritedClip=0;\n    tree->playback->activeClip=begin?'),
    ('if (begin) memcpy(result->record,&op.record,sizeof(op.record));',
     '''if (begin) {
        tree->playback->startTime=q->gameTime;
        memcpy(result->record,&op.record,sizeof(op.record));
    }'''),
    ('int SV_Cod1DObjPlayback(', '#include "sv_cod1_play_sample.inc"\n\nint SV_Cod1DObjPlayback('),
    ('q.operation>COD1_PLAY_RESUME','q.operation>COD1_PLAY_SAMPLE'),
    ('!!batch!=(q.operation>=COD1_PLAY_STEP)','!!batch!=(q.operation==COD1_PLAY_STEP || q.operation==COD1_PLAY_RESUME)'),
    ('if (q.operation==COD1_PLAY_LOAD) {','''if (q.operation==COD1_PLAY_SAMPLE) {
        if (!CDPA_Sample(tree,&q,&result)) return COD1_DOBJ_STALE;
    } else if (q.operation==COD1_PLAY_LOAD) {'''))
edit('game/g_cod1_entity_host.h',('uint32_t clip,pending;', 'uint32_t clip,pending,recordLive;'),
     ('int G_Cod1EntityLinkRunEntity(gentity_t*);','int G_Cod1ScriptRecordVisit(gentity_t*);\nint G_Cod1EntityLinkRunEntity(gentity_t*);'))
edit('game/gsc_host/g_cod1_entity_playback.inc',
    ('GscPlaybackLayout(GscSession *s','GscPlaybackLayout(const GscSession *s'),
    ('int time,cod1PlayLayout_t *layout)', 'int time,unsigned leaf,cod1PlayLayout_t *layout)'),
    ('!(q->clip&65535) || (q->clip&65535)>=q->compiled_count','!leaf || leaf>=q->compiled_count'),
    ('i==(q->clip&65535) && strcmp','i==leaf && q->method==GSC_ENTITY_NORMAL_START && strcmp'),
    ('layout->row[q->clip&65535]', 'layout->row[leaf]'),
    ('GscPlaybackLayout(s,q,current,ctx,now,&layout)', 'GscPlaybackLayout(s,q,current,ctx,now,q->clip&65535,&layout)'),
    ('state->clip && (!state->cursor || state->space.runtime', 'state->clip && (!state->recordLive || state->space.runtime'),
    ('if (!state->clip) return 1;', '''if (!state->clip) {
            if (state->recordLive) {
                state->recordLive=0;
                memset(state->record,0,sizeof(state->record));
            }
            return 1;
        }'''),
    ('state->clip=start?in.clip:0;', 'state->clip=start?in.clip:0;\n    state->recordLive=start;'))
edit('game/gsc_host/g_cod1_entity_host.c',('#include "g_cod1_entity_links.inc"',
     '#include "g_cod1_entity_links.inc"\n#include "g_cod1_script_record_visit.inc"'))
edit('game/g_main.c',('if(G_Cod1ScriptMotionFrame(ent)==2)return;', '''{
        int record=G_Cod1ScriptRecordVisit(ent);
        if(record<0){G_Error("CoD script record lost its current owner");return;}
        if(record){G_RunThink(ent);return;}
    }
    if(G_Cod1ScriptMotionFrame(ent)==2)return;'''))

name='game/gsc_host/g_cod1_gsc_test.c'
save(g/'gsc_host/g_cod1_record_replace.inc',part('replace.inc'))
edit(name,('static int GscTreeModelApply(', 'static int GscTreeModelSelect('),
    ('void *ctx){\n    cod1TreeSelect_t input={0};','void *ctx,uint64_t *work){\n    cod1TreeSelect_t input={0};'),
    ('if(row)row->treeRevision=result.revision;', 'if(work)*work=result.frame;\n    if(row)row->treeRevision=result.revision;'),
    ('static int GscEntityTreeApply(const GscSession *s,const GscEntityTreeRequest *q,\n    GscEntityTreeCurrent current,void *ctx){',
     '#include "g_cod1_record_replace.inc"\n\nstatic int GscEntityTreeApply(const GscSession *s,const GscEntityTreeRequest *q,\n    GscEntityTreeCurrent current,void *ctx){'))
