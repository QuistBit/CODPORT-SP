/* GAME 57610 executes inside DC40, before the next enter/resume. Do
 * not defer releasing a live record until the whole queue succeeds. */
static int ActorControllerExitNine(C1ControllerOperation*o){
 unsigned i=o->lease.actorIndex;cod1ActorRecord_t*a=o->stage;
 C1NormalRecord*n=o->recordPointerBefore;cod1ActorScriptedAux_t*aux;
 if(i>=COD1_ACTOR_CAPACITY||!a||!o->before||cod1NormalRecords[i]!=n)return 0;
 if(!n)return a->scriptedAux.record==FRESH_AUX_EMPTY;
 aux=&cod1Actors[i].scriptedAux;
 if(!ActorControllerScope(o)||!n->present||!n->revision||
    memcmp(n,&o->recordBefore,sizeof(*n))||memcmp(&n->lease,&o->lease,sizeof(o->lease))||
    n->runtime!=o->q.step.runtime_identity||n->catalog!=o->q.step.catalog_identity||
    n->resources!=o->resourceRevision||aux->actorSerial!=o->lease.serial||
    !aux->revision||aux->revision==UINT64_MAX||aux->record!=FRESH_AUX_OWNED||
    aux->link!=FRESH_LINK_UNATTACHED||memcmp(aux,&a->scriptedAux,sizeof(*aux)))return 0;
 ActorNormalReleaseOwned(i,aux);
 a->scriptedAux=o->before->scriptedAux=*aux;
 o->recordPointerBefore=NULL;memset(&o->recordBefore,0,sizeof(o->recordBefore));
 return 1;
}
