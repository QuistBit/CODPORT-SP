/* R115 script-only entry into the real EFX cache/scheduler. Included once by
 * cg_cod1_efx.h, after the common executor. No grenade compatibility fallback.
 * Mode 6 uses the existing bounded world executor; renderer/sampling/motion
 * and basis construction are declared port policy, not original FX parity. */
typedef struct {
    cod1ScriptFxAdmission_t admission;
    void *user;
    uint64_t generation;
    int time;
} ceScriptLease;

uint64_t CG_Cod1EfxGeneration(void) { return ceScriptCacheGeneration; }

static int ceScriptCurrent(const ceScriptLease *lease) {
    return lease && lease->time==cg.time && lease->generation==ceScriptCacheGeneration &&
        lease->admission && lease->admission(lease->user) &&
        lease->time==cg.time && lease->generation==ceScriptCacheGeneration;
}

void CG_Cod1EfxScriptClear(void) {
    int i;
    ceState.held=0;
    ceScriptAdvance(&ceScriptSceneGeneration);
    for(i=0;i<CE_LIVE;++i)
        if(ceState.live[i].used && ceState.live[i].script)ceState.live[i].used=0;
    /* A cancelled unpublished registrar is reusable. A completed failed
     * resource remains failed, avoiding repeated FS reads on each event. */
    for(i=0;i<ceState.cacheCount;++i)
        if(ceState.cache[i].mode==6 && ceState.cache[i].state==1)
            ceState.cache[i].state=0;
}

/* Changing the test clock must not reset weapon effects, cached resources,
 * live tag attachments or the scene/cache generations. */
static int ceRangeSeeking;
static int ceRangeMap(void) {
    return cgs.cod1MapEntities && cgs.gametype==GT_SINGLE_PLAYER && cgs.localServer &&
           !Q_stricmp(cgs.mapname,"maps/render_test.bsp");
}
/* Move only private range clocks, before CG_AddMarks. The ordinary
 * simulation remains live, including muzzle effects and tag owners. */
void CG_Cod1EfxRangeHold(int delta,int elapsed,int noiseClock) {
    int i;
    if(delta<0 || elapsed<0 || elapsed>86400000 || ceRangeSeeking || !ceRangeMap())return;
    ceState.held=1;ceState.holdTime=cg.time;
    ceState.holdAge=elapsed;ceState.holdNoise=noiseClock;
    CG_Cod1RenderTestShiftMarks(delta);
    if(!delta)return;
    for(i=0;i<CE_LIVE;i++) {
        ceLive *l=ceState.live+i;
        if(!ceRangeLive(l))continue;
        l->start+=delta;l->end+=delta;l->last+=delta;l->emitTick+=delta;
    }
}
void CG_Cod1EfxRangeClear(void) {
    int i;
    if(!ceRangeMap())return;
    ceState.held=0;
    for(i=0;i<CE_LIVE;i++) {
        ceLive *l=ceState.live+i;
        if(ceRangeLive(l))l->used=0;
    }
    if(ceRangeSeeking)ceRangeSeeking=-1;
    CG_Cod1RenderTestClearMarks();
}

static int ceScriptRendererReady(const ceScriptLease *lease) {
    char value[32];
    if(!ceScriptCurrent(lease))return 0;
    memset(value,0,sizeof(value));
    trap_Cvar_VariableStringBuffer("r_cod1EfxShaders",value,sizeof(value));
    if(!ceScriptCurrent(lease))return 0;
    return atoi(value)>0;
}

static int ceScriptRead(const char *path,char **out,const ceScriptLease *lease) {
    fileHandle_t file=0;
    char *bytes=NULL;
    int size=-1,current;
    *out=NULL;
    if(!ceScriptCurrent(lease))return -1;
    size=trap_FS_FOpenFile(path,&file,FS_READ);
    current=ceScriptCurrent(lease);
    if(!file)return -1;
    if(!current || size<=0 || size>CEFX_FILE_LIMIT)goto close;
    bytes=(char *)malloc((size_t)size+1);
    if(!bytes || !ceScriptCurrent(lease))goto close;
    trap_FS_Read(bytes,size,file);
    if(!ceScriptCurrent(lease))goto close;
    bytes[size]=0;
close:
    /* The file is owned by this acquisition. Closing it is cleanup even if
     * its scene lease was cancelled; no stale cache mutation follows. */
    current=ceScriptCurrent(lease);
    trap_FS_FCloseFile(file);
    current=current && ceScriptCurrent(lease);
    if(!current || !bytes) { free(bytes);return -1; }
    *out=bytes;return size;
}

static int ceScriptOwns(int id,const char *path,uint64_t generation,uint64_t ticket) {
    return generation==ceScriptCacheGeneration && id>0 && id<=ceState.cacheCount &&
        ceState.cache[id-1].mode==6 && ceState.cache[id-1].state==1 &&
        ceState.cache[id-1].scriptTicket==ticket &&
        !strcmp(ceState.cache[id-1].path,path);
}

#include "cg_cod1_efx_sound.inc"
/* Mode 6 accepts relative Particle sets only as complete world roots.
 * ENGINE 489148 initializes the owner to null, 494517..494548 keeps
 * the world coordinates and 482F13..482F4B updates without a transform.
 * A sampled tag basis cannot represent the missing persistent owner. */
static int ceRelativeRoot(const ceDefinition *def) {
    return def && def->count>0 && (def->prim[0].flags&CE_RELATIVE);
}
static int ceScriptRegister(const char *name,int depth,const ceScriptLease *lease) {
    char path[CEFX_PATH],error[256],*text=NULL;
    ceCached *candidate=NULL;
    uint64_t ticket,soundScene=0;
    int id=0,i,j,size,failed=0;
    if(!ceScriptCurrent(lease) || !cePath(name,path,1))return 0;
    if(depth>CE_DEPTH) {
        CG_Printf("CoD1 SCRIPT_FX_R115: dependency depth refused: %s\n",path);
        return 0;
    }
    for(i=0;i<ceState.cacheCount;++i)
        if(ceState.cache[i].mode==6 && !strcmp(path,ceState.cache[i].path)) {
            if(ceState.cache[i].state==2) {
                if(depth && (ceState.cache[i].sound || ceRelativeRoot(ceState.cache[i].def)))return 0;
                return ceSoundReady(ceState.cache+i)?i+1:0;
            }
            if(ceState.cache[i].state==-1)return 0;
            if(ceState.cache[i].state==1) {
                CG_Printf("CoD1 SCRIPT_FX_R115: cyclic/reentrant dependency refused: %s\n",path);
                return 0;
            }
            id=i+1;break;
        }
    if(!id) {
        if(ceState.cacheCount>=CE_CACHE) {
            CG_Printf("CoD1 SCRIPT_FX_R115: shared definition cache full: %s\n",path);
            return 0;
        }
        id=++ceState.cacheCount;
    }
    ceScriptAdvance(&ceScriptTicket);ticket=ceScriptTicket;
    memset(&ceState.cache[id-1],0,sizeof(ceState.cache[id-1]));
    strcpy(ceState.cache[id-1].path,path);
    ceState.cache[id-1].mode=6;ceState.cache[id-1].state=1;
    ceState.cache[id-1].scriptTicket=ticket;
    candidate=(ceCached *)calloc(1,sizeof(*candidate));
    if(!candidate) { failed=1;goto finish; }
    strcpy(candidate->path,path);candidate->mode=6;candidate->scriptTicket=ticket;
    size=ceScriptRead(path,&text,lease);
    if(size<0) {
        if(ceScriptCurrent(lease)) {
            failed=1;
            CG_Printf("CoD1 SCRIPT_FX_R115: missing/invalid resource refused: %s\n",path);
        }
        goto finish;
    }
    candidate->def=(ceDefinition *)malloc(sizeof(*candidate->def));
    if(!candidate->def) { failed=1;goto finish; }
    if(!ceParseMode(text,(size_t)size,candidate->def,error,6)) {
        failed=1;
        CG_Printf("CoD1 SCRIPT_FX_R115: definition refused %s: %s\n",path,error);
        goto finish;
    }
    free(text);text=NULL;
    /* A delayed child cannot use the root's command time or position.
     * Reject before dependency acquisition without poisoning direct use. */
    if(depth && (candidate->def->prim[candidate->def->count-1].type==CE_SOUND ||
                 ceRelativeRoot(candidate->def)))goto finish;
    for(i=0;i<candidate->def->count;++i) {
        const cePrimitive *p=&candidate->def->prim[i];
        if(p->type==CE_SOUND) {
            int status;
            soundScene=ceScriptSceneGeneration;
            status=ceSoundResolve(candidate,id,p->sounds[0],lease);
            if(status<=0) { failed=status==0;goto finish; }
            continue;
        }
        for(j=0;j<p->shaderCount;++j) {
            if(!ceScriptCurrent(lease))goto finish;
            candidate->shaders[i][j]=trap_R_RegisterShader(p->shaders[j]);
            if(!ceScriptCurrent(lease))goto finish;
            if(!candidate->shaders[i][j]) {
                failed=1;
                CG_Printf("CoD1 SCRIPT_FX_R115: shader refused %s in %s\n",p->shaders[j],path);
                goto finish;
            }
        }
        for(j=0;j<p->playCount;++j) {
            candidate->child[i][j]=ceScriptRegister(p->play[j],depth+1,lease);
            if(!ceScriptCurrent(lease))goto finish;
            if(!candidate->child[i][j]) { failed=1;goto finish; }
        }
        for(j=0;j<p->emitCount;++j) {
            candidate->emitted[i][j]=ceScriptRegister(p->emit[j],depth+1,lease);
            if(!ceScriptCurrent(lease))goto finish;
            if(!candidate->emitted[i][j]) { failed=1;goto finish; }
        }
        if(p->impactCount || p->deathCount) {
            /* The parser admits exactly one event and one child. Bind it
             * under this parent's lease, preserving cycle and depth checks. */
            int child=ceScriptRegister(p->impactCount?p->impact[0]:p->death[0],depth+1,lease);
            if(!ceScriptCurrent(lease))goto finish;
            if(!child) { failed=1;goto finish; }
            if(p->impactCount)candidate->impactFx[i][0]=child;
            else candidate->deathFx[i][0]=child;
        }
        for(j=0;j<p->modelCount;++j) {
            if(!ceScriptCurrent(lease))goto finish;
            candidate->models[i][j]=trap_R_RegisterModel(p->models[j]);
            if(!ceScriptCurrent(lease))goto finish;
            if(!candidate->models[i][j]) {
                failed=1;
                CG_Printf("CoD1 SCRIPT_FX_R115: model refused %s in %s\n",p->models[j],path);
                goto finish;
            }
        }
    }
    if(!ceScriptCurrent(lease) || !ceScriptOwns(id,path,lease->generation,ticket))goto finish;
    if(candidate->sound && (soundScene!=ceScriptSceneGeneration || !ceSoundReady(candidate)))goto finish;
    candidate->state=2;
    ceState.cache[id-1]=*candidate;
    candidate->def=NULL;free(candidate);return id;
finish:
    free(text);
    if(candidate) { free(candidate->sound);free(candidate->def);free(candidate); }
    /* The admission callback may have replaced this slot. Check the
     * ticket after its final call, before publishing a failed definition. */
    if(failed && !ceScriptCurrent(lease))failed=0;
    if(ceScriptOwns(id,path,lease->generation,ticket))
        ceState.cache[id-1].state=failed?-1:0;
    return 0;
}

int CG_Cod1EfxScriptRegister(const char *path,cod1ScriptFxAdmission_t admission,void *user) {
    ceScriptLease lease;
    lease.admission=admission;lease.user=user;lease.generation=ceScriptCacheGeneration;lease.time=cg.time;
    if(!ceScriptCurrent(&lease) || !ceScriptRendererReady(&lease))return 0;
    return ceScriptRegister(path,0,&lease);
}

#include "cg_cod1_efx_seek.inc"

/* Range input only. A runner carries its parent's forward axis through
 * an optional roll. Other emitters, contacts and child orientations retain
 * their own CE basis. Do not select a child or consume gameplay randomness. */
static int ceRangeGrounded(int id,int depth,signed char vote[CE_CACHE],unsigned char height[CE_CACHE]) {
    const ceCached *c;
    int i,j,h=1,result=1;
    if(id<=0 || id>ceState.cacheCount || depth>CE_DEPTH)return -1;
    c=ceState.cache+id-1;
    if(c->state!=2 || c->mode!=6 || !c->scriptTicket || !c->def ||
       c->def->count<=0 || c->def->count>CEFX_PRIMS)return -1;
    if(vote[id-1])return depth+height[id-1]<=CE_DEPTH+1?vote[id-1]:-1;
    vote[id-1]=-1;
    for(i=0;i<c->def->count;i++) {
        const cePrimitive *p=c->def->prim+i;
        if((p->spawn&CE_AXIS) && (p->spawn&(CE_SPHERE|CE_CYLINDER)))continue;
        if(p->type==CE_DECAL)result=2;
        if(p->type!=CE_RUNNER)continue;
        if(p->playCount<=0 || p->playCount>CEFX_MEDIA)return -1;
        for(j=0;j<p->playCount;j++) {
            int child=c->child[i][j];
            int choice=ceRangeGrounded(child,depth+1,vote,height);
            if(choice<0)return -1;
            if(choice>result)result=choice;
            if(h<=height[child-1])h=height[child-1]+1;
        }
    }
    height[id-1]=(unsigned char)h;
    vote[id-1]=(signed char)result;
    return result;
}
int CG_Cod1EfxRangeGrounded(int id) {
    signed char vote[CE_CACHE]={0};
    unsigned char height[CE_CACHE]={0};
    if(!cgs.cod1MapEntities || cgs.gametype!=GT_SINGLE_PLAYER || !cgs.localServer ||
       Q_stricmp(cgs.mapname,"maps/render_test.bsp") || ceState.cacheCount>CE_CACHE)return 0;
    return ceRangeGrounded(id,0,vote,height)==2;
}

/* Range-only, single-shot samples. The script lease and normal registration
 * still own all resources. Live-only definitions must not pretend to support
 * an exact seek. The 50 ms integration cadence is the diagnostic policy. */
static int ceSampleRange(int id,const vec3_t origin,const vec3_t basis[3],
                         int ms,const ceScriptLease *lease) {
    ceRangeBatch sample={0};
    int i,visible=0;
    unsigned saved;
    uint64_t scene=ceScriptSceneGeneration;
    const ceDefinition *def=ceState.cache[id-1].def;
    if(ms<0 || ms>86400000 || !cgs.cod1MapEntities || cgs.gametype!=GT_SINGLE_PLAYER ||
       !cgs.localServer || Q_stricmp(cgs.mapname,"maps/render_test.bsp"))return 0;
    for(i=0;i<def->count;i++) {
        const cePrimitive *p=&def->prim[i];
        if(p->type==CE_SOUND)continue; /* Exact visual sampling is silent. */
        if(p->type==CE_RUNNER || p->type==CE_EMITTER || p->type==CE_DECAL ||
           p->deathCount || (p->flags&CE_PHYSICS))
            return ceRangeReplay(id,origin,basis,ms,lease);
        if(p->modelCount ||
           p->playCount || p->emitCount || p->impactCount || p->deathCount ||
           ((p->flags&~(CE_ALPHA|CE_SHADER_TIME)) && !ceStandaloneImpactParticle(p) &&
             !(p->type==CE_PARTICLE && p->flags==CE_RELATIVE && ceRelativeRoot(def))))return -1;
        sample.capacity+=(int)floorf(fmaxf(p->count.a,p->count.b)+0.5f);
    }
    /* This is a read of a chosen age. In particular a reversed client
     * clock must not retire gameplay rows, clear shots or advance a scene.
     * Respect an already depleted tick without charging the live budget. */
    if(!sample.capacity)return 0;
    sample.budget=ceState.budgetTime==cg.time?ceState.budget:CE_BUDGET;
    sample.serial=ceScriptSerial;
    if(sample.capacity>CE_LIVE || sample.capacity>sample.budget)return -2;
    sample.rows=(ceLive *)calloc((size_t)sample.capacity,sizeof(*sample.rows));
    if(!sample.rows)return -2;
    /* No trap or callback during ceSpawnInto. Use identical input for the
     * dark and light plates, restore gameplay RNG before the first trap. */
    saved=ceState.random;
    ceState.random=0xa61579b3U;
    ceSpawnInto(id,origin,basis,lease->time,0,&sample);
    ceState.random=saved;
    if(sample.failed) { free(sample.rows);return -2; }
    for(i=0;i<sample.count;i++) {
        ceLive *l=sample.rows+i;
        double now=lease->time,at;
        if(!ceRangeCurrent(lease,scene)) { visible=-2;break; }
        l->start-=ms;l->end-=ms;l->last-=ms;l->emitTick-=ms;
        if(now<l->start || now>=l->end)continue;
        /* Live particles share the effect's update boundaries. A start
         * delay reduces the first step, it does not shift every tick. */
        for(at=now-ms+50.0;at<now;at+=50.0)
            if(at>l->last && !ceMove(l,at))break;
        if(at<now || !ceMove(l,now))continue;
        ceDrawAt(l,(unsigned)ms);
        ++visible;
    }
    free(sample.rows);
    if(!ceRangeCurrent(lease,scene))return -2;
    return visible;
}
static int ceScriptPlay(int id,const float origin[3],int directed,
    const float direction[3],cod1ScriptFxAdmission_t admission,void *user,int sampleMs) {
    ceScriptLease lease;
    vec3_t copiedOrigin,copiedDirection,basis[3];
    uint64_t scene=ceScriptSceneGeneration;
    int i;
    lease.admission=admission;lease.user=user;lease.generation=ceScriptCacheGeneration;lease.time=cg.time;
    if(!ceScriptCurrent(&lease) || !origin || (directed!=0 && directed!=1) ||
       id<=0 || id>ceState.cacheCount || ceState.cache[id-1].mode!=6 ||
       ceState.cache[id-1].state!=2 || !ceState.cache[id-1].def || cg.time<0)return 0;
    for(i=0;i<3;++i) {
        if(!CQ_Finite(origin[i]) || (directed && (!direction || !CQ_Finite(direction[i]))))return 0;
        copiedOrigin[i]=origin[i];copiedDirection[i]=directed?direction[i]:0.f;
    }
    if(!ceScriptCurrent(&lease))return 0;
    trap_Cvar_Update(&ceEnabled);
    if(!ceScriptCurrent(&lease))return 0;
    /* A disabled visual channel consumes the already admitted command and
     * does not queue an effect to replay when it is enabled later. */
    if(!ceEnabled.integer)return sampleMs<0?1:0;
    if(!ceScriptRendererReady(&lease))return 0;
    if(id>ceState.cacheCount || ceState.cache[id-1].mode!=6 || ceState.cache[id-1].state!=2)return 0;
    /* Original snapshots reconstruct bytedirs*length. The directional basis
     * below normalizes it using the bounded port helper; undirected uses the
     * identity basis. The unobserved original renderer basis is not claimed. */
    if(directed) {
        double square=0.0,length;
        vec3_t unit;
        for(i=0;i<3;++i)square+=(double)copiedDirection[i]*copiedDirection[i];
        length=sqrt(square);
        if(!(length>0.0))return 0;
        for(i=0;i<3;++i)unit[i]=(float)((double)copiedDirection[i]/length);
        ceBasis(unit,basis);
    } else AxisClear(basis);
    if(!ceScriptCurrent(&lease) || id>ceState.cacheCount ||
       ceState.cache[id-1].state!=2 || !ceSoundReady(ceState.cache+id-1) ||
       (ceState.cache[id-1].sound && scene!=ceScriptSceneGeneration))return 0;
    if(sampleMs>=0)return ceRangeSeeking==1?
        ceSampleRange(id,copiedOrigin,basis,sampleMs,&lease):-2;
    ceCheckClock();
    ceSpawn(id,copiedOrigin,basis,cg.time,0);
    ++ceState.played;
    ceSoundDispatch(ceState.cache+id-1,copiedOrigin);
    return 1;
}
int CG_Cod1EfxScriptPlay(int id,const float origin[3],int directed,
    const float direction[3],cod1ScriptFxAdmission_t admission,void *user) {
    return ceScriptPlay(id,origin,directed,direction,admission,user,-1);
}
int CG_Cod1EfxRangeSample(int id,const float origin[3],int directed,
    const float direction[3],cod1ScriptFxAdmission_t admission,void *user,int ms) {
    int result;
    /* Cover admission callbacks as well as projection and draw callbacks.
     * Both direct and graph samples can be cancelled by a range reset. */
    if(ms<0 || ms>86400000 || ceRangeSeeking)return -2;
    ceRangeSeeking=1;
    result=ceScriptPlay(id,origin,directed,direction,admission,user,ms);
    if(ceRangeSeeking<0)result=-2;
    ceRangeSeeking=0;
    return result;
}

/* A full tag frame contains roll which cannot be reconstructed from its
 * forward direction. This is a private port scheduler entry, not an actor
 * binding or a recovered retail client/renderer contract. Accepted axes keep
 * their supplied values; the tolerance only refuses malformed frames. */
#define CE_SCRIPT_FRAME_EPSILON 0.001
static int ceScriptBasisBusy,ceScriptBasisCancelled;

static int ceScriptBasisFrame(const float origin[3],const float basis[3][3],
    vec3_t copiedOrigin,vec3_t copiedBasis[3]) {
    double dot,determinant;
    int i,j,k;
    if(!origin || !basis)return 0;
    /* Copy borrowed input before the first admission or engine callback. */
    memcpy(copiedOrigin,origin,sizeof(vec3_t));
    memcpy(copiedBasis,basis,3*sizeof(vec3_t));
    for(i=0;i<3;++i) {
        if(!CQ_Finite(copiedOrigin[i]))return 0;
        for(j=0;j<3;++j)if(!CQ_Finite(copiedBasis[i][j]))return 0;
    }
    for(i=0;i<3;++i)for(j=i;j<3;++j) {
        dot=0.0;
        for(k=0;k<3;++k)dot+=(double)copiedBasis[i][k]*copiedBasis[j][k];
        if(fabs(dot-(i==j?1.0:0.0))>CE_SCRIPT_FRAME_EPSILON)return 0;
    }
    determinant=(double)copiedBasis[0][0]*
        ((double)copiedBasis[1][1]*copiedBasis[2][2]-(double)copiedBasis[1][2]*copiedBasis[2][1])-
        (double)copiedBasis[0][1]*
        ((double)copiedBasis[1][0]*copiedBasis[2][2]-(double)copiedBasis[1][2]*copiedBasis[2][0])+
        (double)copiedBasis[0][2]*
        ((double)copiedBasis[1][0]*copiedBasis[2][1]-(double)copiedBasis[1][1]*copiedBasis[2][0]);
    return fabs(determinant-1.0)<=CE_SCRIPT_FRAME_EPSILON;
}

/* Cache slots are independently rebindable. The completed registrar's exact
 * ticket, cache generation and live-scene generation all belong to this
 * attempt. A callback can clear a scene without clearing the resource cache. */
static int ceScriptBasisPure(const ceScriptLease *lease,int id,uint64_t scene,
    uint64_t ticket) {
    return ceScriptBasisBusy && !ceScriptBasisCancelled && lease &&
        lease->time==cg.time && cg.time>=0 &&
        lease->generation==ceScriptCacheGeneration && scene==ceScriptSceneGeneration &&
        !(ceState.clockValid && cg.time<ceState.clock) &&
        id>0 && id<=ceState.cacheCount && ceState.cache[id-1].mode==6 &&
        ceState.cache[id-1].state==2 && ceState.cache[id-1].def && ticket &&
        ceState.cache[id-1].scriptTicket==ticket;
}
static int ceScriptBasisCurrent(const ceScriptLease *lease,int id,uint64_t scene,
    uint64_t ticket) {
    return ceScriptBasisPure(lease,id,scene,ticket) &&
        ceScriptCurrent(lease) && ceScriptBasisPure(lease,id,scene,ticket);
}

int CG_Cod1EfxScriptPlayBasis(int id,const float origin[3],
    const float basis[3][3],cod1ScriptFxAdmission_t admission,void *user) {
    ceScriptLease lease;
    vec3_t copiedOrigin,copiedBasis[3];
    char renderer[32];
    uint64_t scene,ticket;
    int result=0;
    if(ceScriptBasisBusy) {ceScriptBasisCancelled=1;return 0;}
    ceScriptBasisBusy=1;ceScriptBasisCancelled=0;
    if(!ceScriptBasisFrame(origin,basis,copiedOrigin,copiedBasis) ||
        id<=0 || id>ceState.cacheCount)goto leave;
    lease.admission=admission;lease.user=user;
    lease.generation=ceScriptCacheGeneration;lease.time=cg.time;
    scene=ceScriptSceneGeneration;ticket=ceState.cache[id-1].scriptTicket;
    if(!ceScriptBasisCurrent(&lease,id,scene,ticket) ||
       ceRelativeRoot(ceState.cache[id-1].def))goto leave;
    trap_Cvar_Update(&ceEnabled);
    if(!ceScriptBasisCurrent(&lease,id,scene,ticket))goto leave;
    if(!ceEnabled.integer) {result=1;goto leave;}
    memset(renderer,0,sizeof(renderer));
    trap_Cvar_VariableStringBuffer("r_cod1EfxShaders",renderer,sizeof(renderer));
    if(!ceScriptBasisCurrent(&lease,id,scene,ticket) || atoi(renderer)<=0)goto leave;
    /* The final admission may itself be reentrant. Its post-check above is
     * pure. ceCheckClock/ceSpawn and nested runners have no engine callbacks
     * in this executor; the copied frame commits in that interval. Particle
     * pools/budgets can still drop visuals, just as for the existing entry. */
    ceCheckClock();
    if(!ceScriptBasisPure(&lease,id,scene,ticket) || !ceSoundReady(ceState.cache+id-1))goto leave;
    ceSpawn(id,copiedOrigin,copiedBasis,cg.time,0);
    ++ceState.played;result=1;
    ceSoundDispatch(ceState.cache+id-1,copiedOrigin);
leave:
    ceScriptBasisBusy=0;
    return result;
}
#undef CE_SCRIPT_FRAME_EPSILON
