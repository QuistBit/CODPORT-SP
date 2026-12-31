/* Mission entry only. The live VM, thread stacks, map entities and
 * savegame structs never reach the file. The two optional bodies are
 * exactly the portable streams consumed on a normal level transition. */
#include "../game/gsc_host/g_cod1_campaign_entry47.h"
enum {
    C1ME_HEADER=92, C1ME_TAIL=4,
    C1ME_LIMIT=C1ME_HEADER+COD1_CAMPAIGN_PLAYER_BYTES+COD1_CAMPAIGN_GRAPH_BYTES+C1ME_TAIL
};
typedef struct {
    uint32_t sequence,skill,id,player,maximum,graph;
    char map[64];
} c1MissionEntry_t;

static int SV_MissionTarget(const char *target){
    const c1cp47Route *r=C1CP47_FindMap(target);
    return r&&r!=&c1cp47Benchmark&&r->id!=C1CP47_CREDITS&&
        c1cp47Startups[r->profile]!=C1CP47_BRIEFING;
}
static void SV_MissionPut(unsigned char *dst,uint32_t v){
    unsigned i;
    for(i=0;i<4;i++)dst[i]=(unsigned char)(v>>(i*8));
}
static uint32_t SV_MissionGet(const unsigned char *src){
    return (uint32_t)src[0]|((uint32_t)src[1]<<8)|((uint32_t)src[2]<<16)|((uint32_t)src[3]<<24);
}
/* All the fields a server can validate before it loads a new GAME.
 * Only the destination knows the current weapons and script arrays. */
static int SV_MissionInspect(const unsigned char *data,int bytes,c1MissionEntry_t *result){
    const unsigned char *p,*g;
    c1MissionEntry_t h={0};
    unsigned i;
    if(!data||!result||bytes<C1ME_HEADER+C1ME_TAIL||bytes>C1ME_LIMIT||memcmp(data,"C1M\1",4)||
       SV_MissionGet(data+bytes-C1ME_TAIL)!=Com_BlockChecksum(data,bytes-C1ME_TAIL))return 0;
    h.sequence=SV_MissionGet(data+4);
    memcpy(h.map,data+8,sizeof(h.map));
    h.skill=SV_MissionGet(data+72);
    h.id=SV_MissionGet(data+76);
    h.player=SV_MissionGet(data+80);
    h.maximum=SV_MissionGet(data+84);
    h.graph=SV_MissionGet(data+88);
    if(!h.sequence||!memchr(h.map,0,sizeof(h.map))||!SV_MissionTarget(h.map)||h.skill>3||
       h.player>COD1_CAMPAIGN_PLAYER_BYTES||h.maximum>1||h.graph>COD1_CAMPAIGN_GRAPH_BYTES||
       (unsigned)bytes!=C1ME_HEADER+h.player+h.graph+C1ME_TAIL)return 0;
    for(i=(unsigned)strlen(h.map)+1;i<sizeof(h.map);i++)if(h.map[i])return 0;
    if(h.player){
        p=data+C1ME_HEADER;g=p+h.player;
        if(h.player<117||h.graph<8||memcmp(p,h.map,sizeof(h.map))||SV_MissionGet(p+64)!=h.id||
           !SV_MissionGet(p+68)||SV_MissionGet(p+68)>INT_MAX||(!h.maximum&&SV_MissionGet(p+72))||
           SV_MissionGet(p+80)||!SV_MissionGet(p+84)||SV_MissionGet(p+84)>INT_MAX||SV_MissionGet(p+88)||
           memcmp(g,"GSG\1",4)||!(g[4]|g[5])||((g[6]|g[7])==0)!=(h.graph==8))return 0;
    }else if(h.maximum||h.graph||h.id)return 0;
    *result=h;
    return 1;
}
static int SV_MissionEncode(unsigned char *data,int cap,uint32_t sequence,const char *map,
    int skill,const cod1CampaignTransfer_t *p){
    c1MissionEntry_t h;
    int bytes=C1ME_HEADER+C1ME_TAIL;
    if(!data||!sequence||!SV_MissionTarget(map)||strlen(map)>=sizeof(h.map)||(unsigned)skill>3)return 0;
    if(p){
        if(!Cod1CampaignPayloadValid(p,map))return 0;
        bytes+=(int)(p->player.bytes+p->graphBytes);
    }
    if(cap<bytes)return 0;
    memset(data,0,C1ME_HEADER);
    memcpy(data,"C1M\1",4);
    SV_MissionPut(data+4,sequence);
    memcpy(data+8,map,strlen(map));
    SV_MissionPut(data+72,(uint32_t)skill);
    if(p){
        SV_MissionPut(data+76,p->id);
        SV_MissionPut(data+80,p->player.bytes);
        SV_MissionPut(data+84,p->player.maximum_known);
        SV_MissionPut(data+88,p->graphBytes);
        memcpy(data+C1ME_HEADER,p->player.body,p->player.bytes);
        memcpy(data+C1ME_HEADER+p->player.bytes,p->graph,p->graphBytes);
    }
    SV_MissionPut(data+bytes-C1ME_TAIL,Com_BlockChecksum(data,bytes-C1ME_TAIL));
    return SV_MissionInspect(data,bytes,&h)?bytes:0;
}
static void SV_MissionUnpack(const unsigned char *data,const c1MissionEntry_t *h,cod1CampaignTransfer_t *p){
    p->version=COD1_CAMPAIGN_TRANSFER_API;
    p->bytes=sizeof(*p);
    p->id=h->id;
    memcpy(p->target,h->map,sizeof(h->map));
    p->player.bytes=h->player;
    p->player.maximum_known=h->maximum;
    p->graphBytes=h->graph;
    memcpy(p->player.body,data+C1ME_HEADER,h->player);
    memcpy(p->graph,data+C1ME_HEADER+h->player,h->graph);
}
