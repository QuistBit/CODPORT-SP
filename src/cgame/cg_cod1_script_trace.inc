/* This is deliberately separate from render_test. Tracing a mission
 * never requests a test camera, a test clock or replacement entities. */
#include "../game/bg_cod1_script_trace.h"
static int cgScriptTraceSerial;
static c1stObservation_t cgScriptSeen[MAX_GENTITIES];

static void CG_ScriptTraceReset(int serial) {
    if (serial>0) memset(cgScriptSeen,0,sizeof(cgScriptSeen));
    cgScriptTraceSerial=serial;
}
static void CG_ScriptTrace(const centity_t *cent,const char *route,int sent,int handle,
                           const c1spx14Pose_t *pose) {
    const entityState_t *s=&cent->currentState;
    const char *path;
    c1stObservation_t *row;
    if (!cgScriptTraceSerial || !cg.snap || !C1ST_Script(s)) return;
    row=cgScriptSeen+s->number;
    if (!C1ST_Change(row,cgScriptTraceSerial,cg.snap->serverTime,s,route,sent,handle,pose)) return;
    path=s->modelindex>0 && s->modelindex<MAX_MODELS?CG_ConfigString(CS_MODELS+s->modelindex):NULL;
    CG_Printf("[script_render] stage=client serial=%d tick=%d ent=%d model=%d path=%s density=%d hidden=%d "
              "route=%s epoch=%u.%u gen=%u parts=%d nodes=%d lease=%u.%u clip=%s handle=%d submitted=%d "
              "xyz=%.3f,%.3f,%.3f angles=%.3f,%.3f,%.3f\n",
              cgScriptTraceSerial,cg.snap->serverTime,s->number,row->model,path&&*path?path:"-",s->density,
              row->hidden,route,(unsigned)(row->epoch>>32),(unsigned)row->epoch,row->generation,row->parts,
              row->nodes,(unsigned)(row->lease>>32),(unsigned)row->lease,C1ST_Clip(pose),handle,sent,cent->lerpOrigin[0],cent->lerpOrigin[1],cent->lerpOrigin[2],
              cent->lerpAngles[0],cent->lerpAngles[1],cent->lerpAngles[2]);
}
