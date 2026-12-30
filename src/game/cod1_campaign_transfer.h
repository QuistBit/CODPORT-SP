/* Optional in-process map hand-off, negotiated by querying the existing
 * shape export. Older GAMEs answer -1 to this distinct query. No change
 * to snapshot state, savegames, or the sizes of public game entities. */
#ifndef COD1_CAMPAIGN_TRANSFER_H
#define COD1_CAMPAIGN_TRANSFER_H
#include "g_cod1_campaign_player.h"
#define COD1_CAMPAIGN_TRANSFER_API 0x43540101
enum { GAME_COD1_CAMPAIGN_TRANSFER=42 };
enum { COD1_CAMPAIGN_TAKE=1, COD1_CAMPAIGN_ARRIVE=2 };
enum { COD1_CAMPAIGN_GRAPH_BYTES=8+4096*260 };
typedef struct {
    uint32_t version,bytes,id,graphBytes;
    char target[64];
    cod1CampaignPlayer_t player;
    unsigned char graph[COD1_CAMPAIGN_GRAPH_BYTES];
} cod1CampaignTransfer_t;
static int Cod1CampaignPayloadValid(const cod1CampaignTransfer_t *p,const char *target){
    return p&&target&&*target&&p->version==COD1_CAMPAIGN_TRANSFER_API&&p->bytes==sizeof(*p)&&
        memchr(p->target,0,sizeof(p->target))&&!Q_stricmp(p->target,target)&&
        p->player.bytes>=117&&p->player.bytes<=sizeof(p->player.body)&&p->player.maximum_known<=1&&
        memchr(p->player.body,0,64)&&!Q_stricmp((const char*)p->player.body,target)&&
        p->graphBytes>=8&&p->graphBytes<=sizeof(p->graph)&&!memcmp(p->graph,"GSG\1",4);
}
#endif
