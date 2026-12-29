/* Private experiment. Build all three GAME translation units with the
 * same option. Neither public GSC host tables nor Task layouts change. */
#ifndef GSC_ACTOR_FIELD_INDEX_H
#define GSC_ACTOR_FIELD_INDEX_H
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP && \
    defined(COD1_GSC_ACTOR_FIELDS) && COD1_GSC_ACTOR_FIELDS
#define C1_ACTOR_FIELDS 1
typedef struct {
    unsigned char slot[512],favorite,ready;
} GscActorFieldIndex;
void G_Cod1BuildActorFieldIndex(GscActorFieldIndex *);
int G_Cod1CampaignFieldBindings(const GscEntityFieldHost *);
int G_Cod1ActorFieldKind(const GscActorFieldIndex *,const GscEntityRef *,
    const char *,size_t,char *,size_t);
int gsc_session_actor_classify_checked(const GscEntityFieldHost *,const GscEntityRef *,
    const char *,size_t,char *,size_t,int *);
#else
#define C1_ACTOR_FIELDS 0
#endif
#endif
