/* E showcase only. The pair uses the same GAME spawn, SetModel and
 * LinkTo/Unlink callbacks as entity methods. No VM session or scripted
 * vehicle is synthesized. The entity pass owns every attached transform. */
#include "g_cod1_entity_host.h"
#include "gsc_host/g_cod1_script_record_edge.h"
#include "bg_cod1_entity_link_math.h"

enum { RT_LINK_NEW, RT_LINK_MOVING, RT_LINK_BOUNDARY, RT_LINK_FREE };
enum { RT_LINK_CUT_MS=3000, RT_LINK_END_MS=6000 };
static const char rtLinkTag[]="tag_driver";
static struct {
    int state,bad,pending,created,first,verbose,sample,frame,tick,index;
    GscEntityRef ref[2];
    GscTreeModel model[2];
    float tag[12],local[12],expected[12],savedOrigin[3],savedAngles[3];
} rtLink;

static int RT_LinkLive(void) {
    int i;
    if (*rt.choice.vehicle) return RT_VehicleLive();
    if (!g_renderTestActive || !rt.choice.link || rt.total!=2 || rtLink.bad ||
        level.restarted || level.spawning || level.framenum!=rtLink.frame ||
        level.time!=rtLink.tick) return 0;
    for (i=0;i<2;i++) {
        RT_Object *o=rt.objects+i;
        const gentity_t *e;
        if (!o->active || memcmp(&rtLink.ref[i],&o->owner,sizeof(o->owner)) ||
            !G_Cod1EntitySameAllocation(&o->owner)) return 0;
        e=g_entities+o->owner.slot;
        if (!e->r.linked || e->client || e->s.eType!=ET_GENERAL ||
            e->s.density!=COD1_SCRIPT_MODEL_NET_MARKER ||
            !e->s.modelindex || !e->classname || strcmp(e->classname,"script_model")) return 0;
    }
    return 1;
}
static int RT_LinkCurrent(void *user) {
    return user==&rtLink && G_Cod1ScriptFrameEntered() && RT_LinkLive();
}
static void RT_LinkReport(const char *phase,int attached,const char *reason) {
    G_Printf("[render_test] stage=link zone=E page=-1 mode=%d time=%d phase=%s parent=%u child=%u pgen=%u cgen=%u tag=%s bone=%d attached=%d ok=%d reason=%s sample=%d tick=%d\n",
             rt.choice.link,rt.now,phase,rtLink.ref[0].slot,rtLink.ref[1].slot,
             rtLink.ref[0].generation,rtLink.ref[1].generation,rtLinkTag,
             rtLink.index,attached,!reason,reason?reason:"ok",rtLink.sample,level.time);
}
static void RT_LinkMatrix(const char *phase,const char *kind,const float m[12]) {
    G_Printf("[render_test] stage=link_matrix zone=E mode=%d time=%d phase=%s kind=%s matrix=%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g sample=%d tick=%d\n",
             rt.choice.link,rt.now,phase,kind,m[0],m[1],m[2],m[3],m[4],m[5],
             m[6],m[7],m[8],m[9],m[10],m[11],rtLink.sample,level.time);
}
static int RT_LinkRetire(void);
static void RT_LinkFail(const char *reason) {
    if (rtLink.bad) return;
    rtLink.pending=0;
    rtLink.bad=1;
    RT_LinkReport("failed",rtLink.state==RT_LINK_MOVING || rtLink.state==RT_LINK_BOUNDARY,reason);
    rt.objects[0].reason=rt.objects[1].reason=14;
    /* Retire a failed edge before the ordinary entity pass can sample it.
     * During an entity visit, wait for the following script boundary. */
    if (G_Cod1ScriptFrameEntered()) RT_LinkRetire();
    RT_Publish();
}
static int RT_LinkRetire(void) {
    int i;
    if (rt.choice.link) for (i=1;i>=0;i--) {
        RT_Object *o=rt.objects+i;
        if (!o->active) continue;
        RT_FreeObject(o);
        if (G_Cod1EntitySameAllocation(&o->owner)) {
            o->active=1;
            return 0;
        }
    }
    return 1;
}
static int RT_LinkReset(void) {
    if (*rt.choice.vehicle) {
        if (!RT_VehicleRetire()) { RT_VehicleFail("retire"); return 0; }
    } else if (!RT_LinkRetire()) { RT_LinkFail("retire"); return 0; }
    memset(&rtLink,0,sizeof(rtLink));
    rtLink.index=-1;
    return 1;
}
static int RT_LinkSpawn(int i) {
    RT_Object *o=rt.objects+i;
    const GscEntityHost *h=G_Cod1EntityHost();
    const GscEntityAccessHost *a=G_Cod1EntityAccessHost();
    char path[MAX_QPATH],error[192]={0};
    GscTreeModel *tree;
    GscEntityRef ref;
    if (!h->spawn(h->user,"script_model",o->origin,&ref,error,sizeof(error)) ||
        !G_Cod1EntitySameAllocation(&ref)) return 0;
    rtLink.ref[i]=o->owner=ref;
    o->active=1;
    Com_sprintf(path,sizeof(path),"xmodel/%s",o->spec.name);
    if (!a->setmodel(a->user,&ref,path,error,sizeof(error)) ||
        !G_Cod1EntitySameAllocation(&ref) ||
        !(tree=G_Cod1ScriptTreeAcquire(&ref)) || !tree->topology ||
        !G_Cod1ScriptTreeCurrent(&ref,tree)) return 0;
    rtLink.model[i]=*tree;
    return 1;
}
static int RT_LinkSetPose(int i,const float origin[3],const float angles[3]) {
    const GscEntityHost *h=G_Cod1EntityHost();
    const GscEntityAccessHost *a=G_Cod1EntityAccessHost();
    const GscEntityRef ref=rtLink.ref[i];
    const gentity_t *e;
    char error[192]={0};
    if (!RT_LinkCurrent(&rtLink)) return 0;
    e=g_entities+ref.slot;
    if (memcmp(e->r.currentOrigin,origin,12) &&
        (!h->setorigin(h->user,&ref,origin,error,sizeof(error)) || !RT_LinkCurrent(&rtLink))) return 0;
    if (memcmp(e->r.currentAngles,angles,12) &&
        (!a->setangles(a->user,&ref,angles,error,sizeof(error)) || !RT_LinkCurrent(&rtLink))) return 0;
    return !memcmp(e->r.currentOrigin,origin,12) && !memcmp(e->r.currentAngles,angles,12);
}
static int RT_LinkMove(int i,const float origin[3],float yaw) {
    vec3_t angles={0,yaw,0};
    return RT_LinkSetPose(i,origin,angles);
}
static int RT_LinkTruck(int sample) {
    vec3_t pos;
    float f=sample/(float)RT_LINK_CUT_MS;
    VectorCopy(rt.objects[0].origin,pos);
    pos[1]+=f<1 ? (f-1)*150 : (f-1)*185;
    return RT_LinkMove(0,pos,65+48*f);
}
static int RT_LinkCall(int op) {
    const GscEntityLinkHost *h=G_Cod1EntityLinkHost();
    GscEntityLinkRequest q={0},expected;
    char error[192]={0};
    q.operation=op;
    q.child=rtLink.ref[1];
    q.now_ms=level.time;
    if (op!=GSC_ENTITY_UNLINK) {
        q.parent=rtLink.ref[0]; q.argc=rt.choice.link==1?4:2;
        if (op==GSC_ENTITY_LINK_ATTACH) {
            strcpy(q.tag,rtLinkTag);
            if (q.argc==4) {
                q.explicit_offsets=1;
                VectorSet(q.origin,0,-12,45);
                VectorSet(q.angles,0,12,0);
            }
            if (!C1EL_Bind(rtLink.tag,q.explicit_offsets,
                           q.explicit_offsets?q.origin:g_entities[q.child.slot].r.currentOrigin,
                           q.explicit_offsets?q.angles:g_entities[q.child.slot].r.currentAngles,
                           rtLink.local,NULL)) return 0;
        }
    }
    expected=q;
    if (!RT_LinkCurrent(&rtLink) ||
        h->invoke(h->user,&q,error,sizeof(error),RT_LinkCurrent,&rtLink)!=1 ||
        memcmp(&q,&expected,sizeof(q)) || !RT_LinkCurrent(&rtLink)) return 0;
    return 1;
}
/* Read back the live edge through the read-only preparation half of
 * the record API. The comparison matrix never feeds an entity pose. */
static int RT_LinkCheck(int attached) {
    cod1ScriptRecordEdge_t edge;
    float inverse[12];
    if (!RT_LinkCurrent(&rtLink) || !G_Cod1ScriptRecordPrepare(&rtLink.ref[1],&edge) ||
        !RT_LinkCurrent(&rtLink)) return 0;
    if (!attached) return !edge.parent.epoch;
    return !memcmp(&edge.parent,rtLink.ref,sizeof(edge.parent)) &&
           C1EL_Inverse(rtLink.tag,inverse) && !memcmp(edge.inverse,inverse,sizeof(inverse));
}
static int RT_LinkReadTag(void) {
    const GscEntityRef *parent=rtLink.ref;
    const gentity_t *p;
    cod1ScriptTagResult_t row;
    GscTreeModel *tree;
    int i;
    for (i=1;i>=0;i--) {
        if (!RT_LinkCurrent(&rtLink) || !(tree=G_Cod1ScriptTreeAcquire(rtLink.ref+i)) ||
            memcmp(tree,rtLink.model+i,sizeof(*tree))) return 0;
    }
    if (rtLink.index<0) {
        if (!G_Cod1ScriptTag(parent,tree,rtLinkTag,-1,&row) ||
            !RT_LinkCurrent(&rtLink) || row.index<0 || row.hasMatrix) return 0;
        rtLink.index=row.index;
    }
    if (!G_Cod1ScriptTag(parent,tree,rtLinkTag,rtLink.index,&row) ||
        !RT_LinkCurrent(&rtLink) || row.index!=rtLink.index || !row.hasMatrix) return 0;
    p=g_entities+parent->slot;
    return C1EL_Parent(p->r.currentOrigin,p->r.currentAngles,1,row.matrix,rtLink.tag);
}
static int RT_LinkStart(void) {
    vec3_t pos;
    rtLink.sample=0;
    VectorCopy(rt.objects[1].origin,pos);
    pos[1]-=176;
    if (!RT_LinkTruck(0) || !RT_LinkMove(1,pos,35) ||
        !RT_LinkCall(GSC_ENTITY_LINK_CHECK) || !RT_LinkReadTag() ||
        !RT_LinkCall(GSC_ENTITY_LINK_ATTACH) || !RT_LinkCheck(1)) return 0;
    rtLink.state=RT_LINK_MOVING;
    rtLink.first=1;
    RT_LinkReport("attach",1,NULL);
    RT_LinkMatrix("attach","tag",rtLink.tag);
    RT_LinkMatrix("attach","local",rtLink.local);
    return 1;
}
static int RT_LinkPose(int attached,float world[12]) {
    const gentity_t *e;
    int i,kind=attached?TR_INTERPOLATE:TR_STATIONARY;
    if (!RT_LinkLive()) return 0;
    e=g_entities+rtLink.ref[1].slot;
    if (e->s.pos.trType!=kind || e->s.apos.trType!=kind ||
        memcmp(e->r.currentOrigin,e->s.origin,12) || memcmp(e->r.currentAngles,e->s.angles,12) ||
        memcmp(e->r.currentOrigin,e->s.pos.trBase,12) || memcmp(e->r.currentAngles,e->s.apos.trBase,12) ||
        !C1EL_Frame(e->r.currentOrigin,e->r.currentAngles,world)) return 0;
    if (!attached && (memcmp(e->r.currentOrigin,rtLink.savedOrigin,12) ||
                      memcmp(e->r.currentAngles,rtLink.savedAngles,12))) return 0;
    for (i=0;i<12;i++)
        if (!(fabs(world[i]-rtLink.expected[i])<=(i<9?.001:.02))) return 0;
    return 1;
}
static int RT_LinkRelease(void) {
    const gentity_t *e;
    float world[12];
    if (!RT_LinkCheck(1) || !RT_LinkPose(1,world)) return 0;
    e=g_entities+rtLink.ref[1].slot;
    VectorCopy(e->r.currentOrigin,rtLink.savedOrigin);
    VectorCopy(e->r.currentAngles,rtLink.savedAngles);
    RT_LinkReport("before",1,NULL);
    RT_LinkMatrix("before","world",world);
    if (!RT_LinkCall(GSC_ENTITY_UNLINK) || !RT_LinkCheck(0)) return 0;
    rtLink.state=RT_LINK_FREE;
    if (!RT_LinkPose(0,world)) return 0;
    RT_LinkReport("after",0,NULL);
    RT_LinkMatrix("after","world",world);
    rtLink.first=1;
    return 1;
}

/* A direct seek past the split still visits the attached model at 3000.
 * Unlink runs on the next real script slice against that published pose.
 * Neither a fabricated script clock nor a second entity pass is needed. */
static void G_RenderTestLinkScript(void) {
    int attached;
    if (*rt.choice.vehicle) { G_RenderTestVehicleScript(); return; }
    if (!rt.choice.link) return;
    if (rtLink.bad) { RT_LinkRetire(); return; }
    if (rtLink.pending) { RT_LinkFail("missing-visit"); return; }
    if (!G_Cod1ScriptFrameEntered()) { RT_LinkFail("script-frame"); return; }
    if (!rtLink.created && (!g_entities[0].inuse || !g_entities[0].client ||
        g_entities[0].client->pers.connected!=CON_CONNECTED)) return;
    rtLink.frame=level.framenum;
    rtLink.tick=level.time;
    if (!rtLink.created) {
        if (!RT_LinkSpawn(0) || !RT_LinkSpawn(1)) { RT_LinkFail("spawn-model"); return; }
        rtLink.created=1;
    }
    if (!RT_LinkCurrent(&rtLink)) { RT_LinkFail("allocation"); return; }
    if (rt.now<RT_LINK_CUT_MS) {
        if (rtLink.state==RT_LINK_FREE) rtLink.state=RT_LINK_NEW;
        if (rtLink.state==RT_LINK_BOUNDARY) rtLink.state=RT_LINK_MOVING;
    }
    if (rtLink.state==RT_LINK_NEW && !RT_LinkStart()) { RT_LinkFail("bind"); return; }
    if (rtLink.state==RT_LINK_BOUNDARY && !RT_LinkRelease()) { RT_LinkFail("unlink"); return; }
    attached=rtLink.state!=RT_LINK_FREE;
    rtLink.sample=attached?RT_LINK_CUT_MS:RT_LINK_END_MS;
    if (rt.now<rtLink.sample) rtLink.sample=rt.now;
    if (!RT_LinkTruck(rtLink.sample) || !RT_LinkReadTag() || !RT_LinkCheck(attached)) {
        RT_LinkFail("tag-edge"); return;
    }
    if (attached && !C1EL_Multiply(rtLink.local,rtLink.tag,rtLink.expected)) {
        RT_LinkFail("projection"); return;
    }
    rtLink.pending=1;
}
static void G_RenderTestLinkVisit(int slot) {
    int attached,i;
    float world[12];
    const char *phase;
    if (*rt.choice.vehicle) { G_RenderTestVehicleVisit(slot); return; }
    if (!rt.choice.link || !rtLink.pending || slot!=(int)rtLink.ref[1].slot) return;
    rtLink.pending=0;
    attached=rtLink.state!=RT_LINK_FREE;
    if (!G_Cod1LinkReadStamp(rtLink.ref+1) || !RT_LinkPose(attached,world)) {
        RT_LinkFail("visit-pose"); return;
    }
    if (attached && rtLink.sample==RT_LINK_CUT_MS) rtLink.state=RT_LINK_BOUNDARY;
    phase=attached?"follow":"hold";
    if (rtLink.first || rtLink.verbose || rtLink.state==RT_LINK_BOUNDARY) {
        RT_LinkReport(phase,attached,NULL);
        RT_LinkMatrix(phase,"tag",rtLink.tag);
        RT_LinkMatrix(phase,"expected",rtLink.expected);
        RT_LinkMatrix(phase,"world",world);
        for (i=0;i<2;i++) {
            const gentity_t *e=g_entities+rtLink.ref[i].slot;
            const float *o=e->r.currentOrigin,*a=e->r.currentAngles;
            G_Printf("[render_test] stage=game zone=E page=-1 slot=%d ent=%d type=%d class=%s model=%d xyz=%.1f,%.1f,%.1f angles=%.1f,%.1f,%.1f parent=%d tag=%s anim=- time=%d visible=%d linked=%d name=%s\n",
                     i,e->s.number,e->s.eType,e->classname,e->s.modelindex,o[0],o[1],o[2],a[0],a[1],a[2],
                     i && attached?(int)rtLink.ref[0].slot:-1,i && attached?rtLinkTag:"-",rt.now,
                     !(e->s.eFlags&EF_NODRAW),e->r.linked,e->model);
        }
    }
    if (rtLink.first) RT_Publish();
    rtLink.first=0;
    rtLink.verbose=0;
}
