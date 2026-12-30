/* A real script_vehicle with a visible, linked script_model. The latter is
 * an animated passenger, never a player controller or a weapon operator. */
#include "g_cod1_render_vehicle.h"

/* Verified map inputs for the exercise. Adding an example does not bypass
 * the ordinary definition, factory, hull, bone, link or clip validators. */
static const rtVehicleExample_t rtVehicleExamples[]={
    {"germanfordtruck","vehicle_german_truck",RT_DRIVER,"germantruck_driver_drive_loop",0,0,120,90}
};
static struct { int settled,reported,opening; } rtVehicle;

const rtVehicleExample_t *G_RenderTestVehicleSelection(void) {
    unsigned i;
    const RT_Choice *c=&rt.choice;
    if (!g_renderTestActive || rtBsp.active || rt.staticPage || c->link ||
        c->zone!='E'-'A' || c->slot!=-1 || c->page!=-1 || *c->pick || *c->anim ||
        !RT_BaseName(c->vehicle)) return NULL;
    for (i=0;i<sizeof(rtVehicleExamples)/sizeof(rtVehicleExamples[0]);i++) {
        const rtVehicleExample_t *s=rtVehicleExamples+i;
        if (!Q_stricmp(c->vehicle,s->definition) && RT_BaseName(s->model) &&
            RT_BaseName(s->definition)) return s;
    }
    return NULL;
}
static void RT_VehiclePlan(int zone) {
    const rtVehicleExample_t *s=G_RenderTestVehicleSelection();
    if (!s) return;
    RT_Define(zone,0,-1,"xmodel","vehicle",s->model,"",s->x,s->y,s->z,s->yaw);
    RT_Define(zone,1,-1,"xmodel","rig",s->occupant,s->clip,s->x,s->y,s->z,0);
}
static void RT_VehicleReport(const char *phase,int attached,const char *reason) {
    G_Printf("[render_test] stage=vehicle zone=E page=-1 definition=%s phase=%s parent=%u child=%u pgen=%u cgen=%u tag=%s bone=%d attached=%d ok=%d reason=%s time=%d tick=%d settled=%d\n",
             RT_BaseName(rt.choice.vehicle)?rt.choice.vehicle:"invalid",phase,
             rtLink.ref[0].slot,rtLink.ref[1].slot,rtLink.ref[0].generation,
             rtLink.ref[1].generation,rtLinkTag,rtLink.index,attached,!reason,
             reason?reason:"ok",rt.now,level.time,rtVehicle.settled);
}
static void RT_VehicleMatrix(const char *kind,const float m[12]) {
    G_Printf("[render_test] stage=vehicle_matrix zone=E phase=ready kind=%s matrix=%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g time=%d tick=%d\n",
             kind,m[0],m[1],m[2],m[3],m[4],m[5],m[6],m[7],m[8],m[9],m[10],m[11],rt.now,level.time);
}
static int RT_VehicleRetire(void) {
    RT_Object *child=rt.objects+1;
    if (child->active) {
        RT_FreeObject(child);
        if (G_Cod1EntitySameAllocation(&child->owner)) {
            child->active=1;
            return 0;
        }
    }
    if (!G_RenderTestVehicleClose()) return 0;
    rt.objects[0].active=0;
    if (rtVehicle.opening) {
        G_RenderTestRigsReset();
        RT_VehicleReport("retire",0,NULL);
    }
    memset(&rtVehicle,0,sizeof(rtVehicle));
    return 1;
}
static void RT_VehicleFail(const char *reason) {
    if (rtLink.bad) return;
    rtLink.pending=0;
    rtLink.bad=1;
    RT_VehicleReport("failed",rtLink.created,reason);
    rt.objects[0].reason=rt.objects[1].reason=15;
    if (G_Cod1ScriptFrameEntered()) RT_VehicleRetire();
    RT_Publish();
}
static int RT_VehicleLive(void) {
    const gentity_t *parent,*child;
    int i;
    if (!G_RenderTestVehicleSelection() || rt.total!=2 || rtLink.bad ||
        level.restarted || level.spawning || level.framenum!=rtLink.frame ||
        level.time!=rtLink.tick) return 0;
    for (i=0;i<2;i++) {
        RT_Object *o=rt.objects+i;
        if (!o->active || memcmp(rtLink.ref+i,&o->owner,sizeof(o->owner)) ||
            !G_Cod1EntitySameAllocation(&o->owner)) return 0;
    }
    parent=g_entities+rtLink.ref[0].slot;
    child=g_entities+rtLink.ref[1].slot;
    return parent->r.linked && !parent->client && parent->s.eType==ET_GENERAL &&
           parent->s.density==COD1_VEHICLE_NET_MARKER && parent->s.modelindex &&
           parent->classname && !strcmp(parent->classname,"script_vehicle") &&
           child->r.linked && !child->client && child->s.eType==ET_GENERAL &&
           child->s.density==COD1_SCRIPT_MODEL_NET_MARKER && child->s.modelindex &&
           child->classname && !strcmp(child->classname,"script_model");
}
static int RT_VehicleTag(void) {
    GscTreeModel live,*child;
    cod1ScriptTagResult_t row;
    const GscEntityRef *parent=rtLink.ref;
    const gentity_t *p;
    if (!RT_LinkCurrent(&rtLink) || !(child=G_Cod1ScriptTreeAcquire(parent+1)) ||
        !G_Cod1ScriptTreeCurrent(parent+1,child) || memcmp(child,rtLink.model+1,sizeof(*child)) ||
        !G_Cod1VehicleScriptTree(parent,&live) || !live.topology) return 0;
    if (rtLink.index<0) {
        if (G_Cod1VehicleScriptTag(parent,&live,rtLinkTag,-1,&row)!=1 ||
            !RT_LinkCurrent(&rtLink) || row.index<0 || row.hasMatrix) return 0;
        rtLink.model[0]=live;
        rtLink.index=row.index;
    }
    if (memcmp(&live,rtLink.model,sizeof(live)) ||
        G_Cod1VehicleScriptTag(parent,&live,rtLinkTag,rtLink.index,&row)!=1 ||
        !RT_LinkCurrent(&rtLink) || row.index!=rtLink.index || !row.hasMatrix) return 0;
    p=g_entities+parent->slot;
    return C1EL_Parent(p->r.currentOrigin,p->r.currentAngles,1,row.matrix,rtLink.tag);
}
static void G_RenderTestVehicleScript(void) {
    const char *why;
    RT_Object *child=rt.objects+1;
    if (rtLink.bad) { RT_VehicleRetire(); return; }
    if (rtLink.pending) { RT_VehicleFail("missing-visit"); return; }
    if (!G_Cod1ScriptFrameEntered()) { RT_VehicleFail("script-frame"); return; }
    if (!G_RenderTestVehicleSelection() || rt.total!=2) {
        RT_VehicleFail(rt.choice.link?"conflict":"unsupported"); return;
    }
    if (!rtLink.created && (!g_entities[0].inuse || !g_entities[0].client ||
        g_entities[0].client->pers.connected!=CON_CONNECTED)) return;
    rtLink.frame=level.framenum;
    rtLink.tick=level.time;
    if (!rtLink.created) {
        rtVehicle.opening=1;
        why=G_RenderTestVehicleOpen(rtLink.ref);
        if (why) { RT_VehicleFail(why); return; }
        rt.objects[0].owner=rtLink.ref[0];
        rt.objects[0].active=1;
        RT_VehicleReport("spawn",0,NULL);
        if (!RT_LinkSpawn(1)) { RT_VehicleFail("spawn-model"); return; }
    }
    if (!RT_LinkCurrent(&rtLink) ||
        !G_RenderTestVehicleStep(rtLink.ref,&rtVehicle.settled) ||
        !RT_LinkCurrent(&rtLink)) { RT_VehicleFail("vehicle-frame"); return; }
    if (!G_RenderTestRig(g_entities+rtLink.ref[1].slot,child->model,child->anim,rt.now,!rtLink.created) ||
        !RT_LinkCurrent(&rtLink)) { RT_VehicleFail("rig-pose"); return; }
    if (!RT_VehicleTag()) { RT_VehicleFail("vehicle-tag"); return; }
    if (!rtLink.created) {
        /* The driver setup in maps/_vehiclechase places the clip start
         * relative to the tag, then binds while keeping that world pose. */
        vec3_t anchorAngles,origin,angles;
        if (!C1EL_Angles(rtLink.tag,anchorAngles) ||
            !GRT_RigStart(rtLink.ref+1,rtLink.tag+9,anchorAngles,origin,angles) ||
            !RT_LinkSetPose(1,origin,angles)) { RT_VehicleFail("start-pose"); return; }
        if (!RT_LinkCall(GSC_ENTITY_LINK_CHECK) || !RT_LinkCall(GSC_ENTITY_LINK_ATTACH)) {
            RT_VehicleFail("bind"); return;
        }
        rtLink.created=rtLink.first=1;
    }
    if (!RT_LinkCheck(1) || !C1EL_Multiply(rtLink.local,rtLink.tag,rtLink.expected)) {
        RT_VehicleFail("tag-edge"); return;
    }
    rtLink.pending=1;
}
static void G_RenderTestVehicleVisit(int slot) {
    int i;
    float world[12];
    if (!rtLink.pending || slot!=(int)rtLink.ref[1].slot) return;
    rtLink.pending=0;
    if (!G_Cod1LinkReadStamp(rtLink.ref+1) || !RT_LinkPose(1,world)) {
        RT_VehicleFail("visit-pose"); return;
    }
    if (rtLink.first || rtLink.verbose || (rtVehicle.settled && !rtVehicle.reported)) {
        RT_VehicleReport(rtVehicle.settled?"ready":"seat",1,NULL);
        if (rtVehicle.settled) {
            RT_VehicleMatrix("tag",rtLink.tag);
            RT_VehicleMatrix("local",rtLink.local);
            RT_VehicleMatrix("world",world);
        }
        for (i=0;i<2;i++) {
            const gentity_t *e=g_entities+rtLink.ref[i].slot;
            const float *o=e->r.currentOrigin,*a=e->r.currentAngles;
            G_Printf("[render_test] stage=game zone=E page=-1 slot=%d ent=%d type=%d class=%s model=%d xyz=%.1f,%.1f,%.1f angles=%.1f,%.1f,%.1f parent=%d tag=%s anim=%s time=%d visible=%d linked=%d name=%s\n",
                     i,e->s.number,e->s.eType,e->classname,e->s.modelindex,o[0],o[1],o[2],a[0],a[1],a[2],
                     i?(int)rtLink.ref[0].slot:-1,i?rtLinkTag:"-",i?rt.objects[i].anim:"-",rt.now,
                     !(e->s.eFlags&EF_NODRAW),e->r.linked,e->model);
        }
    }
    if (rtLink.first || (rtVehicle.settled && !rtVehicle.reported)) {
        for (i=0;i<2;i++) VectorCopy(g_entities[rtLink.ref[i].slot].r.currentOrigin,rt.objects[i].origin);
        RT_Publish();
    }
    rtVehicle.reported=rtVehicle.settled;
    rtLink.first=rtLink.verbose=0;
}
