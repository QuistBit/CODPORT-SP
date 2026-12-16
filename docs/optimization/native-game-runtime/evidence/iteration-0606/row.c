/* Controlled current prefix. Remain in the real TU owning the row. */
#include "g_spawn.c"
void beginRow(cod1ActorLease_t lease){
    g_cod1MapEntities=qtrue;
    memset(&cod1ActorPrefix,0,sizeof(cod1ActorPrefix));
    memset(cod1ActorDeletes,0,sizeof(cod1ActorDeletes));
    cod1ActorPrefix.epoch=lease.entity.epoch;cod1ActorPrefix.receipt=37;
    cod1ActorPrefixBusy=cod1ActorPrefix.enabled=cod1ActorPrefix.declarationsReady=cod1ActorPrefix.sealed=1;
    cod1ActorPrepassRecords.complete=cod1ActorPrefix.runAttempted=cod1ActorPrefix.placedRows=1;
    cod1ActorBootstrapRow_t*row=cod1ActorPrefix.rows;
    row->accounted=row->startupConsumed=row->placedInitAttempted=1;
    row->entryStatus=GSC_ENTITY_ENTRY_RETURNED;row->stage=COD1_ACTOR_ENTRY_ENTERED;
    row->entity=lease.entity;row->lease=lease;
}
void endRow(void){
    cod1ActorPrefixBusy=0;
    memset(&cod1ActorPrefix,0,sizeof(cod1ActorPrefix));cod1ActorPrepassRecords.complete=0;
    g_cod1MapEntities=qfalse;
}
void publishRow(void){
    cod1ActorPrefixBusy=0;
    cod1ActorPrefix.selected=cod1ActorPrefix.runComplete=1;
}
void retireRow(int yes){cod1ActorPrefix.rows->retired=yes;}
